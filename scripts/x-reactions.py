#!/usr/bin/env python3
"""X posts about the day's stories, for the presenter's "What people say" box, the scripts' credited X sentence and the
video's "ON X" card (15 Nov 2026; wider search, review posts, fallback and X lines since 30 Nov).

Kevin, 13-14 Nov: "track those also in some way for each article to might find interesting reviews, opinions or
comments"; "if something goes viral and we credited (or showed the X user name) we might get exposure ... as long as its
100% safe for youtube". 30 Nov: "go for the X fix: wider search, fallback sources, X lines in scripts, review posts with
the reporter's take". Rules: NEWS.md "What people say".

Per full story (roundups are skipped) two X searches through Apify (Kevin's account; the key is the cloud environment's
network secret for api.apify.com, so this runs in the news session, not in the Studio's Worker): scrape.badger's
twitter-tweets-scraper, Advanced Search, "Top" (12 posts) and "Latest" (8 posts), merged, no replies. The query uses the
app's SHORT name in quotes ("Hex: voice dictation keyboard" -> "Hex"; a ":" inside the quotes gave HTTP 400): a known
company or product with a headline word over 3 days; a small new app by its name alone over 14 days, OR its maker's own
account (a handle already seen as the maker, or the app's name as a handle). Searching the App Store link (url:) found
nothing in a test on 30 Nov, so it isn't used. About $0.15 per 1,000 posts; it stops at $5 a month (MONTH_CAP; Kevin's
free credit is $5), counting both our own tally and what Apify reports for the month.

Kept (written into the Studio's reactions table, D1): English, the app named in the text (the maker's own account may
leave it out), no spam; small accounts too, as material for the presenter. info.kind: "maker" (the app's or company's
own account), "review" (first-hand: tried it, been using it, switched to it, worth it, love/hate it ...), "opinion" or
"mention". on_screen_ok = 1 when the post may be shown in the video: text only (no photo or video), not a reply, none of
the never-on-screen things below, @mentions only of the story's companies, and either a big voice (the maker, 10k+
followers, 500+ likes; a small app's post with 50+ likes) or a review or opinion from an account with 1k+ followers or
20+ likes. Stories where X keeps nothing get Bluesky and Hacker News posts instead (no key needed; never on screen).

  python3 scripts/x-reactions.py            the newest script day (the day the news run just saved)
  python3 scripts/x-reactions.py 2026-11-14 that day
  python3 scripts/x-reactions.py --dry      show what would be kept; writes only the spend tally (the searches still cost)
  --again                                   also search stories that already have X posts (new posts are added)
  --limit=N                                 at most N stories
  python3 scripts/x-reactions.py --lines 2026-11-30 > /tmp/xlines.json
        for each script of that day not worked on yet: its best on-screen X post and up to 3 other kept posts, plus the
        script itself ready for news-scripts.py save (NEWS.md "What people say", "X lines in the scripts")

Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID (D1) and the Apify network secret (sent as "proxy-injected").
"""
import concurrent.futures as cf, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_ID = "8209584b-6109-45f6-9367-5befe0f080a5"
ACTOR = "https://api.apify.com/v2/acts/scrape.badger~twitter-tweets-scraper/run-sync-get-dataset-items?timeout=270"
PER_POST = 0.00015                    # dollars per post returned
MONTH_CAP = 5.0                       # dollars a month (Kevin's free credit is $5; $3 until 30 Nov, raised for Top + Latest)
TOP_N, LATEST_N = 12, 8               # posts per search; at most 20 per story
MAX_STORIES = 60
KEEP = 8                              # rows kept per story
FALLBACK_EACH = 4                     # Bluesky and Hacker News rows per story when X keeps nothing

STOP = set(("a an the and or of to in on for with by at from is are was its it this that new now out how why what your you can "
            "will gets get adds add more about after over into up down vs app apps update november december october find works working "
            "stops explained right does").split())
