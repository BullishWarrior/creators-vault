#!/usr/bin/env python3
"""Find businesses without a website, build each a demo, review, then email."""
import argparse
import csv
import json
import sys
from pathlib import Path

import dashboard
import leads
import mailer
import sites
from store import ROOT, clean_email, connect, load_config, suppress


def build(db, rebuild=False):
    where = "status IN ('new','built','approved')" if rebuild else "status='new'"
    rows = db.execute(f"SELECT * FROM leads WHERE {where}").fetchall()
    for r in rows:
        lead = dict(r)
        lead["slug"] = r["slug"] or sites.make_slug(lead)
        sites.write(lead["slug"], sites.render(lead))
        if r["status"] == "new":
            subject, body = mailer.draft(lead)
            db.execute("UPDATE leads SET slug=?, subject=?, body=?, status='built' WHERE id=?",
                       (lead["slug"], subject, body, r["id"]))
    db.commit()
    path = ROOT / "config.json"
    sites.build_showcase(json.loads(path.read_text()) if path.exists() else {})
    return len(rows)


LIVE_STATUS = {"contacted": "sent", "replied": "replied", "won": "won", "no": "optout", "skipped": "skipped"}


def live_export(db, folder):
    """One JSON file per lead, for the live page's database."""
    folder.mkdir(parents=True, exist_ok=True)
    rows = db.execute("SELECT * FROM leads WHERE status IN ('built','skipped') ORDER BY id").fetchall()
    for r in rows:
        doc = {k: r[k] for k in ("name", "niche", "phone", "email", "street", "city", "country")}
        (folder / f"l{r['id']}.json").write_text(json.dumps(
            {**doc, "built": True, "checked": bool(r["checked"]), "why": r["why"], "status": "skipped" if r["status"] == "skipped" else "ready"}), encoding="utf-8")
    return len(rows)


def live_import(db, path):
    """Copy what happened on the live page back here, so nobody is contacted twice.
    Reads a JSON list, or one JSON object per line, of {"id", "data"}."""
    text = path.read_text(encoding="utf-8").strip()
    docs = json.loads(text) if text.startswith("[") else [json.loads(x) for x in text.splitlines() if x.strip()]
    changed = 0
    for d in docs:
        data = d.get("data") or {}
        status = LIVE_STATUS.get(data.get("status"))
        lead = db.execute("SELECT * FROM leads WHERE id=?", (str(d.get("id"))[1:],)).fetchone()
        if not lead:
            continue
        email = clean_email(data.get("email")) or lead["email"]
        if status == "optout":
            suppress(db, email)
        at = data["contactedAt"] / 1000 if data.get("contactedAt") else lead["sent_at"]
        changed += db.execute("UPDATE leads SET email=?, status=?, sent_at=? WHERE id=? AND status IN ('built','approved','sent','replied')",
                              (email, status or lead["status"], at, lead["id"])).rowcount if status or email != lead["email"] else 0
    db.commit()
    return changed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("find", help="find businesses with no website listed")
    s.add_argument("--place", required=True, help='for example "Austin, TX"')
    s.add_argument("--niche", required=True, choices=leads.NICHES)
    s.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("import", help="add leads from a CSV")
    s.add_argument("file")
    s = sub.add_parser("build", help="build demo sites and the sample gallery")
    s.add_argument("--rebuild", action="store_true", help="also redo demos not emailed yet")
    s = sub.add_parser("review", help="open the review page")
    s.add_argument("--port", type=int, default=8765)
    s = sub.add_parser("send", help="show approved emails; add --live to send them")
    s.add_argument("--live", action="store_true")
    s.add_argument("--followups", action="store_true", help="one reminder to people who have not replied")
    s = sub.add_parser("optout", help="never email this address again")
    s.add_argument("email")
    s = sub.add_parser("calls", help="save a call list of leads with a phone but no email")
    s.add_argument("file")
    sub.add_parser("status", help="count leads by stage")
    s = sub.add_parser("live-export", help="write leads as files for the live page")
    s.add_argument("folder", type=Path)
    s = sub.add_parser("live-import", help="copy results from the live page back here")
    s.add_argument("file", type=Path)
    a = p.parse_args()
    db = connect()

    if a.cmd == "find":
        total, usable, added = leads.find(db, a.place, a.niche, a.limit)
        mail = sum(bool(x["email"]) for x in added)
        phone = sum(bool(x["phone"]) for x in added)
        print(f"{total} listed, {usable} with no website listed, {len(added)} new leads added "
              f"({mail} with email, {phone} with phone).")
    elif a.cmd == "import":
        print(f"{leads.import_csv(db, a.file)} new leads added.")
    elif a.cmd == "build":
        print(f"{build(db, a.rebuild)} demos built in {sites.OUT}")
    elif a.cmd == "review":
        dashboard.serve(a.port)
    elif a.cmd == "send":
        config = load_config()
        if a.live:
            print(f"{mailer.send(db, config, a.followups)} sent.")
        else:
            rows = mailer.queue(db, config, a.followups)
            for r in rows:
                m = mailer.compose(config, r, a.followups)
                print(f"To: {m['To']}\nSubject: {m['Subject']}\n\n{m.get_content()}\n{'=' * 60}")
            print(f"{len(rows)} would be sent. Nothing was sent. Add --live to send.")
    elif a.cmd == "live-export":
        print(f"{live_export(db, a.folder)} leads written to {a.folder}")
    elif a.cmd == "live-import":
        print(f"{live_import(db, a.file)} leads updated.")
    elif a.cmd == "optout":
        suppress(db, a.email.strip())
        db.execute("UPDATE leads SET status='optout' WHERE email=?", (a.email.strip().lower(),))
        db.commit()
        print("Done.")
    elif a.cmd == "calls":
        rows = db.execute("SELECT * FROM leads WHERE email='' AND phone!='' AND status='built'").fetchall()
        with open(a.file, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["name", "phone", "street", "city", "niche", "demo"])
            # A leading ' stops spreadsheets running a listing name as a formula.
            safe = lambda v: "'" + v if v[:1] in "=@-+" and v else v
            w.writerows([safe(r[k]) for k in ("name", "phone", "street", "city", "niche")] + [f"/demo/{r['slug']}/"] for r in rows)
        print(f"{len(rows)} leads saved to {a.file}")
    elif a.cmd == "status":
        for r in db.execute("SELECT status, COUNT(*) n, SUM(email!='') e FROM leads GROUP BY status"):
            print(f"{r['status']:12} {r['n']:4}  ({r['e']} with email)")


if __name__ == "__main__":
    sys.exit(main())
