import datetime as dt, json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import ig, publish, refresh_token

NOW = dt.datetime(2027, 1, 4, 7, 22, tzinfo=dt.timezone.utc)  # 12:52 IST
TOK = "SECRETTOKEN123"


class Fake(BaseHTTPRequestHandler):
    S = {}
    def log_message(self, *a): pass
    def out(self, o, code=200):
        b = json.dumps(o).encode(); self.send_response(code); self.end_headers(); self.wfile.write(b)
    def do_HEAD(self):
        self.send_response(200 if "a.mp4" in self.path or "b.mp4" in self.path else 404)
        self.send_header("Content-Type", "video/mp4"); self.end_headers()
    def do_GET(self):
        p = urlparse(self.path).path; S = self.S
        if p == "/me": return self.out({"user_id": "9", "username": S["user"]})
        if p == "/me/assigned_instagram_accounts": return self.out({"data": [{"id": "9", "username": u} for u in S["user"].split(",") if u]})
        if p == "/debug_token" and S.get("nodebug"): return self.out({"error": {"code": 100}}, 400)
        if p == "/debug_token": return self.out({"data": {"is_valid": True, "expires_at": S["exp"]}})
        if p == "/9/media": return self.out({"data": S["posted"]})
        if p == "/box": S["polls"] += 1; return self.out({"status_code": "IN_PROGRESS" if S["polls"] < 3 else S["final"]})
        if p == "/refresh_access_token": return self.out({"access_token": "NEWTOK", "expires_in": 5184000})
        return self.out({"permalink": "https://instagram.com/reel/x"})
    def do_POST(self):
        q = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()); S = self.S
        if self.path == "/9/media":
            S["cap"] = q["caption"][0]
            if S.get("deny"): return self.out({"error": "bad " + q["access_token"][0]}, 400)
            return self.out({"id": "box"})
        S["posted"].append({"id": "m1", "caption": S["cap"], "permalink": "https://instagram.com/reel/x"}); S["n"] += 1
        return self.out({"id": "m1"})


@pytest.fixture(params=["unified", "instagram"])
def env(request, tmp_path, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    Fake.S = dict(user="lastkushinc", posted=[], polls=0, final="FINISHED", n=0, exp=0)
    (tmp_path / "queue").mkdir()
    monkeypatch.setattr(ig, "ROOT", str(tmp_path)); monkeypatch.setattr(ig, "QUEUE", str(tmp_path / "queue/queue.json"))
    monkeypatch.setenv("IG_TOKEN", TOK)
    for k in ("http_proxy", "HTTP_PROXY"): monkeypatch.delenv(k, raising=False)
    cfg = dict(live=True, login=request.param, expected_username="lastkushinc", api_base=base, refresh_base=base, media_base=base)
    def setup(status="approved", **c):
        ig.save(str(tmp_path / "config.json"), {**cfg, **c})
        ig.save(ig.QUEUE, [dict(id="b", file="b.mp4", caption="दो B", post_at="2027-01-04T20:00:00+05:30", status=status),
                           dict(id="a", file="a.mp4", caption="Ek A #x", post_at="2027-01-04T13:00:00+05:30", status=status)])
    yield setup; srv.shutdown()

run = lambda now=NOW: publish.main(now=now, wait=0)
st = lambda: {q["id"]: q["status"] for q in ig.load(ig.QUEUE)}

def test_posts_only_due(env):
    env(); assert run() == 0 and Fake.S["n"] == 1 and st() == {"a": "posted", "b": "approved"}
    run(NOW + dt.timedelta(minutes=40)); assert Fake.S["n"] == 1          # backup run doesn't post twice
    Fake.S["polls"] = 0; run(NOW + dt.timedelta(hours=7)); assert Fake.S["n"] == 2 and st()["b"] == "posted"
def test_off_switch(env): env(live=False); run(); assert Fake.S["n"] == 0 and st()["a"] == "approved"
def test_draft_never_posts(env): env(status="draft"); run(); assert Fake.S["n"] == 0
def test_wrong_account(env): env(); Fake.S["user"] = "autopend"; assert run() == 1 and Fake.S["n"] == 0
def test_no_double_after_crash(env):
    env(); Fake.S["posted"] = [{"id": "z", "caption": "Ek A #x"}]; run(); assert Fake.S["n"] == 0 and st()["a"] == "posted"
def test_token_never_leaks(env, capsys):
    env(); Fake.S["deny"] = 1; assert run() == 1
    assert TOK not in capsys.readouterr().out and TOK not in open(ig.QUEUE).read()
def test_gives_up_after_three(env):
    env(); Fake.S["final"] = "ERROR"; [run() for _ in range(3)]; assert st()["a"] == "failed" and Fake.S["n"] == 0
def test_refresh(env, monkeypatch):
    env(login='instagram'); got = {}; monkeypatch.setattr(subprocess, "run", lambda c, **k: got.update(k)); refresh_token.main(); assert got["input"] == "NEWTOK"
def test_unified_rejects_extra_accounts(env):
    env(login="unified"); Fake.S["user"] = "lastkushinc,autopend"; assert run() == 1 and Fake.S["n"] == 0
def test_unified_expiry_warning(env):
    env(login="unified"); refresh_token.main(); Fake.S["exp"] = 1
    with pytest.raises(ig.IGError): refresh_token.main()
def test_unified_expiry_lookup_refused(env):
    env(login="unified"); Fake.S["nodebug"] = 1; refresh_token.main()
