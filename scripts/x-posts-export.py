#!/usr/bin/env python3
"""X posts for the story pages' "What people say" box (site test sp1, version b; Kevin's go, 30 Nov 2026).

Reads the Studio's reactions table (D1; filled by scripts/x-reactions.py) and writes data/x-posts.json: per story slug
up to 3 public X posts from the last 30 days, only rows with on_screen_ok = 1 (text only, not a reply, past the
never-on-screen filter), most liked first. Only what the page shows is kept: name, @handle, day, likes, the post's own
words (links taken out, swear words starred, shortened at a word with "…", never reworded) and its x.com address.
The page shows them as plain text with a "View on X" link; nothing loads from X. scripts/build-pages.js reads the file
if it is there.

    python3 scripts/x-posts-export.py          the daily news run, before node scripts/build-pages.js
    python3 scripts/x-posts-export.py --dry    show what would be written

Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID (the same D1 database as x-reactions.py).
"""
import json, os, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "x-posts.json")
DB_ID = "8209584b-6109-45f6-9367-5befe0f080a5"    # the Studio's database (as in x-reactions.py)
DAYS, PER_STORY, MOST = 30, 3, 240
SWEAR = re.compile(r"\b(f+u+c+k\w*|motherf\w+|s+h+i+t+\w*|bullshit\w*|bitch\w*|asshole\w*|dickhead\w*|bastard\w*|wtf)\b", re.I)
POST_URL = re.compile(r"^https://(x|twitter)\.com/(\w{1,15})/status/(\d{5,25})$")
STOP = set("""about after again also from have here into just more most news only over said says than that their them
then there they this what when where which while will with your yours new now app apps iphone android update updates
users user people adds gets lets makes free first last week today year mac windows ios""".split())


def short(name):
    """An app's short name: "Hex: voice dictation keyboard" -> "Hex"."""
    return re.split(r"\s*(?::|\s-\s|\s–\s|\s\|\s)", str(name or ""))[0].strip()


def relevant(text, story):
    """Kevin's site shows only posts about the story itself (30 Nov 2026): the post names one of the story's apps AND
    shares a distinctive headline word with it, so name clashes ("Alfred" the footballer) and a brand's unrelated
    adverts stay off the page."""
    low = text.lower()
    names = [short(a if isinstance(a, str) else (a or {}).get("name", "")) for a in (story.get("apps") or [])]
    names = [n for n in names if len(n) >= 3]
    if not names or not any(re.search(r"(?<![\w])%s(?![\w])" % re.escape(n.lower()), low) for n in names):
        return False
    app_words = set(w for n in names for w in re.findall(r"[a-z0-9]+", n.lower()))
    head = [w for w in re.findall(r"[a-z][a-z0-9]+", str(story.get("head", "")).lower())
            if len(w) >= 4 and w not in STOP and w not in app_words]
    return any(re.search(r"(?<![a-z])%s" % re.escape(w[:5]), low) for w in head)


def query(sql, params=None):
    for k in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"):
        if not os.environ.get(k):
            sys.exit("%s is not set." % k)
    url = "https://api.cloudflare.com/client/v4/accounts/%s/d1/database/%s/query" % (os.environ["CLOUDFLARE_ACCOUNT_ID"], DB_ID)
    req = urllib.request.Request(url, json.dumps({"sql": sql, "params": params or []}).encode(),
                                 {"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"], "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))["result"][0]["results"]
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            if attempt == 3:
                sys.exit("Database error: %s" % (e.read().decode()[:300] if isinstance(e, urllib.error.HTTPError) else e))
            time.sleep(2 ** attempt)


def words(text):
    """The post's own words (as on the video's "ON X" card): links out, swear words starred, shortened at a word."""
    t = re.sub(r"https?://\S+", "", str(text or ""))
    t = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", t)).strip()
    t = SWEAR.sub(lambda m: m.group(0)[0] + "*" * min(3, len(m.group(0)) - 1), t)
    if len(t) > MOST:
        cut = t[:MOST]
        end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
        t = (cut[:end + 1] if end > MOST * 0.6 else cut[:cut.rfind(" ")].rstrip(",;:-")) + " …"
    return t


def main():
    dry = "--dry" in sys.argv
    since = (datetime.now(timezone.utc) - timedelta(days=DAYS)).strftime("%Y-%m-%d")
    rows = query("""SELECT s.slug, r.author, r.handle, r.likes, r.posted, r.text, r.url FROM reactions r
                    JOIN scripts s ON s.id = r.script_id
                    WHERE r.platform = 'x' AND r.on_screen_ok = 1 AND s.slug IS NOT NULL AND s.slug != ''
                      AND s.day >= ? ORDER BY s.slug, COALESCE(r.likes, 0) DESC, r.id""", [since])
    stories = {}
    for f in os.listdir(os.path.join(ROOT, "data", "news")):
        if f.endswith(".json"):
            try:
                stories[f[:-5]] = json.load(open(os.path.join(ROOT, "data", "news", f), encoding="utf-8"))
            except ValueError:
                pass
    posts = {}
    for r in rows:
        slug, url = r["slug"], (r["url"] or "").strip().replace("https://twitter.com/", "https://x.com/")
        m = POST_URL.match(url)
        text = words(r["text"])
        if slug not in stories or not m or len(text) < 12 or len(posts.get(slug, [])) >= PER_STORY:
            continue
        if any(p["url"] == url or p["text"][:60].lower() == text[:60].lower() for p in posts.get(slug, [])) \
                or not relevant(r["text"] or "", stories[slug]):
            continue
        posts.setdefault(slug, []).append({
            "name": str(r["author"] or m.group(2))[:60], "handle": str(r["handle"] or m.group(2))[:15],
            "date": str(r["posted"] or "")[:10], "likes": int(r["likes"] or 0), "text": text, "url": url})
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "days": DAYS,
            "posts": {k: posts[k] for k in sorted(posts)}}
    n = sum(len(v) for v in posts.values())
    if dry:
        for k, v in data["posts"].items():
            for p in v:
                print("%s | @%s %d likes | %s" % (k[:50], p["handle"], p["likes"], p["text"][:90].replace("\n", " ")))
        print("%d posts for %d stories (not written)." % (n, len(posts)))
        return
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("data/x-posts.json: %d posts for %d stories (last %d days, %d KB)." % (n, len(posts), DAYS, os.path.getsize(OUT) // 1024))


if __name__ == "__main__":
    main()