# Never on screen, even starred (Kevin, 15 Nov: "slurs or very harsh opinions or something outlandish we can censor it and
# make a joke over it"; strong opinions are welcome, but YouTube's hate and harassment rules apply to the whole video):
# slurs and attacks on people for who they are, threats, adult content, politics, medical or money claims, personal data,
# children. A first filter only; the director and the editor's eye do the rest.
NEVER = re.compile(r"\b(n[i1]gg\w*|f[a4]gg?[o0]t\w*|retard\w*|tranny|k[i1]ke|sp[i1]c|ch[i1]nk|wetback|"
                   r"kill (yo)?u|kill (him|her|them)|kys|die in|shoot|bomb|rape\w*|nazi\w*|hitler|"
                   r"porn\w*|nsfw|nude\w*|onlyfans|sex\w*|horny|"
                   r"trump|biden|harris|vance|musk|democrat\w*|republican\w*|maga|liberal\w*|leftist\w*|election\w*|gaza|israel\w*|"
                   r"palestin\w*|ukraine|russia\w*|putin|abortion|immigra\w*|government|minister\w*|parliament|taxation|tories|tory|"
                   r"labour party|congress\w*|senat\w*|"
                   r"cure\w*|cancer|vaccin\w*|covid|diagnos\w*|invest\w*|crypto\w*|bitcoin|stock (price|tip)|guaranteed|profit\w*|"
                   r"my (son|daughter|kid|kids|child)|minor|teen\w*|"
                   r"allegedly|rumou?red to be|is a (scammer|fraud|liar|criminal))\b", re.I)
PERSONAL = re.compile(r"(\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|[\w.+-]+@[\w-]+\.[a-z]{2,})", re.I)
SPAM = re.compile(r"(check out my|my channel|giveaway|promo code|discount code|use (my )?code|referral|dm me|contact me|earn \$|"
                  r"follow (me|us|@\w+) for|airdrop|join (my|our) (whats ?app|telegram)|first!)", re.I)
OWN_WORDS = re.compile(r"\b(app|apps|ios|iphone|ipad|android|app store|play store|testflight|download\w*|launch\w*|beta|"
                       r"version|update|feature\w*)\b", re.I)   # the maker's own post that doesn't name the app
TICKER = re.compile(r"\$[A-Z]{2,5}\b")
SWEAR = re.compile(r"(f+u+c+k|cunt|shit|bitch|asshole|dick|pussy|whore|slut)", re.I)   # in a name or handle: never kept
APP_WORDS = re.compile(r"\b(app|apps|ios|iphone|ipad|android|mac|macos|app store|play store|download|launch\w*|beta|update|"
                       r"subscription|free trial|testflight|indie|built|made|shipped)\b", re.I)
# first-hand posts (30 Nov, Kevin: "review posts with the reporter's take")
REVIEW = re.compile(r"\b(i(?:'ve| have)? (?:just |finally |now )?(?:tried|tested|downloaded|bought|paid for|installed|switched to|started using)|"
                    r"i(?:'ve| have)? been using|been using|i(?:'m| am) (?:now )?using|i use|switched (?:to|from|over)|my review|"
                    r"review(?:ed)?|hands[- ]on|first impressions?|worth it|not worth|worth the|"
                    r"i (?:love|hate|like|dislike|can't stand|don't like) (?:it|this|that|the|how|using)|loving (?:it|this|the)|"
                    r"(?:been|is) a lifesaver|deleted (?:it|the app)|uninstalled|cancell?ed my)\b", re.I)
