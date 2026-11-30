# App news on useandlike.com: how a story is written and the daily run

Kevin, 1 Nov 2026: "basically no limit and also a lot of newcomer apps not only top apps everything thats worth
reporting". Every story is one file, `data/news/<slug>.json`; `node scripts/build-pages.js` turns the files into the
story pages (`/news/<slug>/`), the list (`/news/`), the feed (`/news/feed.xml`) and the front page.

## Who we write for

People who watch our How To Rocket and Guide Glimpse tutorials: everyday app users around the world, mostly on phones,
often because they're stuck or want to save money. Not developers, not investors. Plain words, short sentences.

## What becomes a story

Anything that changes how everyday people use an app or what they pay: new features people can use now, redesigns,
shutdowns, price and plan changes, outages, privacy and safety changes, scams going around, offers with clear terms.
New apps an everyday person could use now, also small and unknown ones, when it's clear what they do, what they cost
and where to get them. No daily limit. A mix, not only the big outlets: smaller sites and communities (Reddit) count
when the facts are clear.

**What comes first** (Kevin, 3 Nov 2026: "not only show more newcomer [apps] but also rising [stars] in the app stores,
phones and desk more variety not only the big [ones], these apps should only be shown if its a top story ... more unique
newcomer stories are better ... not so boring ... the top 10 new apps in each category, new functions, AI, etc any
trending tech topic"). Full stories, in this order:
1. New apps and apps climbing the charts, on phones and computers (iPhone, Android, Mac, Windows, web): the "Rising
   apps" candidates (below), Product Hunt, launches in the news.
2. New functions in apps people may not know yet, and new AI tools people can use now.
3. Tech topics people are searching for (Google Trends candidates, below).
4. **Big apps only as top stories**: WhatsApp, Instagram, Facebook, Messenger, TikTok, YouTube, X, Threads, Snapchat,
   Telegram, ChatGPT, Gemini, Copilot, Google's and Apple's own apps, iOS, Android, Windows, Samsung, Netflix, Spotify
   and Amazon get a full story only when most of their users will notice or need to act: a price or plan change, a
   shutdown, a redesign, a big feature out now for everyone, an outage, a safety or privacy problem, a new AI model for
   everyone. Their smaller news (a feature in testing, a small change, a test in one country) is a one-liner; the
   morning AI marks those `News: quick` (`"quick": true` in the candidate list).

**New apps climbing the charts** (candidates titled "Ellipsus: new app at #18 in Productivity, App Store top free
(US)"): apps out less than 60 days in the top 100 of an App Store category, the whole store or the Mac App Store. Write a
`New app` story when an everyday person could use it. The source is the app's App Store page (the candidate's link),
and the facts come from its listing only: what it does, the price and in-app purchases, who makes it, iPhone, iPad or
Mac. The chart place goes in with its day, because charts change every hour: "#18 in Productivity on the US App Store
on 3 November", never just "is #18". Check the maker first and skip copycats and apps we shouldn't send viewers to: cash
advance and loan apps, casino and sweepstakes apps, IPTV players, cleaner, booster or "VPN proxy" apps from unknown
makers, novel and drama apps from shell companies, vague or copied descriptions, adult content. If the App Store page
doesn't open, `https://itunes.apple.com/lookup?id=<the number after "id" in the link>` gives the same listing.

**New apps this week** (roundups; Kevin: "the top 10 new apps in each category"): on Mondays,
`python3 scripts/news-intake.py rising --days 7` lists the week's new chart apps by category (the morning AI's skips
left out; `on_site` = already has a story). For every category with at least 5 apps worth a story (same checks as
above), write one roundup: a full story with a `list` of 5-10 apps (see the fields), the apps in chart order, a
headline like "7 new productivity apps climbing the App Store this week" (the number is the list's length; no "best"
or "top"), slug `new-<category>-apps-<YYYY-MM-DD>` (`new-photo-and-video-apps-2026-11-09`; Mac: `new-mac-apps-...`),
tag `New app`, `apps` = the apps' names, `sources` = the category's App Store chart page first
(`https://apps.apple.com/us/iphone/charts/6007`, the number from the chart's address in the Studio; the whole store
`https://apps.apple.com/us/iphone/charts`, Mac `https://apps.apple.com/us/mac/charts`), then each app's page,
`thumb_words` like `7 NEW PRODUCTIVITY APPS`. Apps that already got a story this week can be in it too.

**Trending searches and videos** (Kevin, 4 Nov: "write about each uptrending topic an own article and make directly a
video to it"): Google Trends candidates (US, UK, Canada, Australia, India: the title is a search term, the snippet its
searches and a news headline about it) and YouTube's trending tech videos (US, UK, India: "Trending on YouTube (US,
tech) · <channel>") are hints. When there's app or tech news behind one, find that article (search the headline) and
write the story the same morning, among the first of the day: people search for it right now. Never name Google
Trends or a YouTube video as the source of a fact; the source is the outlet's article or the company's own page.

