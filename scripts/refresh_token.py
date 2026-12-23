"""Renews the 60-day Instagram token and saves it back as the IG_TOKEN secret."""
import subprocess, sys
import ig


def main():
    cfg = ig.config()
    ig.account(cfg)
    if cfg.get("login") == "unified":
        left = ig.days_left(cfg)
        if left is not None and left < 14:
            raise ig.IGError(f"Token expires in {left} days. Generate a new one and update IG_TOKEN.")
        print("Token OK,", "no expiry date reported" if left is None else f"{left} days left")
        return
    r = ig.call("GET", cfg["refresh_base"] + "/refresh_access_token", grant_type="ig_refresh_token")
    print(f"::add-mask::{r['access_token']}")
    subprocess.run(["gh", "secret", "set", "IG_TOKEN"], input=r["access_token"], text=True, check=True)
    print(f"Token renewed for {r['expires_in'] // 86400} more days.")


if __name__ == "__main__":
    try:
        main()
    except ig.IGError as e:
        print("FAILED:", e)
        sys.exit(1)
