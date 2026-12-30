import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dashboard
import leads
import mailer
import sites
from store import add_lead, clean_email, connect, suppress

CONFIG = {
    "sender_name": "Sam", "business_name": "Sam Sites", "postal_address": "1 Main St", "from_email": "sam@example.com",
    "offer": "$500", "demo_base_url": "https://demo.example.com", "allowed_countries": ["us"], "daily_limit": 5,
    "seconds_between_emails": 0, "followup_after_days": 4, "smtp_host": "x", "smtp_port": 587, "smtp_user": "u",
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = connect(Path(self.tmp.name) / "t.db")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def lead(self, n=1, status="approved", **kw):
        base = {"source_id": f"t:{n}", "name": f"Shop {n}", "niche": "barber", "email": f"a{n}@shop.com", "country": "us"}
        add_lead(self.db, {**base, **kw})
        self.db.execute("UPDATE leads SET status=?, slug=?, subject='Hi', body='See {demo_url}' WHERE source_id=?",
                        (status, f"shop-{n}", f"t:{n}"))
        self.db.commit()
        return self.db.execute("SELECT * FROM leads WHERE source_id=?", (f"t:{n}",)).fetchone()

    def status(self, n=1):
        return self.db.execute("SELECT status FROM leads WHERE source_id=?", (f"t:{n}",)).fetchone()[0]


class Leads(Base):
    def el(self, **tags):
        return {"type": "node", "id": 1, "tags": {"name": "Joe's", **tags}}

    def test_skips_sites_and_chains(self):
        self.assertIsNone(leads.parse(self.el(website="https://x.com"), "barber", "A", "us"))
        self.assertIsNone(leads.parse(self.el(**{"contact:website": "x"}), "barber", "A", "us"))
        self.assertIsNone(leads.parse(self.el(brand="Big"), "barber", "A", "us"))
        self.assertEqual(leads.parse(self.el(email="Joe@X.com"), "barber", "A", "us")["email"], "joe@x.com")

    def test_same_business_added_once(self):
        lead = leads.parse(self.el(), "barber", "A", "us")
        self.assertTrue(add_lead(self.db, lead))
        self.assertFalse(add_lead(self.db, lead))

    def test_email_cleaning(self):
        self.assertEqual(clean_email("a@b.com\nBcc: z@z.com"), "")
        self.assertEqual(clean_email("a@b.com; c@d.com"), "a@b.com")


class Sites(unittest.TestCase):
    def test_every_template_escapes_and_labels(self):
        for niche in sites.SHOWCASE:
            html = sites.render({"name": "<script>x</script>", "niche": niche, "slug": "", "city": "A&B"})
            self.assertNotIn("<script", html)
            self.assertIn("Unofficial draft", html)
            self.assertIn("noindex", html)
            self.assertNotIn('href="tel:', html)

    def test_hours(self):
        self.assertEqual(sites.format_hours("Mo-Fr 09:00-17:00; Su off"), ["Mon to Fri: 9 am to 5 pm", "Sun: closed"])
        self.assertEqual(sites.format_hours("Sa 11:30-24:00"), ["Sat: 11:30 am to 12 am"])
        self.assertEqual(sites.without_calls("We fix cars. Call to book."), "We fix cars.")
        self.assertEqual(sites.format_hours("sunrise-sunset"), [])


class Mail(Base):
    def send(self, **kw):
        with mock.patch.dict(os.environ, SMTP_PASSWORD="p"), mock.patch.object(mailer, "demo_is_live", return_value=True), \
                mock.patch.object(mailer.smtplib, "SMTP") as smtp:
            if kw.pop("fail", False):
                smtp.return_value.__enter__.return_value.send_message.side_effect = OSError("down")
            try:
                n = mailer.send(self.db, {**CONFIG, **kw.pop("config", {})}, log=lambda *_: None, sleep=lambda s: None, **kw)
            except SystemExit:
                n = "stopped"
            return n, smtp.return_value.__enter__.return_value.send_message.call_args_list

    def test_sends_approved_once(self):
        self.lead(1)
        self.lead(2, status="built")
        n, calls = self.send()
        self.assertEqual((n, len(calls)), (1, 1))
        text = calls[0][0][0].get_content()
        for part in ("https://demo.example.com/demo/shop-1/", "1 Main St", 'Reply "no"'):
            self.assertIn(part, text)
        self.assertEqual(self.send()[0], 0)

    def test_blocks(self):
        self.lead(1)
        self.lead(2, country="de")
        self.lead(3, email="a4@shop.com")
        self.lead(4)
        suppress(self.db, "a1@shop.com")
        self.assertEqual([r["name"] for r in mailer.queue(self.db, CONFIG)], ["Shop 3"])

    def test_daily_limit_counts_earlier_sends(self):
        for n in range(4):
            self.lead(n)
        self.assertEqual(self.send(config={"daily_limit": 3})[0], 3)
        self.assertEqual(self.send(config={"daily_limit": 3})[0], 0)

    def test_failure_is_not_retried(self):
        self.lead(1)
        self.assertEqual(self.send(fail=True)[0], "stopped")
        self.assertEqual(self.status(), "failed")
        self.assertEqual(self.send()[0], 0)

    def test_one_followup_only_without_reply(self):
        self.lead(1, status="sent")
        self.lead(2, status="replied")
        self.db.execute("UPDATE leads SET sent_at=?", (time.time() - 5 * 86400,))
        self.assertEqual(self.send(followup=True)[0], 1)
        self.assertEqual(self.send(followup=True)[0], 0)

    def test_missing_address_stops(self):
        with self.assertRaises(SystemExit):
            mailer.check_config({**CONFIG, "postal_address": ""})


class Review(Base):
    def form(self, lead, **kw):
        return {"id": str(lead["id"]), "action": "approve", "email": "a@b.com", "subject": "Hi", "body": "{demo_url}", "verified": "1", **kw}

    def test_approve_rules(self):
        lead = self.lead(1, status="built")
        for bad in ({"verified": ""}, {"email": "nope"}, {"body": "no link"}, {"subject": " "}):
            self.assertTrue(dashboard.apply(self.db, self.form(lead, **bad)))
            self.assertEqual(self.status(), "built")
        self.assertEqual(dashboard.apply(self.db, self.form(lead)), "")
        self.assertEqual(self.status(), "approved")

    def test_optout_blocks_future(self):
        dashboard.apply(self.db, {"id": str(self.lead(1, status="sent")["id"]), "action": "optout"})
        lead = self.lead(2, status="built")
        self.assertIn("asked not", dashboard.apply(self.db, self.form(lead, email="a1@shop.com")))

    def test_contacted_lead_cannot_be_reset(self):
        lead = self.lead(1, status="sent")
        self.assertTrue(dashboard.apply(self.db, {"id": str(lead["id"]), "action": "undo"}))


class Live(Base):
    def test_results_come_back(self):
        import json
        import outreach
        for n in (1, 2, 3):
            self.lead(n, status="built")
        file = Path(self.tmp.name) / "live.json"
        file.write_text("\n".join(json.dumps(x) for x in (
            {"id": "l1", "data": {"status": "contacted", "contactedAt": 1000}},
            {"id": "l2", "data": {"status": "no", "email": "new@shop.com"}},
            {"id": "l3", "data": {"status": "ready"}})))
        self.assertEqual(outreach.live_import(self.db, file), 2)
        self.assertEqual([self.status(n) for n in (1, 2, 3)], ["sent", "optout", "built"])
        self.assertEqual(self.db.execute("SELECT email FROM suppressed").fetchone()[0], "new@shop.com")


if __name__ == "__main__":
    unittest.main()