**Traction** (Kevin, 10 Nov 2026: "check what tech and app news get traction on youtube and google and go for these
aggressively ... figuring out methods how we can be even the first one of a story"): every candidate carries `traction`
(0-100, the Studio's hourly score of the attention it gets: other channels' videos about its app in the last 3 days and
their views an hour, how many outlets have it, Google Trends, how searched the app is on YouTube), `traction_why` (the
reasons in words), `hot` (60+) and `first` (3+ outlets have it and no news channel has a video on it yet). Inside the
order above:
- `hot`: write it first, as a full story with a script, high on the presenter's list (rank 1-5). A big app's news that
  is `hot` gets a full story too: that many people are watching it.
- `first`: also early on her list, the same morning; being the first video on a story is the chance to rank for it.
- Two similar candidates: the higher traction first. Under 15, not `first`, and the day already has 15+ full stories:
  a one-liner instead.
- The score and other channels' videos are never a source of a fact, and never named in a story.

**Competitor hits: what works for others, made better** (Kevin, 11 Nov 2026: "see what people that succeed in our
niche do and how do we do the same improved"): `python3 scripts/news-intake.py hits` lists the last 36 hours' videos of
the ~43 tech and app news channels the Studio watches (and YouTube's trending tech chart), with their views an hour and
`ratio` (3 = three times that channel's usual). A video at 2x or more is a topic people want right now. When there's app
or tech news behind it, write our story the same morning, better than theirs: find the article or the company's own page
(never the video as a source), say clearly what it means for the viewer and what to do, and give it a plain, honest
title. `idea`: `competitor`. Skip what isn't for our readers: gossip and scandals about people, politics, stock talk,
podcasts with opinions only, product reviews with no news in them.

**Explainers: AI and tech trends, 2-3 a day** (Kevin, 10 Nov: "longer other articles about ai too or all kinds of tech
trends"; 11 Nov: "no need for my go we should test a multitude all the time"): besides the news, write 2-3 longer
stories a day about a trend instead of one update: what AI agents can do for everyday people now, the foldable iPhone so
far, why apps are adding AI subscriptions, passkeys instead of passwords, eSIMs for travel, scams going around. Pick them
from what's hot (`hot` and `first` candidates, competitor hits, Google Trends, YouTube trending) and from what keeps
coming up in the week's stories, and vary them over the week (AI, phones, privacy and security, money apps, travel,
creator tools, games ...), so we learn which kinds get views.
- Facts only from the named sources (several: the companies' own pages first, then the outlets of the week's stories),
  each change with its date. No forecasts said as facts, no superlatives, neutral words, like every story.
- Fields: `tag` `Explainer`, `idea` `explainer`, `dek` = the answer in one sentence, `sections` = 3-6 parts of 1-3
  short paragraphs each (`[{"h": "What changed this month", "p": ["...", "..."]}]`, 400-900 words in all), then `means`
  and `todo` as usual. Its script gets the long version `L` (2-4 minutes) as `chosen`.
- Controversial topics are fine as long as they're within YouTube's rules. **Kevin checks first** a story that praises or
  sells something in an unusual way (reads like an ad, pushes people to buy one product, a "deal" that isn't a checked
  deal): write it to `data/news-held/<slug>.json` instead of `data/news/` (not built, not pushed as a story) and name it in
  the run's last line; it goes up when he says so.

**Topic tests** (Kevin, 11 Nov: "we should a b test further not only in thumbnail and title ideas but general topic
ideas"): every new story file gets `idea` (where the idea came from: `newcomer` = new and rising apps, `trend` = Google
Trends or YouTube trending, `competitor` = a competitor hit, `explainer`, `request` = written for "more stories", `news`
= any other candidate; `todo` gives a default per candidate, change it when you used the story for another reason) and
`traction` (the candidate's traction when you wrote it, as a number). `news-scripts.py save` copies both into the
Studio's scripts, so the weekly report can compare views by idea and by traction once about 350 news videos are up (a
week at 50 a day).

**Reddit doesn't open from the cloud** (403; the 2 Nov run skipped its Reddit candidates for that reason). For a Reddit
post about a new app, use the app's own page as the source instead: its App Store or Google Play listing, or its website
(what it does, price, platforms, who makes it). Skip it if that page doesn't open, the app isn't out yet, or it's a
browser extension or side project with no clear use for everyday people. A Reddit-only claim about something else (a
rumor, a bug report) needs an outlet that wrote about it.

**One-liners for the rest** (Kevin, 3 Nov 2026: "lets see how these short items will do", after asking for "all the
stories we filtered there on the day"): every candidate that is real news for our readers but doesn't get a full
story (smaller news, a minor update, a second-tier app, a story with only one or two facts) becomes a one-liner
(`"quick": true`: `head`, `dek` of one or two sentences, `apps`, `sources`), checked in its source like any story.
Only skip what isn't news for everyday app users, can't be confirmed, or is already covered. No limit: on 1-2 Nov the
morning AI marked 50-60 candidates a day as news, and the run wrote 15-16 full stories, so expect 20-40 one-liners a
day. One-liner pages are `noindex` and stay out of the sitemap (thin pages could hold back the full stories' Google
ranking); they show on /news/ under each block of stories and on the front page.

**Rumors, leaks and features in testing** are stories too (Kevin, 1 Nov: "I do also want speculative not approveable
stories we can frame them exactly like that ... more uniqueness is good"): an app's next feature spotted in a beta or its
code, a leaked plan or price, a report that a company is working on something. They get `"rumor": true` and are framed
as exactly that (see the rules). The morning AI marks them `News: rumor`.

Not a story: developer tools, business or enterprise software, crypto and trading, rumors nobody is named for (not even
an outlet or a leaker), rumors about a person's private life, health or crimes, lawsuits, company finance, sports,
celebrities, a tip or opinion piece with no news in it, anything older than about 3 days (unless a date in it is still
ahead, like a change that starts next week).

## The rules

- **Facts only from the sources.** Open every source you name and use only what it says. If a fact isn't in a source,
  leave it out (no menu paths, prices, countries or dates from memory). If the sources disagree, use the official one
  (the company's blog or support page) or leave the detail out. A Google News link often doesn't open: search for the
  headline and use the outlet's own page instead.
- **Our own words.** Never copy sentences from a source; short facts (names, numbers, dates) are fine.
- **Neutral.** No superlatives or hype ("best", "huge", "game-changer", "must-have", "#1" ...); check.js fails on
  the common ones. Say what happened, for whom, from when. "Free" only for what really costs nothing, with the terms.
- **Exact about who gets it:** country, platform (Android, iPhone, web, Mac, Windows), plan (free, Plus, Pro),
  date, "rolling out" vs "out now". Most stories are US-only or staged: say so.
- **Safety stories** say what to do in plain steps from the source; never link to the scam or the malware.
- **Rumors say they're rumors**, everywhere: the headline ("WhatsApp may let you ...", "Instagram is testing ...",
  "Leak: ..."), the dek names who says so ("according to a leak shared by ...", "spotted in the app's code by ...") and
  that the company hasn't confirmed it, and nothing is written as a fact that isn't one. Tag `Rumor`, `Leak` or
  `In testing`. If a later candidate confirms or denies an earlier rumor, update that story (text, `updated`, the new
  source) instead of writing a new one, and drop `rumor` once it's official.
- **Pictures:** none, unless it's one of our own (the newsletter cards in `img/nl/`). Never press photos, screenshots
  or logos from the sources. Without a picture the page shows the app's first letter.

## The fields

| Field | What goes in |
|---|---|
| `slug` | The page address: lowercase words with hyphens, the app plus what changed, at most about 6 words (`reddit-account-for-most-pages`). Never rename one once it's live. |
| `date` | When the news came out (the source's date), `YYYY-MM-DD`. |
| `added`, `checked` | Today: when we wrote it and checked the facts. |
| `topic` | One word: AI, Android, Apple, Google, Social, Messaging, Streaming, Music, Money, Shopping, Travel, Email, Security, Privacy, Cloud, Video, Business ... |
| `tag` | The small label: `New feature`, `New app`, `Update`, `Heads-up`, `Safety`, `Privacy`, `Price change`, `Shutdown`, `Offer`, `Big news`, `Explainer` (trend explainers); `Rumor`, `Leak`, `In testing` for rumors; `Quick` for one-liners. |
| `category` | Optional: one of the site's categories (e.g. `Cloud Storage`, `Travel`), when the story fits one and the topic doesn't say it already. It picks the how-to videos shown under the story. |
| `head` | The headline, at most about 70 characters, sentence case, says what changed (`Samsung News shuts down on 21 December`), in the words people search (below). No question headlines, no clickbait. |
| `dek` | One or two sentences: what happened, for whom, from when. Doesn't repeat the headline's words. |
| `details` | Optional, up to 4 short sentences: the rest of the facts (prices, limits, who announced it, what's still unknown). |
| `where` | Short: who gets it and when (`US, rolling out now in Samsung Wallet`). |
| `means` | "What it means for you": one or two sentences from the reader's side (`If you ...`). |
| `todo` | "What to do": concrete steps the source supports, or a safe general step ("update the app"); "Nothing to do yet" is fine. |
| `rank` | Order within its day (1, 2, 3 ...). Rank 1 only for the day's story that should lead the front page (the newest rank-1 story of the last 3 days leads); at most one rank 1 per day, none on a quiet day. |
| `quick` | `true` for a one-liner (only `head` and `dek`, plus `apps` and `sources`): small news that needs no page of its own. |
| `list` | Roundups only (New apps this week): 5-10 apps in chart order, each `{"name", "what", "price", "maker", "url"}`: the name as the App Store writes it (it also goes in `apps`, which gets its icon), one sentence on what it does from its listing, the price as the listing says it (`Free, in-app purchases`, `$2.99`), the maker, its App Store link. The page shows them as "The apps". |
| `sections` | Explainers only (11 Nov): the article's parts, `[{"h": "<short heading>", "p": ["<paragraph>", ...]}]`, 3-6 parts, 400-900 words in all, shown after the picture as headed paragraphs. |
| `idea`, `traction` | Every new story (11 Nov, "Topic tests" above): where the idea came from (`newcomer`, `trend`, `competitor`, `explainer`, `request`, `news`) and the candidate's traction when written. Not shown on the page. |
| `thumb_words` | Full stories (since 3 Nov): the news video's thumbnail headline, shown in capitals in our black headline box (Kevin, 3 Nov: "I like short titles but they should reflect the news"): 3-6 words, at most 40 characters, a real headline that names the app or company and says what happened (`CHATGPT ADDS PIN-LOCKED CHATS`, `TV BOX BOTNET TAKEN DOWN`, `T-MOBILE FIBER: 10-YEAR PRICE LOCK`, `GEMINI REPLACES GEMS WITH SKILLS`). Facts only, no clickbait; for a rumour or a feature in testing say so (`MAY`, a question mark: `HOMEVIEW AS SECURITY CAMERA?`). Without it the thumbnail shows the app and the tag; the uploader can still change the words on the script page. |
| `rumor` | `true` for a rumor, leak or feature in testing: the page shows its tag in amber and a "Not confirmed" note. |
| `apps` | The app names as people write them (`["WhatsApp"]`): they pick our how-to videos about the app. |
| `item` / `items` | The Studio story id it came from / other Studio ids of the same news (other outlets), so the daily run doesn't write it twice. |
| `sources` | `[{"name": "9to5Mac", "url": "https://..."}]`: every outlet you took a fact from, the official source first when there is one. The news video shows each one as a clipping with the sentence the presenter quotes marked (since 12 Nov; Kevin: "transitions between her and some articles or between articles"), so name the first-hand page you read (the company's post, the changelog, the App Store listing) and any second outlet you used: a story with two or three sources gets more to show. For a story about one app, also name its store listing (App Store or Google Play) when a fact of the story stands there (what the app does, its "What's New" notes, its price): the video shows the store page with the maker's sentence marked and the app's own pictures (Kevin, 13 Nov: "also good idea mb even other stores too"). Reddit, X and YouTube pages are never shown. |
| `image`, `thumb`, `video`, `howtos`, `updated` | Optional: our own 2:1 picture and its small version; our news video's YouTube id; video ids for the how-to row; the date of a later correction. |

## Headlines in the words people search (Kevin, 5 Nov 2026: "go")

Google matches a search to the words in a page's title (our `head`) and first lines. So a full story's `head` starts
with what people type: the app, device or update name, then the words they use for the problem or the change
("not working", "battery drain", "new feature", "price", "shutting down", "how to ..."). Same facts, neutral words,
"some owners report" and "may" stay where they belong. Example (5 Nov, the Samsung story already showed on Google's
page 1): "Some Galaxy phones report Android Auto and battery trouble on One UI 9" became "Android Auto not working
after One UI 9 update on some Galaxy phones" ("android auto not working after update" and "... samsung" are what
people type).

- For every full story: `python3 ../useandlike-ops/analysis/search-words.py "<app> <topic>"` (free: Google's and
  YouTube's suggestions, a second or two) and use the matching words.
- For the day's top 3 (rank 1-3): add `--volume` once for all of them together (monthly US searches through
  DataForSEO, about $0.09; the $1-a-day cap in analysis/dataforseo.py counts it) and pick the wording people search most.
- `thumb_words` stays a short headline for the eye; the `dek`'s first sentence may repeat one search phrase naturally.
- Measured in Search Console (`python3 ../useandlike-ops/analysis/search-console.py report 28`): pages from 6 Nov on
  against the pages of 1-5 Nov, after 2-4 weeks (shown, clicks, position).

## The daily run (routine "Use & Like daily news pages")

1. `git pull origin main`. (2 Nov: after a rebuild the cloud machine's `python3` was Python 3.11, which can't load
   Pillow: "cannot import name '_imaging'". Then run every `python3` step below with `/usr/bin/python3`.)
2. `python3 scripts/news-intake.py todo > /tmp/todo.json`: the Studio's candidates from the last 3 days that aren't
   on the site, those the morning AI marked `News: story` first, each with other outlets in `also`.
   Then `python3 scripts/news-intake.py more`: when it says `"waiting": true`, someone asked for more stories on
   the script page; do "More stories on request" (below) in this run too. Then `python3 scripts/news-intake.py hits`
   (competitor hits) and pick the day's 2-3 explainers (both above).
3. Read `/tmp/todo.json` and the stories already in `data/news/` from the last days. For each candidate decide:
   - **write it** (rules above; open its link and the `also` links you need),
   - **already covered**: the same news is in a story (same app, same change): add the candidate's id to that
     story's `items` (and a source if it adds a fact), or
   - **one-liner** (`"quick": true`) when it's news for our readers but not worth a full story (see "One-liners for
     the rest" above; since 3 Nov this replaces skipping smaller news; candidates with `"quick": true` are the smaller
     news of big apps, see "What comes first"), or
   - **skip** it (not news for everyday app users, can't confirm the facts, or the link doesn't open and no other
     source has it).
   Merge several candidates about the same news into one story. Give the day's most important story rank 1 when it
   deserves to lead the front page.
   **How many full stories** (Kevin, 3 Nov 2026: "we try to hit the upload cap daily so we push it"): every full story
   becomes a news video, so write a full story for every candidate with enough confirmed facts for a 20-40 second
   script; aim for 40-60 a day when the candidates are there (Kevin, 4 Nov: "we cap out youtube upload limit and part
   time employees"; the morning AI marks about 60 a day as news, plus new chart apps and trends). Only the thin
   ones (a single fact, a minor update) become one-liners. Fill the day in the order of "What comes first": new apps
   and apps climbing the charts first, big apps only with top stories. On Mondays also write the week's roundups
   ("New apps this week" above).
4. `python3 scripts/app-icons.py`, on every run, also when no story went up (the picture of every app named in "apps",
   shown as the story's picture when it has none of its own: Kevin's pick from the Studio's Icons tab first, then the
   thumbnail tool's saved logo, then the App Store; it also takes an app's new logo when the app changed it). Since 2 Nov an
   App Store app is only used when its name or maker fits (`trusted()`); a doubtful one leaves the letter, and earlier
   automatic picks that fail the check are taken back by themselves. Read what it picked; a wrong app ("picked
   automatically: check it") is Kevin's to change in the Studio's Icons tab, so mention it in the last line instead of
   editing data/app-icons.json by hand. Short names the App Store lists under a full name ("Copilot" -> "Microsoft
   Copilot") go in `STORE_TERMS` in the script. Then `python3 scripts/partner-offers.py` (every run: the
   offers our partner brands list, from the Studio's deal tracker, for the "More offers from our partners" part of
   /deals/; it leaves out old, seasonal and non-offers by itself). Then the checked deals at the top of /deals/ (Kevin,
   6 Nov: "do we not check all our affiliates daily 24/7 so we catch all deals so we can update them"):
   `python3 scripts/news-intake.py deals` lists them under "checked" with their age and what the Studio's tracker read
   on the brand's page in the last 2 days. Every morning confirm each one marked "due" (all not checked today) on the
   brand's own page (WebFetch; for a site that refuses, such as nordvpn.com/pricing, a real browser: Playwright's
   chromium is installed), then in data/deals.json update `offer`, `big`, `detail` to what the page says and set
   `checked` to today, or take the deal out when it ended. Under "new" it lists sales the tracker saw on a partner
   brand's own page that the deals page doesn't have yet: open that page and add the real ones (a sale or a clear
   discount with a price you can state, in the same shape: `slug` = our short link, `brand`, `big`, `offer`, `detail`,
   `checked` = today, `ends` when the page says), each with its icon `img/deals/<slug>.webp` (96x96, the brand's own app
   icon: resize `img/apps/<slug>.webp` if there is one, else the brand's App Store or site icon); skip anything unclear.
   Never take a number from a Yazing listing or a news site for these. Then `node scripts/story-pictures.js` (every run:
   draws the pictures of new or changed stories in a few seconds into img/stories/: the share picture people see when
   a story is shared, the picture on the story page and the front page, the small one in lists; Kevin, 2 Nov: "that's
   how it should also look on the website"). Then `python3 scripts/news-scripts.py videos` (every run: each news video
   the uploader marked uploaded on the upload sheet goes into its story as `video`, so the story page shows "Watch our
   video about this"; Kevin, 8 Nov). Then `python3 scripts/x-posts-export.py` (the X posts for the story pages' "What
   people say" box, test sp1; posts found by this run's x-reactions.py show from the next run). Then
   `node scripts/build-pages.js`, then `node scripts/check.js` and fix every FAIL (a word on the banned list: reword).
   Write each app in "apps" the way people know it ("WhatsApp", "Google Maps"), one app per entry.
5. Commit only `data/news/`, new app icons (`img/apps/`, `data/app-icons.json`), `data/partner-offers.json`, `data/deals.json` (rechecked deals), the story pictures (`img/stories/`, `data/story-pictures.json`) and what the build changed (`news/`, `deals/`,
   `index.html`, `how-tos/`, `sitemap.xml`, the category and tool pages): `git commit -m "News: <n> stories (<date>)"`, then `git push origin main` (main only:
   Cloudflare deploys it in about a minute). Never change `_redirects`, the tools or anything else in this run.
6. Check one new page on useandlike.com after a minute or two (curl it for its headline).
7. Scripts: write one for every new full story of today (see "Scripts for the presenter" below) into
   `/tmp/scripts.json`, then `python3 scripts/news-scripts.py save /tmp/scripts.json` (fix what it reports).
   Then `python3 scripts/x-reactions.py` (X posts about today's stories for the presenter's "What people say" box, the
   scripts' X sentence and the video's "ON X" card; Bluesky and Hacker News when X has nothing; about 2-10 cents a run,
   it stops by itself at $5 a month; see "What people say" below). If it reports an Apify error, say so in the last line
   and go on. Then the X lines (30 Nov 2026, Kevin: "X lines in scripts, review posts with the reporter's take"):
   `python3 scripts/x-reactions.py --lines <today> > /tmp/xlines.json` lists every script of the day she hasn't worked on
   yet that has an on-screen X post (`best`), with up to 3 other posts as `material` and the script itself (`script`,
   ready to save). Leave a script out when `best` is about something else (another topic of the same app, a status bot),
   jokes about or claims things about a named person, or only adds numbers nobody checked; the card then stays the
   director's choice. For each other one, write into **every version** of `script` ONE credited, neutral sentence about `best` ("On X,
   Ray Wong wrote that Apple fixes the screens because it's cheaper and parts are short.": the author's name as on X, our
   own words, the same meaning, no slurs or swearing, an opinion stays an opinion and a claim stays a claim: "wrote that",
   "says", never as a fact we checked), where it fits the story (after the fact it reacts to, never the last sentence),
   and add ONE `takes` line that reacts to it (her opinion, bold is fine, no names, never a twisted fact; for a `review`
   post, her take on the reviewer's point). Keep the versions inside their word counts (shorten another sentence if
   needed). Put the changed scripts (only the `script` objects) in `/tmp/xscripts.json` and run
   `python3 scripts/news-scripts.py save /tmp/xscripts.json`: it updates only scripts that are still untouched drafts
   (`"resave": true` lets it update an instant script too); one she opened in the meantime stays as it is. The editor's
   cut-in tool puts the ON X card of exactly that post where she says the sentence.
8. End with one line: how many full stories and one-liners went up (headlines of the top 3), how many scripts, how many candidates were
   already covered or skipped. A day without new stories is fine: say so and push nothing.

## What people say (reactions to each story, 15 Nov 2026)

Kevin, 13-14 Nov: "track those also in some way for each article to might find interesting reviews, opinions or
comments"; "if something goes viral and we credited (or showed the X user name) we might get exposure ... as long as its
100% safe for youtube". The Studio's table `reactions` collects, per script of the last 2 days: top YouTube comments under
other channels' videos about the app and Hacker News comments (the Studio's cron, src/reactions.js, every 30 minutes),
Bluesky once Kevin adds its account, and X (the daily run, `scripts/x-reactions.py`). Filters: English, 40-400 letters,
no links, no spam, a few likes on YouTube. Rows are deleted after 30 days.
- **The X search** (wider since 30 Nov 2026, Kevin: "wider search, fallback sources, X lines in scripts, review posts
  with the reporter's take"): per full story two searches, "Top" and "Latest", merged, without replies. It searches the
  app's short name in quotes ("Hex: voice dictation keyboard" -> "Hex"): a known app or company with a word of the
  headline over 3 days; a small new app by its name over 14 days, or posts of its own account (a handle seen before as
  its maker, or its name as a handle). Roundups are skipped, explainers unless the headline is about the app.
  Searching the App Store link found nothing, so it isn't used. Cost: about 15 cents per 1,000 posts, roughly 10-12
  posts a story (30 Nov: 173 posts for 14 stories, under 3 cents); it stops at $5 a month (our tally or Apify's own
  number, whichever is higher).
- **What's kept**: the app named in the post (a small app also needs an app word close by, so a coach's #TOVO doesn't
  count; the maker's own posts may leave the name out), no spam, no stock tickers, no rude names; small accounts too, as
  material for her. Each post gets a kind: `maker` (the app's or company's own account), `review` (first-hand: tried it,
  been using it, switched to it, worth it, love or hate it ...), `opinion` or `mention`.
- **When X keeps nothing** for a story: Bluesky posts (the public search, api.bsky.app) and Hacker News comments (Algolia)
  about the app, with the same filters, stored like the X rows (platform `bluesky` / `hn`), never on screen. A Bluesky
  author who asked not to be shown to logged-out people is skipped; lines the Studio's own cron already stored are
  skipped.
- The presenter sees 3-5 of them under each story ("What people say"). **Her take can answer a real reaction**
  ("Some people say it's just a cash grab. I think …"): their words are opinions, never facts for the script, and a
  `takes` line may pick up a reaction's point but never quotes a person by name.
- **X lines in the scripts** (daily run step 7): a script with an on-screen X post gets one credited, neutral sentence
  about it in every version ("On X, <name> wrote that ...", our words, the same meaning, opinions and claims stay
  "wrote that", never our fact; the maker's own post first, then a review, then the most liked) and one take that
  reacts to it. When she says that sentence, the video shows the ON X card of exactly that post there.
- **On the website** (story-page test sp1, since 30 Nov): story pages may show on-screen X posts (`on_screen_ok`) as text
  in a "What people say" box (`scripts/x-posts-export.py` -> `data/x-posts.json`, with a link to the post). YouTube,
  Hacker News and Bluesky comments stay off the website and off screen.
- In a video only as the "ON X" card (below), never a YouTube, Hacker News or Bluesky comment.
- **ON X card** (useandlike-ops/studio/tools/autoedit/cutins.py; Kevin, 15 Nov: "safe methods only: if the post has slurs or
  very harsh opinions or something outlandish we can censor it and make a joke over it"): a clean re-drawn card of a text
  post (name, @handle as credit, date, likes, the post's own words; shortened with "…", never a changed meaning; never
  its photos or videos), at most 1 (2 from 55 s) per video, only where it fits what she says. Strong, harsh or outlandish
  opinions are welcome (with her take or joke next to it); swear words are starred on the card (f***, s***). Never on
  screen, even starred: slurs or attacks on people for who they are (race, religion, gender, sexuality, disability ...),
  threats, harassment of a private person, adult content, personal data, children, politics, medical or money claims,
  rumours about a named person (YouTube's hate and harassment rules apply to the whole video; starring doesn't fix
  those, and ads would be limited). The maker's or a company's own posts are always fine. `x-reactions.py` marks
  `on_screen_ok` by these rules (text only, not a reply, a filter for the never-list, @mentions only of the story's
  companies) for a big voice (the maker, 10k+ followers, 500+ likes; a small app's post with 50+ likes) or, since 30 Nov,
  a review or opinion from an account with 1k+ followers or 20+ likes. When the script credits a post ("On X, <name>
  wrote that ..."), cutins.py puts that post's card where she says it (matched by the name or @handle); otherwise the
  director picks one where it fits. A video with a card gets
  `info.x_card` = the post's address (video_edits), and Kevin gets the day's list at 19:17 Bangkok (until 22 Nov).

## Instant scripts (the Studio writes them when her list runs low)

Kevin, 6 Nov 2026: "she always gets at least one new story when she is recording the last one or the second last one".
When 2 or fewer stories are left on her page, the Studio writes the next 3 itself in about 20 seconds (from the best
candidates without a script, the article's own text only; Claude Opus 5.5 or Gemini, the `writer` column says which),
marked `origin = 'instant'`, with no website story yet. They stay in `todo` like any candidate: write their full story
as usual; `news-scripts.py save` sees the instant script of the same item and gives it the story's page instead of
adding a second script. One written before this run (on an older day's list) moves to this day's list at the story's
place unless she already recorded it. The instant writer numbers after the day's last script too, so a code may be taken
by the time you save: `save` never overwrites another story's script, it gives yours the day's next free number.

## More stories on request ("➕ 20 more stories" on the script page)

Kevin, 3 Nov 2026: "just have a button in the prompter that can always add more stories from our resources to load up the
next 10 best". The Studio keeps the request (settings `news_more`) and starts this routine through its API trigger (once
the Worker secret NEWS_ROUTINE_TOKEN is set; without it the next morning run finds the request). When
`news-intake.py more` says `"waiting": true` (its `n` is how many, usually 20). Since 6 Nov the presenter's page asks by
itself when she has a round (20) or less left, with no daily cap (Kevin: "no cap on stories if she is good in speed why
not more? we cant really run out ... we later see if the mid strength stories still get traction"), so keep going
down the list: mid-strength stories are fine, the weekly report checks whether they get views:
1. Take the next `n` best stories that have no full story yet: new candidates from `todo` first (best first), then the
   strongest one-liners of today and yesterday (turn a one-liner into a full story by removing `"quick"` and adding the
   full story's fields; keep its slug).
2. Write them by the same rules (facts from the sources, neutral words), build, check, push as in steps 4-6, and save a
   script for each (step 7) under today's date, so they show up in the presenter's list. Then step 7's X part for them
   too: `python3 scripts/x-reactions.py` (it searches only stories it hasn't searched yet) and the X lines
   (`--lines <today>`, one credited sentence and one take per script with an on-screen post, save again).
3. `python3 scripts/news-intake.py more --done <how many went up>`, and say it in the last line.
If fewer than `n` are worth a video, write the ones that are and mark the request done with that number.

## Scripts for the presenter

Kevin, 1 Nov 2026: a presenter reads short news videos from a teleprompter, one video per story ("even when its only
30 seconds"), and proofreads each script first with an "alternative script on click". Every full story of the day (not
the one-liners) gets a script; she reads them on scripts.useandlike.com (Studio page,
`useandlike-ops/studio/public/scripts/`): picks a version, may edit it, adds her own take, approves, records (one at a
time or all in one session). Kevin strikes the ones he doesn't want. A script she already worked on is never overwritten.

- **Three versions**, all from the story's checked facts only (nothing that isn't in the story file):
  - `A`, the news straight: 90-160 words (about 40-65 seconds).
  - `B`, the explainer: what happened, why it matters, what to do: 140-230 words (about 60-95 seconds). For a big
    story (the day's lead, a change many people will notice, a story with steps to follow) B may run up to about 400
    words (2.5-3 minutes) when the checked facts carry it: more of the how and the what-to-do, never padding.
  - `C`, short: 45-90 words (20-40 seconds; also fits a Short).
- **`chosen`: the version her teleprompter reads by default, so the day has a real mix of lengths** (Kevin, 6 Nov: "mix
  the stories up more in length all under 1 minute are you sure no top story worthy of more?", then "her stories are
  exclusively around 40s I said more variety 30s 1m 1.5m etc mix it up"). Across the day aim for about a quarter `C`
  (around 30 seconds: small updates), a third `A` (about 45-60 seconds: write A toward 120-160 words), a third `B`
  (about 1-1.5 minutes: explainers, write B toward 180-230 words), and the lead plus one or two big stories as a long `B`
  (2-3 minutes, up to about 400 words, only when the facts carry it). Spread them through the list, not by rank
  alone, so two short ones rarely come in a row. She can still switch versions on the story's page.
- **Now and then a long one** (Kevin, 6 Nov: "some rare very long ones like 2-8 minutes ... just to see how they go"): about
  one or two a day, not every day, when a story truly carries it (the week's new apps one by one, every new feature of a
  big update, a change with several steps to follow): add a 4th version `L`, 250-1,300 words (2-8 minutes), built only
  from checked facts (read more of the sources for more facts, never padding), and set `chosen` to `L`.
- **Spoken English:** short sentences (most under 15 words), contractions (it's, you'll), no brackets, no
  abbreviations ("for example", not "e.g."), numbers the way people say them ("13 dollars a month", "two terabytes",
  "November 13th"), no web addresses.
- **Start with the news itself** in one plain sentence. No "Hey guys", no "In today's video", no hype, no question
  you don't answer.
- **No spoken call to action** (Kevin, 1 Nov: "a spoken reminder for subscribe and newsletter would be maybe too much
  ... only something visible maybe in the outro"): no "subscribe", no newsletter, no website in the text; the video's
  short end card shows them. End on the last useful sentence (what to do, what's still open), never the same closing
  sentence twice in a day, so the videos don't sound like a template (YouTube doesn't pay for "generic, repetitive or
  template-based" videos). Her own take, read after the text, is the most personal part of each video.
- **Every sentence is this story's own** (13 Nov 2026: "It does one job, and the listing shows exactly what it covers."
  closed 18 scripts of one day, 14 of them news stories with no listing at all, and "Here is what happened, and what it
  means for you." opened 24; 10 were recorded before anyone saw it). No stock opener, no stock closer, no filler to reach
  a length: a story with few facts gets a short script (make `C` the chosen one). Write each version from the story
  file; never build scripts from a template or a helper that adds fixed sentences. `news-scripts.py save` refuses a
  sentence of 6 or more words (without a number) that 3 scripts of the day share, and a closing sentence that another
  story of the day ends with: rewrite those in the story's own words or leave them out, then save again.
- **`takes`**: 2-3 one-line reactions she can pick from or replace with her own (Kevin: "inserts her newly learned
  opinions or comments on each topic"): clearly opinion, in first person, at most about 15 words, no new facts, nothing
  about a person ("I'd switch this off today.", "Honestly, this is the update I wanted.", "Pins that never expire? Finally.").
  Bold, funny or a bit wild is welcome (Kevin, 1 Nov: "she can give her fancy opinion ... or crazy take fine too but we
  dont twist the facts"): the take is her opinion about the facts, never a different version of them. It never
  claims something the story doesn't say, never makes a rumor sound confirmed, and never mocks people.
- **`points`**: 3-6 key points in speaking order, a few words each (at most 70 characters, not full sentences), for the
  teleprompter's "Key points" mode, where she says the story in her own words instead of reading it (Kevin, 1 Nov: it
  "need[s] to be natural"). The first point is the news, then what changes, who gets it and when, what to do. Example:
  "WhatsApp: catch-up button in groups" / "Shows what you missed since you last looked" / "Android and iPhone, this week" /
  "Find it at the top of a busy group". Rumors: the first point says "Spotted in testing" or "Reportedly".
- **Rumors** stay rumors when spoken: "reportedly", "according to a leak", "spotted in testing", and say once that it
  isn't confirmed.
- **Roundups** (a story with a `list`): one or two sentences per app in the list's order (its name, what it does, the
  price), the chart and the week in the first sentence; `A` and `B` cover every app (B adds who makes it and one more
  fact from the listing), `C` the first three; `points` = one per app (`Ellipsus: writing with others, free`), up to 10.
- **`facts`**: 3-6 short lines she can check against the script: the numbers, dates, places and plans it says.
- **Each script stands alone**: the editor also joins the day's recorded stories into the next day's "If you missed it"
  compilation, so no "as I said", "in my last video" or "next up".
- **For the uploader:** `title` (about 60 characters at most, plain words, no clickbait or capitals): a news headline
  of its own every time (Kevin, 8 Nov 2026: "it should look a fresh news title all the time"; 54 of 81 titles had read
  "<app>: new app climbing the App Store"). It says what the app does or what changed, with the app's name in it:
  known apps first ("ChatGPT can now make animated GIFs"); a new app may lead with the hook ("Will the mountain be out?
  Mountain Visibility Forecast says", "Scratchpost is cat TV your cat can't swipe away"). Write it from the story's
  head and thumbnail words, never from the candidate's title; no chart place unless the move is the news; no two
  titles of a day in the same shape or with the same ending (news-scripts.py refuses "climbing the App Store" labels
  and two titles that end in the same 4 words).
  `pinned` (since 3 Nov: one short question to the viewers about the story for the pinned comment, at most about 70
  characters, e.g. `Would you lock your private chats with a PIN?`; the script page adds 👇 and the newsletter line)
  and `description`:

  ```
  <one sentence: what happened>
  Full story: https://useandlike.com/news/<slug>/

  📩 More app news like this, free by email: https://useandlike.com/email

  Source: <the outlets>
  ```

  The sentence first (YouTube and Google read the first ~150 characters for search), the story link right under it
  (so it shows before "...more"), then empty lines (Kevin, 9 Nov, on the first uploads: the descriptions "look a bit
  stuffed"; "shouldn't a link be in the first line?").

  The newsletter line for news viewers (Kevin, 8 Nov: no tracker and no "30-second" for news, "something like" daily
  app news): what they get, no promise we don't keep. "Daily" only once an issue really goes out every day (the script
  page's pinned comment uses the same line). The news channel's own link is `useandlike.com/email` (the tutorial channels
  keep /join), so its sign-ups count on their own (Beehiiv UTM medium "news").
- Examples: the six scripts of 1 Nov 2026 (`python3 scripts/news-scripts.py list --day 2026-11-01`).
- **`code`** = "N" + month and day of today + "-" + `rank` in two digits (`N1102-01`); `day` = today; `rank` = the
  order she should record them in (the lead story first). Also `slug`, `item`, `head` and `sources` from the story.
  After the lead, put the stories most viewers care about first; between two similar ones, the money topic goes first
  (payments and banking, subscriptions and prices, AI subscriptions, security and VPNs, shopping, travel): those videos
  earn more per view than games or chat apps (Kevin, 1 Nov: "short videos can still have good rev especially if its high
  rpm topics/apps"). If she can't record them all, the top of the list is what gets made.