OPINION = re.compile(r"\b(i think|i feel|imo|imho|honestly|in my opinion|unpopular opinion|hot take|i (?:wish|prefer|hope|miss)|"
                     r"this is (?:great|terrible|bad|good|wild|huge|annoying|awful|nice|cool|smart|dumb|a mess)|"
                     r"(?:so|really|pretty|very) (?:good|bad|useful|annoying|frustrating|cool)|finally|why (?:does|is|would|can't)|"
                     r"not a fan|big fan|love (?:it|this|that)|hate (?:it|this|that))\b", re.I)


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


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def short_name(app):
    """The name people write: "Hex: voice dictation keyboard" -> "Hex", "Gran Memo, talking alarm clock" -> "Gran Memo"."""
    s = str(app or "").replace('"', "").strip()
    for sep in (":", " - ", " – ", " — ", " | ", ", "):
        cut = s.split(sep)[0].strip()
        if sep in s and len(alnum(cut)) >= 2:
            s = cut
    return s


def named(app, text):
    """Is the app named in the text as a word of its own ("TCG.gg", "Hex", not "Hexagon")?"""
    return bool(app) and bool(re.search(r"(?<![\w.#@$])%s(?![\w])" % re.escape(app), text, re.I))   # not "#TOVO"


def near(app, text):
    """A small app's name with an app word close by ("CHOPSHOP Sampler is cooking in the AppStore"), so a coach's #TOVO
    or a garage called Chopshop doesn't count."""
    a = re.escape(app)
    w = APP_WORDS.pattern
    return bool(re.search(r"(?<![\w.#@$])%s(?!\w).{0,60}%s|%s.{0,60}(?<![\w.#@$])%s(?!\w)" % (a, w, w, a), text, re.I | re.S))


