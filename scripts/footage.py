"""Finds and cuts footage that its owner has licensed for reuse. Refuses everything else.

  python3 scripts/footage.py transcribe "<Commons file title>" <id>
  python3 scripts/footage.py cut "<Commons file title>" <id> <start s> <end s>

Accepted: CC0, public domain, CC BY. Not accepted: ShareAlike, NonCommercial, NoDerivs or
anything without a clear licence. YouTube imports also need Commons' licence review.
"""
import html, json, os, re, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "LastKushPublisher/1.0 (https://github.com/satyum105/lastkush-publisher)"}
OK = re.compile(r"^(CC BY \d\.\d|CC0.*|Public domain)$", re.I)


def plain(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def allowed(licence, cats):
    """Returns a reason to refuse, or None when the footage can be used."""
    if not OK.match(licence or ""): return f"licence not accepted: {licence or 'none stated'}"
    text = " | ".join(cats).lower()
    if "review needed" in text or "possible copyright" in text or "deletion requests" in text: return "licence not confirmed yet"
    if "videos from youtube" in text and "reviewed licenses" not in text: return "YouTube import without a licence review"
    return None


def lookup(title):
    q = urllib.parse.urlencode(dict(action="query", format="json", titles="File:" + title, prop="imageinfo|categories",
        iiprop="url|size|extmetadata", cllimit="max", redirects="1"))
    with urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=60) as r:
        page = next(iter(json.load(r)["query"]["pages"].values()))
    if "imageinfo" not in page: sys.exit("No such file: " + title)
    i = page["imageinfo"][0]; m = i["extmetadata"]; g = lambda k: plain(m.get(k, {}).get("value"))
    cats = [c["title"].split(":", 1)[1] for c in page.get("categories", [])]
    info = dict(title=title, url=i["url"], page=i["descriptionurl"], licence=g("LicenseShortName"), licence_url=g("LicenseUrl"),
                author=g("Attribution") or g("Artist"), date=g("DateTimeOriginal"), size_mb=round(i["size"] / 1e6), categories=cats)
    bad = allowed(info["licence"], cats)
    if bad: sys.exit(f"REFUSED {title}: {bad}")
    return info


def sound(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype("float32") / 32768


def main():
    mode, title, sid = sys.argv[1:4]
    assert re.fullmatch(r"[a-z0-9_]+", sid)
    info = lookup(title); d = os.path.join(ROOT, "footage", sid); os.makedirs(d, exist_ok=True)
    json.dump(info, open(os.path.join(d, "licence.json"), "w"), indent=2, ensure_ascii=False)
    print("Licence OK:", info["licence"], "|", info["author"], "|", info["size_mb"], "MB")
    src = "/tmp/source" + os.path.splitext(info["url"])[1]
    with urllib.request.urlopen(urllib.request.Request(info["url"], headers=UA), timeout=120) as r, open(src, "wb") as f:
        while b := r.read(1 << 20): f.write(b)
    if mode == "transcribe":
        from faster_whisper import WhisperModel
        audio = sound(src)
        segs, _ = WhisperModel("small.en", compute_type="int8", cpu_threads=4).transcribe(audio, vad_filter=True, beam_size=1)
        with open(os.path.join(d, "transcript.txt"), "w") as f:
            for s in segs: f.write(f"{s.start:.1f}\t{s.end:.1f}\t{s.text.strip()}\n")
    else:
        a, b = float(sys.argv[4]), float(sys.argv[5])
        assert 0 < b - a <= 20, "Keep a clip under 20 seconds"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a), "-i", src, "-t", str(b - a), "-r", "30", "-c:v", "libx264",
            "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", os.path.join(d, f"clip_{a:g}_{b:g}.mp4")], check=True)
        audio = sound(os.path.join(d, f"clip_{a:g}_{b:g}.mp4"))
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel("medium.en", compute_type="int8", cpu_threads=4).transcribe(audio, word_timestamps=True)
        words = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for x in segs for w in x.words]
        json.dump(words, open(os.path.join(d, f"clip_{a:g}_{b:g}.words.json"), "w"))


if __name__ == "__main__":
    main()
