"""Read-only connection test: confirms the token belongs to the right page. Posts nothing."""
import sys
import ig
try:
    cfg = ig.config()
    uid = ig.account(cfg)
    lim = ig.call("GET", f"{cfg['api_base']}/{uid}/content_publishing_limit", fields="quota_usage,config")
    print(f"Connected to @{cfg['expected_username']}. Publishing is {'ON' if cfg.get('live') is True else 'OFF'}.")
    print("Publishing permission OK:", lim.get("data"))
    if cfg.get('login') == 'unified':
        left = ig.days_left(cfg)
        print('Token OK,', 'no expiry date reported' if left is None else f'{left} days left')
except ig.IGError as e:
    print("FAILED:", e)
    sys.exit(1)
