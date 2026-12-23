"""Saves views, shares, saves and likes for posted reels to queue/insights.json."""
import datetime as dt, os, sys
import ig

METRICS = "views,reach,likes,comments,shares,saved"


def main():
    cfg = ig.config()
    ig.account(cfg)
    out = []
    for q in ig.load(ig.QUEUE):
        if q["status"] != "posted":
            continue
        try:
            d = ig.call("GET", f"{cfg['api_base']}/{q['media_id']}/insights", metric=METRICS)["data"]
            out.append({"id": q["id"], "format": q.get("format"),
                        **{m["name"]: m["values"][0]["value"] for m in d}})
        except ig.IGError as e:
            print("Skipped", q["id"], e)
    ig.save(os.path.join(ig.ROOT, "queue", "insights.json"),
            {"updated": dt.datetime.now(dt.timezone.utc).isoformat(), "reels": out})
    print(f"Saved numbers for {len(out)} reels.")


if __name__ == "__main__":
    try:
        main()
    except ig.IGError as e:
        print("FAILED:", e)
        sys.exit(1)
