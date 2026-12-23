"""Publishes at most ONE approved, due reel per run."""
import datetime as dt, sys, time, urllib.request
import ig

EARLY = dt.timedelta(minutes=20)   # a 13:00 slot may go out from 12:40


def due(queue, now):
    ready = [q for q in queue if q["status"] == "approved" and q.get("post_at")
             and dt.datetime.fromisoformat(q["post_at"]) <= now + EARLY]
    return min(ready, key=lambda q: dt.datetime.fromisoformat(q["post_at"])) if ready else None


def check_video(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            kind = r.headers.get("Content-Type", "")
    except Exception as e:
        raise ig.IGError(f"Video link not reachable: {url} ({e})") from None
    if "video" not in kind and "octet-stream" not in kind:
        raise ig.IGError(f"Video link returns {kind}: {url}")


def already_posted(cfg, uid, caption):
    """Guards against a double post if an earlier run died after publishing."""
    got = ig.call("GET", f"{cfg['api_base']}/{uid}/media", fields="id,caption,permalink", limit="15")
    return next((m for m in got.get("data", []) if (m.get("caption") or "").strip() == caption.strip()), None)


def publish(cfg, item, wait=10, tries=60):
    uid = ig.account(cfg)
    old = already_posted(cfg, uid, item["caption"])
    if old:
        print("Already on the page, marking as posted.")
        return old["id"], old.get("permalink")
    url = f"{cfg['media_base'].rstrip('/')}/{item['file']}"
    check_video(url)
    params = dict(media_type="REELS", video_url=url, caption=item["caption"], share_to_feed="true")
    if item.get("cover_ms") is not None:
        params["thumb_offset"] = str(item["cover_ms"])
    box = ig.call("POST", f"{cfg['api_base']}/{uid}/media", **params)["id"]
    for _ in range(tries):
        s = ig.call("GET", f"{cfg['api_base']}/{box}", fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise ig.IGError(f"Instagram rejected the video: {s.get('status')}")
        time.sleep(wait)
    else:
        raise ig.IGError("Instagram took too long to process the video")
    mid = ig.call("POST", f"{cfg['api_base']}/{uid}/media_publish", creation_id=box)["id"]
    try:
        link = ig.call("GET", f"{cfg['api_base']}/{mid}", fields="permalink").get("permalink")
    except ig.IGError:
        link = None
    return mid, link


def main(now=None, wait=10):
    cfg, queue = ig.config(), ig.load(ig.QUEUE)
    now = now or dt.datetime.now(dt.timezone.utc)
    item = due(queue, now)
    if not item:
        print("Nothing approved is due.")
        return 0
    if cfg.get("live") is not True:
        print(f"Publishing is OFF. Would have posted: {item['id']}")
        return 0
    try:
        mid, link = publish(cfg, item, wait=wait)
    except ig.IGError as e:
        item["last_error"] = str(e)[:400]
        item["fails"] = item.get("fails", 0) + 1
        if item["fails"] >= 3:
            item["status"] = "failed"
        ig.save(ig.QUEUE, queue)
        print("FAILED:", e)
        return 1
    item.update(status="posted", media_id=mid, permalink=link, posted_at=now.isoformat())
    item.pop("last_error", None)
    ig.save(ig.QUEUE, queue)
    print("Posted", item["id"], link or "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
