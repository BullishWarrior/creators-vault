"""Local review page. Only listens on this computer."""
import re
import secrets
import urllib.parse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from sites import OUT
from store import clean_email, connect, suppress

TOKEN = secrets.token_urlsafe(24)
TABS = {
    "To review": ("built",), "Ready to send": ("approved",), "Sent": ("sent", "followed_up", "sending", "failed"),
    "Replied": ("replied", "won"), "Closed": ("skipped", "optout"),
}
ACTIONS = {"approve": "approved", "skip": "skipped", "replied": "replied", "won": "won", "optout": "optout", "undo": "built"}
CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.45 system-ui,sans-serif;background:#eef1f3;color:#17212b}
nav{display:flex;flex-wrap:wrap;gap:.25rem;padding:.75rem 1rem;background:#17212b}nav a{color:#dfe6ec;padding:.6rem .8rem;text-decoration:none}
nav a[aria-current]{background:#fff;color:#17212b}main{padding:1rem;max-width:1300px;margin:auto}
article{background:#fff;border:1px solid #cbd3da;margin-bottom:1.25rem;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
@media(max-width:800px){article{grid-template-columns:minmax(0,1fr)}}form,.info{padding:1rem 1.25rem}h2{margin:0;font-size:1.3rem}
iframe{border:0;width:100%;height:100%;min-height:480px;background:#fff}label{display:block;margin:.7rem 0 .2rem;font-weight:600}
input:not([type=checkbox]),textarea{width:100%;font:inherit;padding:.55rem;border:1px solid #8c99a5}textarea{height:15rem}
.check{font-weight:400;padding:.5rem 0}button{font:inherit;padding:.65rem 1rem;border:1px solid #17212b;background:#fff;margin:.6rem .4rem 0 0;cursor:pointer}
button.main{background:#125c3b;border-color:#125c3b;color:#fff}.err{background:#ffe3df;padding:.8rem 1rem}"""


def card(r):
    q = urllib.parse.quote(f"{r['name']} {r['city']}")
    can_email = r["status"] == "built"
    ro = "" if can_email else " readonly"
    buttons = {
        "built": [("approve", "Approve email", "main"), ("skip", "Skip", "")],
        "approved": [("undo", "Move back to review", ""), ("skip", "Skip", "")],
        "skipped": [("undo", "Move back to review", "")], "optout": [],
        "won": [], "replied": [("won", "Won the job", "main"), ("optout", "Said no", "")],
    }.get(r["status"], [("replied", "They replied", "main"), ("won", "Won the job", ""), ("optout", "Said no", "")])
    btns = "".join(f'<button class="{c}" name="action" value="{a}">{t}</button>' for a, t, c in buttons)
    check = '<label class="check"><input type="checkbox" name="verified" value="1"> I searched and they have no website</label>' if can_email else ""
    return f"""<article><form method="post"><input type="hidden" name="token" value="{TOKEN}"><input type="hidden" name="id" value="{r['id']}">
<h2>{escape(r['name'])}</h2><div>{escape(r['niche'])}, {escape(', '.join(x for x in (r['street'], r['city']) if x))}</div>
<div>{escape(r['phone'] or 'No phone listed')} · <a target="_blank" rel="noreferrer" href="https://www.google.com/search?q={q}">Search for them</a> · status: {escape(r['status'])}</div>
<label>Email<input name="email" value="{escape(r['email'])}" placeholder="Not listed. Look on their Facebook page, or call."{ro}></label>
<label>Subject<input name="subject" value="{escape(r['subject'])}"{ro}></label><label>Message<textarea name="body"{ro}>{escape(r['body'])}</textarea></label>
{check}{btns}</form><iframe sandbox loading="lazy" title="Draft site" src="/demo/{escape(r['slug'])}/"></iframe></article>"""


def apply(db, form):
    """Apply one button press. Returns an error message, or ''."""
    lead = db.execute("SELECT * FROM leads WHERE id=?", (form.get("id", ""),)).fetchone()
    action = form.get("action")
    if not lead or action not in ACTIONS:
        return "That lead or action does not exist."
    if action == "approve":
        email = clean_email(form.get("email"))
        if lead["status"] != "built":
            return "Only leads in review can be approved."
        if not email:
            return f"{lead['name']} needs a valid email address before you approve it."
        if form.get("verified") != "1":
            return f"Search for {lead['name']} first, then tick the box. The email says you couldn't find a website."
        if db.execute("SELECT 1 FROM suppressed WHERE email=?", (email,)).fetchone():
            return f"{email} asked not to be contacted."
        subject = " ".join(form.get("subject", "").split())
        body = form.get("body", "").replace("\r\n", "\n").strip()
        if not subject or "{demo_url}" not in body:
            return "The email needs a subject, and {demo_url} somewhere in the message."
        db.execute("UPDATE leads SET email=?, subject=?, body=? WHERE id=?", (email, subject, body, lead["id"]))
    if action == "undo" and lead["status"] not in ("approved", "skipped"):
        return "This lead was already contacted."
    if action == "optout":
        suppress(db, lead["email"])
    db.execute("UPDATE leads SET status=? WHERE id=?", (ACTIONS[action], lead["id"]))
    db.commit()
    return ""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, html, code=200):
        data = html.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        host = self.headers.get("Host", "").rsplit(":", 1)[0]
        if host in ("127.0.0.1", "localhost"):
            return True
        self.reply("Forbidden", 403)
        return False

    def show(self, error=""):
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        tab = query.get("tab", ["To review"])[0]
        tab = tab if tab in TABS else "To review"
        db = connect()
        try:
            links = cards = ""
            for name, statuses in TABS.items():
                marks = ",".join("?" * len(statuses))
                n = db.execute(f"SELECT COUNT(*) FROM leads WHERE status IN ({marks})", statuses).fetchone()[0]
                links += f'<a href="/?tab={urllib.parse.quote(name)}"{" aria-current=page" if name == tab else ""}>{name} ({n})</a>'
                if name == tab:
                    rows = db.execute(f"SELECT * FROM leads WHERE status IN ({marks}) ORDER BY email='', phone='', id LIMIT 25", statuses)
                    cards = "".join(map(card, rows)) or "<p>Nothing here.</p>"
        finally:
            db.close()
        err = f'<p class="err" role="alert">{escape(error)}</p>' if error else ""
        self.reply(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Outreach review</title><style>{CSS}</style><nav>{links}</nav><main>{err}{cards}</main></html>', 400 if error else 200)

    def do_GET(self):
        if not self.local():
            return
        path = urllib.parse.urlsplit(self.path).path
        m = re.fullmatch(r"/demo/([a-z0-9-]+)/", path)
        if m:
            file = OUT / "demo" / m[1] / "index.html"
            return self.reply(file.read_text(encoding="utf-8")) if file.exists() else self.reply("Not built", 404)
        return self.show() if path == "/" else self.reply("Not found", 404)

    def do_POST(self):
        if not self.local():
            return
        size = min(int(self.headers.get("Content-Length") or 0), 200_000)
        form = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
        if not secrets.compare_digest(form.get("token", "").encode(), TOKEN.encode()):
            return self.reply("This page is out of date. Go back and reload it.", 403)
        db = connect()
        try:
            error = apply(db, form)
        finally:
            db.close()
        if error:
            return self.show(error)
        self.send_response(303)
        self.send_header("Location", self.path)
        self.send_header("Content-Length", "0")
        self.end_headers()


def serve(port=8765):
    print(f"Review page: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