def story_of(slug):
    try:
        return json.load(open(os.path.join(ROOT, "data", "news", "%s.json" % slug), encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return {}


def maker_handles():
    """Handles already kept as an app's own account: {handle (lower case): app or author name}."""
    out = {}
    for r in query("SELECT DISTINCT handle, author, info FROM reactions WHERE platform = 'x' AND info LIKE '%\"maker\": true%'") or []:
        try:
            info = json.loads(r.get("info") or "{}")
        except ValueError:
            info = {}
        if r.get("handle"):
            out[r["handle"].lower()] = (info.get("app") or "") + " " + (r.get("author") or "")
    return out


def plan(s, makers=None):
    """{app, full, small, queries} for a script, or None and why when it's skipped."""
    info = {}
    try:
        info = json.loads(s.get("traction_info") or "{}") or {}
    except ValueError:
        pass
    page = story_of(s.get("slug")) if s.get("slug") else {}
    apps = [a if isinstance(a, str) else (a or {}).get("name", "") for a in (page.get("apps") or [])]
    full = (apps[0] if apps else "") or info.get("app") or ""
    if not full:
        return None, "no app"
    if page.get("list"):
        return None, "a roundup"
    app = short_name(full)
    # a known company or product: the press has it, or people search it or make videos about it
    known = (info.get("outlets") or 0) >= 3 or (info.get("suggest") or 0) >= 5 or (info.get("videos") or 0) >= 1
    small = not known or (page.get("tag") == "New app" and (info.get("outlets") or 0) < 3)
    if page.get("tag") == "Explainer":
        # 30 Nov: an explainer names big apps ("Facebook" in "App changes in December"); X has little to say about a
        # how-to, so it's searched only when its headline is about the app, with a headline word
        if not named(app, s.get("head") or ""):
            return None, "an explainer"
        small = False
    if small:
        # Kevin, 16 Nov: "I thought we search all posts and accounts for infos regardless from whom and then decide":
        # small new apps by their name alone over 14 days (a launch post is often older than the story), or posts of
        # their own account (30 Nov): a handle kept before as this app's maker, else the app's name as a handle when
        # it's distinctive. judge() keeps the maker's own posts and clear talk about the app, and drops name clashes.
        key = alnum(app)
        handles = sorted(h for h, who in (makers or {}).items() if len(key) >= 4 and (key[:8] in alnum(h + who)))[:2]
        if 6 <= len(key) <= 15 and key not in handles:
            handles.append(key)
        since = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d")
        who = " OR ".join(['"%s"' % app] + ["from:%s" % h for h in handles])
        q = "%s lang:en since:%s -filter:replies" % ("(%s)" % who if handles else who, since)
    else:
        words = [w for w in re.findall(r"[A-Za-z][\w.+-]*", s.get("head") or "")
                 if len(w) > 3 and w.lower() not in STOP and alnum(w) not in alnum(full)]
        since = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")
        q = ('"%s" %s lang:en since:%s -filter:replies' % (app, words[0] if words else "", since)).replace("  ", " ")
    return dict(app=app, full=full, small=small, since=since, queries=[(q, "Top", TOP_N), (q, "Latest", LATEST_N)]), None


def search(q, kind="Top", n=TOP_N):
    body = json.dumps({"mode": "Advanced Search", "query": q, "query_type": kind, "max_results": n}).encode()
    req = urllib.request.Request(ACTOR, body, {"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})
    for attempt in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=290))
            break
        except urllib.error.HTTPError as e:
            # 402: too many runs at once for the account's memory (30 Nov, with 6 at a time); wait and try again
            if e.code not in (402, 429) or attempt == 3:
                return {"error": str(e)[:200]}
            time.sleep(8 * (attempt + 1))
        except Exception as e:
            return {"error": str(e)[:200]}
    return [t for t in d if isinstance(t, dict) and t.get("text") and not t.get("noResults")] if isinstance(d, list) else []


def apify_spent():
    """What Apify counts for this usage month in dollars (all paid actors), or None when it can't be read."""
    req = urllib.request.Request("https://api.apify.com/v2/users/me/usage/monthly", headers={"Authorization": "Bearer proxy-injected"})
    try:
        return float(json.load(urllib.request.urlopen(req, timeout=30))["data"]["totalUsageCreditsUsdAfterVolumeDiscount"])
    except Exception:
        return None


def kind_of(text, maker):
    return "maker" if maker else "review" if REVIEW.search(text) else "opinion" if OPINION.search(text) else "mention"


def judge(t, app, head, small=False, makers=None):
    """-> None (not kept) or (row fields, on_screen_ok). app: the short name. small = a small new app (16 Nov): the maker's
    own account counts at any size and may leave the name out; other posts need app words (no name clashes like
    "Bobara" -> "Nobara"). Small accounts are kept as material (30 Nov); only the screen needs reach."""
    text = html.unescape(re.sub(r"https?://\S+", "", t.get("full_text") or t.get("text") or "")).strip()
    letters = len(re.findall(r"[^\W\d_]", text))
    if t.get("lang") not in (None, "en") or t.get("is_retweet") or letters < 40 or letters > 700 or SPAM.search(text):
        return None
    handle, name, fol, likes = t.get("username") or "", t.get("user_name") or "", t.get("user_followers_count") or 0, t.get("favorite_count") or 0
    if TICKER.search(text) or SWEAR.search(handle + " " + name):
        return None
    key = alnum(handle)[:6] or "-"
    if small:
        own = len(alnum(app)) >= 3 and (alnum(app)[:8] in alnum(handle + name) or handle.lower() in (makers or {}))
        # 30 Nov: a name match alone isn't enough ("NuggetsLead" for the Nuggets app): the post must talk about an app
        maker = (own and ((named(app, text) and APP_WORDS.search(text)) or OWN_WORDS.search(text))) or bool(re.search(
            r"\b(introducing|we(?:'ve| have)? (?:just )?(?:launched|built|made|shipped)|i(?:'ve| have)? (?:just )?(?:launched|built|made|shipped))\b[^.!?]{0,40}"
            + re.escape(app), text, re.I))           # the founder: "Introducing GotEmail", "I launched Remindly"
        if not maker and not near(app, text):
            return None
    else:
        if not named(app, text):
            return None
        # the company's own account: its handle or name starts with the app's name (not @Cointelegraph for Telegram)
        # (30 Nov: by the handle only; a display name starting with "HMD" made a fan account the maker)
        maker = len(key) >= 4 and fol >= 5000 and (key in alnum(head) or alnum(handle).startswith(alnum(app)[:6]))
    kind = kind_of(text, maker)
    mentions = [m.get("username", "").lower() for m in (t.get("user_mentions") or [])]
    reply = t.get("conversation_id") and t.get("conversation_id") != t.get("id")
    safe = ((not t.get("media") or (small and maker)) and not reply and not NEVER.search(text) and not PERSONAL.search(text)
            and all(alnum(m)[:5] in alnum(head) for m in mentions))        # @mentions only of the companies in the story
    big = maker or fol >= 10000 or likes >= 500 or (small and likes >= 50)
    voice = kind in ("review", "opinion") and (fol >= 1000 or likes >= 20)   # 30 Nov: a reviewer or a clear opinion
    ok = bool(safe and (big or voice))
    try:
        posted = datetime.strptime(t.get("created_at", ""), "%a %b %d %H:%M:%S %z %Y").astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        posted = None
    return dict(author=name[:80], handle=handle[:40], followers=fol, text=text[:1200], likes=likes, posted=posted,
                url="https://x.com/%s/status/%s" % (handle, t.get("id")), maker=bool(maker), kind=kind), ok


# ---------- Bluesky and Hacker News when X keeps nothing (never on screen)
ENGLISH = re.compile(r"\b(the|and|is|it|this|that|to|of|for|with|not|but|have|just|they|was|are|you|i)\b", re.I)


def material_ok(text, app, small=False):
    """A Bluesky post or Hacker News comment worth showing the presenter (the filters of src/reactions.js, plus the app
    named and the never-list; a small app's name also needs app words: "chopshop" is a garage too)."""
    letters = len(re.findall(r"[^\W\d_]", text))
    if letters < 40 or letters > 700 or SPAM.search(text) or NEVER.search(text) or PERSONAL.search(text):
        return False
    if len(ENGLISH.findall(text)) < 2 or text == text.upper() or re.search(r"(.)\1{5,}", text):
        return False
    return near(app, text) if small else named(app, text)


def get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "useandlike-news/1.0", "Accept": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def clean(text):
    t = re.sub(r"<p>", "\n", str(text or ""), flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", t)).strip()


def bluesky(p, word=""):
    q = ('"%s" %s' % (p["app"], word)).strip()
    since = datetime.strptime(p["since"], "%Y-%m-%d").strftime("%Y-%m-%dT00:00:00Z")
    try:
        d = get_json("https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?" + urllib.parse.urlencode(
            {"q": q, "sort": "top", "lang": "en", "limit": 25, "since": since}))
    except Exception as e:
        return {"error": "Bluesky: %s" % str(e)[:120]}
    out = []
    for x in d.get("posts") or []:
        a = x.get("author") or {}
        if any(l.get("val") == "!no-unauthenticated" for l in a.get("labels") or []):
            continue                                    # the author asked not to be shown to people who aren't logged in
        rec = x.get("record") or {}
        text = clean(rec.get("text"))
        if not material_ok(text, p["app"], p["small"]):
            continue
        handle = a.get("handle") or ""
        out.append(dict(platform="bluesky", author=(a.get("displayName") or handle)[:80], handle=handle[:60], followers=None,
                        text=text[:1200], likes=x.get("likeCount") or 0, posted=str(rec.get("createdAt") or "")[:19].replace("T", " ") or None,
                        url="https://bsky.app/profile/%s/post/%s" % (handle, str(x.get("uri") or "").split("/")[-1]),
                        kind=kind_of(text, False), where=None))
    return sorted(out, key=lambda r: -(r["likes"] or 0))[:FALLBACK_EACH]


def hacker_news(p, word=""):
    since = int(datetime.strptime(p["since"], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    try:
        d = get_json("https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(
            {"query": ("%s %s" % (p["app"], word)).strip(), "tags": "comment", "numericFilters": "created_at_i>%d" % since, "hitsPerPage": 30}))
    except Exception as e:
        return {"error": "Hacker News: %s" % str(e)[:120]}
    out = []
    for h in d.get("hits") or []:
        text = clean(h.get("comment_text"))
        if not h.get("author") or not material_ok(text, p["app"], p["small"]):
            continue
        out.append(dict(platform="hn", author=h["author"][:80], handle=h["author"][:80], followers=None, text=text[:1200],
                        likes=None, posted=str(h.get("created_at") or "")[:19].replace("T", " ") or None,
                        url="https://news.ycombinator.com/item?id=%s" % h.get("objectID"), kind=kind_of(text, False),
                        where=str(h.get("story_title") or "")[:120] or None))
    return out[:FALLBACK_EACH]


def head_word(p, head):
    if p["small"]:
        return ""
    ws = [w for w in re.findall(r"[A-Za-z][\w.+-]*", head or "") if len(w) > 3 and w.lower() not in STOP and alnum(w) not in alnum(p["full"])]
    return ws[0] if ws else ""


# ---------- X lines for the scripts
def lines(day):
    """For each script of <day> not worked on yet (draft, not edited, not struck): its best on-screen X post (the maker's
    own first, then a review, then the most liked) and up to 3 other kept posts of any platform as material, with the
    script ready for news-scripts.py save ("resave": true). Scripts that already credit the post are left out."""
    rows = query("""SELECT id, code, day, rank, slug, item_id, head, facts, sources, versions, chosen, title, description, takes,
                           points, pinned, origin FROM scripts
                    WHERE day = ? AND status = 'draft' AND (edited IS NULL OR edited = '')
                      AND COALESCE(channel, 'news') = 'news' AND COALESCE(kind, 'story') = 'story' ORDER BY rank""", [day])
    out, done, none = [], 0, 0
    for i in range(0, len(rows), 80):
        part = rows[i:i + 80]
        reacts = query("SELECT script_id, platform, author, handle, followers, text, url, likes, posted, info, on_screen_ok FROM reactions "
                       "WHERE script_id IN (%s)" % ",".join("?" * len(part)), [s["id"] for s in part])
        by = {}
        for r in reacts:
            try:
                r["info"] = json.loads(r.get("info") or "{}") or {}
            except ValueError:
                r["info"] = {}
            by.setdefault(r["script_id"], []).append(r)
        for s in part:
            rs = by.get(s["id"], [])
            shown = sorted([r for r in rs if r["platform"] == "x" and r["on_screen_ok"]],
                           key=lambda r: (not r["info"].get("maker"), r["info"].get("kind") != "review", -(r["likes"] or 0)))
            if not shown:
                none += 1
                continue
            best = shown[0]
            vs = json.loads(s["versions"] or "[]")
            said = " ".join(v.get("text", "") for v in vs)
            if re.search(r"\bon x\b", said, re.I) and (best["author"] and best["author"].lower() in said.lower()
                                                       or best["handle"] and best["handle"].lower() in said.lower()):
                done += 1
                continue
            others = sorted([r for r in rs if r["url"] != best["url"]],
                            key=lambda r: (not r["on_screen_ok"], r["info"].get("kind") not in ("review", "maker"), -(r["likes"] or 0)))[:3]
            pick = lambda r: {"platform": r["platform"], "author": r["author"], "handle": r["handle"], "followers": r["followers"],
                              "likes": r["likes"], "posted": r["posted"], "url": r["url"], "kind": r["info"].get("kind") or ("maker" if r["info"].get("maker") else ""),
                              "maker": bool(r["info"].get("maker")), "on_screen_ok": bool(r["on_screen_ok"]), "text": r["text"]}
            labels = [str(v.get("label") or chr(65 + k)) for k, v in enumerate(vs)]
            script = {"code": s["code"], "day": s["day"], "rank": s["rank"], "slug": s["slug"], "item": s["item_id"], "head": s["head"],
                      "facts": json.loads(s["facts"] or "[]"), "sources": json.loads(s["sources"] or "[]"), "versions": vs,
                      "chosen": labels[s["chosen"]] if isinstance(s["chosen"], int) and 0 <= s["chosen"] < len(labels) else labels[0],
                      "takes": json.loads(s["takes"] or "[]"), "points": json.loads(s["points"] or "[]"),
                      "title": s["title"] or "", "description": s["description"] or "", "pinned": s["pinned"] or "", "resave": True}
            out.append({"code": s["code"], "origin": s["origin"], "best": pick(best), "material": [pick(r) for r in others], "script": script})
    print("%s: %d scripts not worked on; %d with an on-screen X post to write in, %d already credit it, %d without one."
          % (day, len(rows), len(out), done, none), file=sys.stderr)
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--lines" in sys.argv:
        return lines(args[0] if args else query("SELECT MAX(day) AS d FROM scripts WHERE COALESCE(channel, 'news') = 'news'")[0]["d"])
    dry, again = "--dry" in sys.argv, "--again" in sys.argv
    limit = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--limit=")), MAX_STORIES)
    day = args[0] if args else (query("SELECT MAX(day) AS d FROM scripts WHERE COALESCE(channel, 'news') = 'news'")[0]["d"])
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    used = {}
    try:
        used = json.loads((query("SELECT value FROM settings WHERE key = 'x_reactions_spend'") or [{}])[0].get("value") or "{}")
    except ValueError:
        pass
    if used.get("month") != month:
        used = {"month": month, "posts": 0}
    apify = apify_spent()
    spent = max(used["posts"] * PER_POST, apify or 0)
    left = int((MONTH_CAP - spent) / PER_POST)
    rows = query("""SELECT s.id, s.item_id, s.slug, s.head, i.traction_info,
                           (SELECT COUNT(*) FROM reactions r WHERE r.script_id = s.id AND r.platform = 'x') AS nx
                    FROM scripts s LEFT JOIN items i ON i.id = s.item_id
                    WHERE s.day = ? AND s.status != 'struck' AND COALESCE(s.channel, 'news') = 'news' AND COALESCE(s.kind, 'story') = 'story'
                    ORDER BY s.rank""", [day])
    makers = maker_handles()
    todo, skipped = [], {}
    for s in rows:
        p, why = plan(s, makers)
        if not p:
            skipped[why] = skipped.get(why, 0) + 1
        elif s["nx"] and not again:
            skipped["already searched"] = skipped.get("already searched", 0) + 1
        else:
            todo.append((s, p))
    per = TOP_N + LATEST_N
    todo = todo[:min(limit, max(0, left // per))]
    print("day %s: %d scripts, %d to search (skipped: %s); this month %d posts by our tally ($%.2f), Apify says $%s, cap $%.0f" % (
        day, len(rows), len(todo), ", ".join("%d %s" % (n, w) for w, n in skipped.items()) or "none", used["posts"],
        used["posts"] * PER_POST, "%.2f" % apify if apify is not None else "?", MONTH_CAP))
    if not todo:
        return
    jobs = [(k, q, kind, n) for k, (s, p) in enumerate(todo) for q, kind, n in p["queries"]]
    with cf.ThreadPoolExecutor(3) as ex:
        found = list(ex.map(lambda j: search(j[1], j[2], j[3]), jobs))
    posts = {}
    for (k, q, kind, n), got_ in zip(jobs, found):
        if isinstance(got_, dict):
            print("  %s (%s): %s" % (todo[k][0]["head"][:60], kind, got_["error"]))
            continue
        posts.setdefault(k, {}).update({str(t.get("id")): t for t in got_})
    got = sum(len(v) for v in found if isinstance(v, list))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    kept = shown = 0
    stmts, empty = [], []
    for k, (s, p) in enumerate(todo):
        best = [j for j in (judge(t, p["app"], s["head"], p["small"], makers) for t in posts.get(k, {}).values()) if j]
        best.sort(key=lambda j: (not j[0]["maker"], not j[1], j[0]["kind"] != "review", -(j[0]["likes"] or 0)))
        if not best and not s["nx"]:
            empty.append((s, p))
        for r, ok in best[:KEEP]:
            kept += 1
            shown += ok
            if dry:
                print("  %s | @%s %s fol %s likes %s%s | %s" % (s["head"][:40], r["handle"], r["followers"], r["likes"], r["kind"],
                                                             " ON SCREEN OK" if ok else "", r["text"][:110].replace("\n", " ")))
                continue
            stmts.append(("INSERT OR IGNORE INTO reactions (script_id, item_id, platform, author, handle, followers, text, url, likes, posted, fetched, info, on_screen_ok) "
                          "VALUES (?, ?, 'x', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                          [s["id"], s["item_id"], r["author"], r["handle"], r["followers"], r["text"], r["url"], r["likes"], r["posted"], now,
                           json.dumps({"maker": r["maker"], "kind": r["kind"], "app": p["app"], "where": p["queries"][0][0]}), 1 if ok else 0]))
    # Fallback (30 Nov): a story where X kept nothing gets Bluesky posts and Hacker News comments, for the presenter only
    # (on_screen_ok 0: never on screen). Lines the Studio's own collector (src/reactions.js) already stored are skipped.
    fb = {"bluesky": 0, "hn": 0}
    if empty:
        have = {}
        for i in range(0, len(empty), 80):
            ids = [s["id"] for s, _ in empty[i:i + 80]]
            for r in query("SELECT script_id, url FROM reactions WHERE script_id IN (%s)" % ",".join("?" * len(ids)), ids):
                have.setdefault(r["script_id"], set()).add(r["url"])
        with cf.ThreadPoolExecutor(4) as ex:
            more = list(ex.map(lambda sp: [f(sp[1], head_word(sp[1], sp[0]["head"])) for f in (bluesky, hacker_news)], empty))
        for (s, p), res in zip(empty, more):
            for got_ in res:
                if isinstance(got_, dict):
                    print("  %s: %s" % (s["head"][:60], got_["error"]))
                    continue
                for r in got_:
                    if r["url"] in have.get(s["id"], set()):
                        continue
                    fb[r["platform"]] += 1
                    if dry:
                        print("  %s | %s %s | %s" % (s["head"][:40], r["platform"], r["handle"], r["text"][:110]))
                        continue
                    stmts.append(("INSERT OR IGNORE INTO reactions (script_id, item_id, platform, author, handle, followers, text, url, likes, posted, fetched, info, on_screen_ok) "
                                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)",
                                  [s["id"], s["item_id"], r["platform"], r["author"], r["handle"], r["followers"], r["text"], r["url"], r["likes"],
                                   r["posted"], now, json.dumps({"kind": r["kind"], "app": p["app"], "fallback": True, "where": r["where"]})]))
    for sql, params in stmts:
        query(sql, params)
    used["posts"] += got                 # also on --dry: the searches cost the same
    query("INSERT INTO settings (key, value) VALUES ('x_reactions_spend', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", [json.dumps(used)])
    print("X: %d posts read (~$%.2f), %d kept for %d stories, %d may go on screen; %d stories without X: %d Bluesky, %d Hacker News "
          "lines%s; month so far $%.2f by our tally" % (got, got * PER_POST, kept, len(todo), shown, len(empty), fb["bluesky"], fb["hn"],
                                                       " (dry: nothing written)" if dry else "", used["posts"] * PER_POST))


if __name__ == "__main__":
    main()
