"""Small Instagram API client. Standard library only. Never prints the token."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "queue", "queue.json")


class IGError(RuntimeError):
    pass


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def config():
    return load(os.path.join(ROOT, "config.json"))


def token():
    t = os.environ.get("IG_TOKEN", "").strip()
    if not t:
        raise IGError("IG_TOKEN secret is missing")
    return t


def clean(text):
    t = os.environ.get("IG_TOKEN", "").strip()
    if t:
        text = text.replace(t, "***").replace(urllib.parse.quote(t), "***")
    return re.sub(r"(access_token|input_token)=[^&\s\"']+", r"\1=***", text)


def call(method, url, **params):
    data = urllib.parse.urlencode({**params, "access_token": token()})
    if method == "GET":
        req = urllib.request.Request(url + "?" + data)
    else:
        req = urllib.request.Request(url, data=data.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise IGError(clean(f"{method} {url} -> {e.code}: {e.read().decode(errors='replace')[:600]}")) from None
    except urllib.error.URLError as e:
        raise IGError(clean(f"{method} {url} -> {e.reason}")) from None


def account(cfg):
    """Returns the page's account id, and stops if the token doesn't cover exactly that page."""
    want = cfg["expected_username"]
    if cfg.get("login") == "unified":
        got = call("GET", cfg["api_base"] + "/me/assigned_instagram_accounts", fields="id,username").get("data", [])
        extra = [a.get("username") for a in got if a.get("username") != want]
        if extra:
            raise IGError("Token also covers other Instagram accounts. Make one for the page alone. Stopping.")
        if not got:
            raise IGError(f"Token doesn't cover @{want}. Stopping.")
        return got[0]["id"]
    me = call("GET", cfg["api_base"] + "/me", fields="user_id,username")
    if me.get("username") != want:
        raise IGError(f"Token is for a different account; expected @{want}. Stopping.")
    return me["user_id"]


def days_left(cfg):
    """Days until the token stops working. None if it doesn't expire or Meta won't say.

    Meta refuses this lookup for some token types, so a refusal isn't an error:
    account() has already proved that the token works."""
    try:
        d = call("GET", cfg["api_base"] + "/debug_token", input_token=token())["data"]
    except IGError:
        return None
    if not d.get("is_valid", True):
        raise IGError("Token is no longer valid")
    at = d.get("expires_at") or 0
    return None if at == 0 else int((at - time.time()) // 86400)
