// Checks the site after edits. Run: node scripts/check.js [--online]
//   --online  also visits every affiliate link to confirm it responds.
// Checks index.html and the pages made by scripts/build-pages.js (category and tool pages, about pages, sitemap),
// served from this folder by a small local server. Needs Playwright (preinstalled in Claude Code cloud sessions).
const path = require("path");
const fs = require("fs");
const http = require("http");
const { execSync, spawnSync } = require("child_process");

function loadPlaywright() {
  try { return require("playwright"); } catch (_) {}
  const root = execSync("npm root -g").toString().trim();
  return require(path.join(root, "playwright"));
}

const ONLINE = process.argv.includes("--online");
const ROOT = path.resolve(__dirname, "..");
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".jpg": "image/jpeg",
  ".png": "image/png", ".webp": "image/webp", ".xml": "application/xml", ".txt": "text/plain" };
// Serves this folder like Cloudflare does: /category/email/ -> category/email/index.html (short links are not served).
function serve() {
  return new Promise(resolve => {
    const server = http.createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
      // The visit counting's addresses (/e/..., index.html "visit-count"): on Cloudflare they answer "not found" and are
      // only counted; here they answer "no content", so the browser check doesn't report them as errors.
      if (p.startsWith("/e/")) { res.writeHead(204); return res.end(); }
      if (p.endsWith("/")) p += "index.html";
      const file = path.join(ROOT, p);
      if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end("Not found"); }
      res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" });
      fs.createReadStream(file).pipe(res);
    }).listen(0, "127.0.0.1", () => resolve(server));
  });
}
const BANNED = /\b(best|cheapest|fastest|#1|number one|top-rated|unbeatable|perfect)\b/i;

// Read _redirects: "/slug  https://target  302" per line.
function readRedirects(errors, warnings) {
  const map = new Map();
  const file = path.resolve(__dirname, "..", "_redirects");
  if (!fs.existsSync(file)) { errors.push("_redirects file is missing"); return map; }
  fs.readFileSync(file, "utf8").split("\n").forEach((raw, i) => {
    const line = raw.trim();
    if (!line || line.startsWith("#")) return;
    const where = `_redirects line ${i + 1}`;
    const [from, to, code, extra] = line.split(/\s+/);
    if (extra || !to) return errors.push(`${where}: expected "/short-name  https://link  302"`);
    if (!/^\/[a-z0-9-]+$/.test(from)) return errors.push(`${where}: short name "${from}" should be lowercase letters, numbers, dashes`);
    if (code !== "302") errors.push(`${where}: use 302 so updated links aren't cached by browsers`);
    try { if (new URL(to).protocol !== "https:") warnings.push(`${where}: link is not https`); }
    catch (_) { errors.push(`${where}: not a valid link: ${to}`); }
    // Cloudflare turns "https://site.com?ref=1" into "https://site.com/?ref=1/" (a slash at the end of the code, 14 Oct).
    if (/^https?:\/\/[^\/?#]+\?/.test(to))
      errors.push(`${where}: put a "/" before the "?" (${to.replace(/\?/, "/?")}): Cloudflare otherwise adds a "/" to the end of the code`);
    const slug = from.slice(1);
    if (map.has(slug)) errors.push(`${where}: /${slug} is listed twice`);
    if (/^(index|scripts|readme|claude|category|tool|about|how-we-|work-with-us|team-links|sitemap|robots|thumbs|img|bh|videos)/i.test(slug))
      errors.push(`${where}: /${slug} clashes with a site file or page`);
    map.set(slug, to);
  });
  return map;
}

(async () => {
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch();
  const errors = [], warnings = [];
  const redirects = readRedirects(errors, warnings);
  const server = await serve();
  const BASE = `http://127.0.0.1:${server.address().port}`;
  const FILE = BASE + "/";

  // The category and tool pages are made from index.html: they must match it.
  const built = spawnSync(process.execPath, [path.join(__dirname, "build-pages.js"), "--check"], { encoding: "utf8" });
  if (built.status !== 0) errors.push((built.stdout || built.stderr || "build-pages.js failed").trim());

  for (const scheme of ["light", "dark"]) {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, colorScheme: scheme });
    page.on("pageerror", e => errors.push(`[${scheme}] page error: ${e.message}`));
    page.on("console", m => m.type() === "error" && errors.push(`[${scheme}] console: ${m.text()}`));
    // Beehiiv's signup form is an outside service: not loaded here, so the check works offline too.
    await page.route("https://subscribe-forms.beehiiv.com/**", r => r.fulfill({ contentType: "text/javascript", body: "" }));
    await page.goto(FILE);

    if (scheme === "light") {
      const data = await page.evaluate(() => ({ TOOLS, CATEGORIES, CHANNELS, VISIBLE_COUNT, VIDEOS, NEWSLETTER }));
      const names = new Set();
      for (const t of data.TOOLS) {
        const who = `"${t.name || "?"}"`;
        for (const k of ["name", "category", "description", "slug"])
          if (!t[k] || typeof t[k] !== "string") errors.push(`${who}: missing "${k}"`);
        if (names.has(t.name)) errors.push(`${who}: listed twice`);
        names.add(t.name);
        if (!data.CATEGORIES.includes(t.category)) errors.push(`${who}: category "${t.category}" is not in CATEGORIES`);
        if (!redirects.has(t.slug)) errors.push(`${who}: no line for /${t.slug} in _redirects`);
        else if (/example\.com/.test(redirects.get(t.slug))) warnings.push(`${who}: /${t.slug} is still a placeholder link`);
        for (const k of ["description", "why", "details"])
          if (BANNED.test(t[k] || "")) errors.push(`${who}: superlative in ${k}: "${t[k]}"`);
      }
      for (const c of data.CATEGORIES) {
        const tools = data.TOOLS.filter(t => t.category === c);
        const picks = tools.filter(t => t.isPick).length;
        if (!tools.length) warnings.push(`category "${c}" has no tools (shows "Coming soon")`);
        else if (picks > 1) errors.push(`category "${c}" has ${picks} "Our pick" tools, expected at most 1`);
        else if (!picks) console.log(`info category "${c}" has no "Our pick" yet`);
      }
      for (const v of data.VIDEOS) {
        const who = `video "${v.title || "?"}"`;
        for (const k of ["title", "url", "category"])
          if (!v[k] || typeof v[k] !== "string") errors.push(`${who}: missing "${k}"`);
        if (!data.CATEGORIES.includes(v.category)) errors.push(`${who}: category "${v.category}" is not in CATEGORIES`);
        if (v.tool && !names.has(v.tool)) errors.push(`${who}: tool "${v.tool}" is not in TOOLS (names must match exactly)`);
        if (v.tool && data.TOOLS.find(t => t.name === v.tool && t.category !== v.category))
          errors.push(`${who}: tool "${v.tool}" is in a different category`);
        try { if (!/(^|\.)(youtube\.com|youtu\.be)$/.test(new URL(v.url).hostname)) warnings.push(`${who}: link is not a YouTube link`); }
        catch (_) { errors.push(`${who}: not a valid link: ${v.url}`); }
      }
      const used = new Set(data.TOOLS.map(t => t.slug));
      for (const slug of redirects.keys())
        if (!used.has(slug)) console.log(`info /${slug} is a short link only (not listed on the page)`);
      // FlexOffers approved only How To Rocket (15 Oct; useandlike.com and Guide Glimpse were turned down): its links
      // can't be a tool's Visit link here, and data/short-links.json marks them "only": "htr" (team page, new-video box).
      const FLEX = /(^|\.)(flexlinkspro\.com|flexlinks\.com|flexoffers\.com|fxo\.co)$/i;
      // A FlexOffers link starts its foid with the traffic source it was made for (foid=<source>.A<advertiser>). Kevin's
      // traffic sources (16 Oct): How To Rocket approved; useandlike.com and Guide Glimpse not.
      const FLEX_OK = "1579752", FLEX_NOT = { "1579751": "useandlike.com", "1579753": "Guide Glimpse" };
      let shortLinks = {};
      try { shortLinks = JSON.parse(fs.readFileSync(path.resolve(__dirname, "..", "data", "short-links.json"), "utf8")); }
      catch (_) { warnings.push("data/short-links.json could not be read"); }
      for (const [slug, url] of redirects) {
        let u = null;
        try { u = new URL(url); } catch (_) {}
        if (!u || !FLEX.test(u.hostname)) continue;
        if (used.has(slug)) errors.push(`/${slug} is a FlexOffers link: it can't be a tool on the site (FlexOffers approved only How To Rocket)`);
        if ((shortLinks[slug] || {}).only !== "htr")
          errors.push(`/${slug} is a FlexOffers link: give it "only": "htr" in data/short-links.json (How To Rocket videos only)`);
        // Three link formats: track.flexlinkspro.com/...?foid=<source>.A<advertiser>, <brand>.fxo.co/g/<source>/<advertiser>/...,
        // and a program's default link from the API, ...?foid=24.<advertiser>.<link>&trid=<source>.<advertiser> (29 Oct)
        const first = v => (v || "").split(".")[0];
        const source = /(^|\.)fxo\.co$/i.test(u.hostname) ? (u.pathname.split("/")[2] || "")
          : [first(u.searchParams.get("foid")), first(u.searchParams.get("trid"))].find(s => s === FLEX_OK || FLEX_NOT[s])
            || first(u.searchParams.get("foid"));
        if (FLEX_NOT[source]) errors.push(`/${slug} is a FlexOffers link made for ${FLEX_NOT[source]}, which FlexOffers didn't approve: make it for How To Rocket`);
        else if (source !== FLEX_OK) warnings.push(`/${slug}: can't tell which traffic source this FlexOffers link was made for (expected How To Rocket)`);
      }
      // The deals page (data/deals.json): every deal needs its short link, never a FlexOffers one, and a fresh check
      // on the brand's own site (deals end; an old one must come off the page).
      let deals = [];
      try { deals = JSON.parse(fs.readFileSync(path.resolve(__dirname, "..", "data", "deals.json"), "utf8")).deals; }
      catch (_) { errors.push("data/deals.json could not be read"); }
      for (const d of deals) {
        const to = redirects.get(d.slug);
        if (!to) { errors.push(`deal "${d.brand}": /${d.slug} is not in _redirects`); continue; }
        try { if (FLEX.test(new URL(to).hostname)) errors.push(`deal "${d.brand}": /${d.slug} is a FlexOffers link (How To Rocket only, never on the site)`); }
        catch (_) {}
        const age = (Date.now() - Date.parse(d.checked + "T00:00:00Z")) / 864e5;
        if (!(age >= 0)) errors.push(`deal "${d.brand}": "checked" should be a date like 2026-10-29`);
        else if (age > 7) warnings.push(`deal "${d.brand}" was last checked ${Math.floor(age)} days ago: check it on the brand's site, or take it off data/deals.json`);
      }
      // Partner offers (data/partner-offers.json, scripts/partner-offers.py, refreshed by the daily run): each needs its
      // short link, never a FlexOffers or direct-link brand (Synthesia) or a paused one, and the list must stay fresh.
      let po = { offers: [] };
      try { po = JSON.parse(fs.readFileSync(path.resolve(__dirname, "..", "data", "partner-offers.json"), "utf8")); }
      catch (_) { /* no file yet: the deals page shows the checked deals only */ }
      let linkMeta = {};
      try { linkMeta = JSON.parse(fs.readFileSync(path.resolve(__dirname, "..", "data", "short-links.json"), "utf8")); } catch (_) {}
      for (const o of po.offers || []) {
        const to = redirects.get(o.slug), meta = linkMeta[o.slug] || {};
        if (!to) { errors.push(`partner offer "${o.brand}": /${o.slug} is not in _redirects`); continue; }
        try { if (FLEX.test(new URL(to).hostname)) errors.push(`partner offer "${o.brand}": /${o.slug} is a FlexOffers link (How To Rocket only)`); } catch (_) {}
        if (meta.only || meta.direct || meta.paused) errors.push(`partner offer "${o.brand}": /${o.slug} is ${meta.only ? "a How To Rocket-only" : meta.direct ? "a direct-link" : "a paused"} link and can't be on the site`);
        if (BANNED.test(o.text || "")) errors.push(`partner offer "${o.brand}": superlative in "${o.text}"`);
      }
      if ((po.offers || []).length) {
        const age = (Date.now() - Date.parse((po.updated || "") + "T00:00:00Z")) / 864e5;
        if (!(age <= 3)) warnings.push(`data/partner-offers.json is ${Math.floor(age) || "?"} days old: run python3 scripts/partner-offers.py (the daily news run does)`);
      }
      // Switch offers (data/switch-offers.json, Kevin 15 Dec: on a cancel/refund title ONE alternative, never the brand
      // itself; read by scripts/build-editor-lists.py): the offer needs its short link, never a FlexOffers or paused
      // one, and never a brand of its own match list.
      let sw = { switch: [] };
      try { sw = JSON.parse(fs.readFileSync(path.resolve(__dirname, "..", "data", "switch-offers.json"), "utf8")); }
      catch (e) { if (e.code !== "ENOENT") errors.push("data/switch-offers.json could not be read: " + e.message); }
      const plain = s => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "");
      for (const e of sw.switch || []) {
        const who = `switch offer "${(e.match || []).join(", ") || "?"}" -> /${e.offer}`;
        const to = redirects.get(e.offer), meta = linkMeta[e.offer] || {}, tool = data.TOOLS.find(t => t.slug === e.offer);
        if (!Array.isArray(e.match) || !e.match.length || e.match.some(m => typeof m !== "string" || !m.trim() || m !== m.toLowerCase()))
          errors.push(`${who}: "match" must be a list of lowercase phrases`);
        if (!["cancel", "refund", "both"].includes(e.kind)) errors.push(`${who}: "kind" must be cancel, refund or both`);
        if (!e.line || BANNED.test(e.line + " " + (e.lead || ""))) errors.push(`${who}: "line" is missing or has a superlative`);
        if (!to) { errors.push(`${who}: /${e.offer} is not in _redirects`); continue; }
        let flex = meta.source === "FlexOffers";
        try { flex = flex || FLEX.test(new URL(to).hostname); } catch (_) {}
        if (flex) errors.push(`${who}: /${e.offer} is a FlexOffers link (How To Rocket only, never a switch offer)`);
        if (meta.paused) errors.push(`${who}: /${e.offer} is a paused link`);
        const own = [e.offer, tool ? tool.name : meta.name].map(plain).filter(Boolean);
        if ((e.match || []).some(m => own.includes(plain(m)))) errors.push(`${who}: the offer is the brand being cancelled (never pair a brand with itself)`);
      }
      if (data.NEWSLETTER.ready && !redirects.has("newsletter"))
        errors.push('NEWSLETTER.ready is true but _redirects has no "/newsletter" line');
      if (!data.CHANNELS.length) warnings.push("CHANNELS is empty, so the Videos tab has no channel links");
      for (const c of data.CHANNELS)
        if (!c.name || !/^@[A-Za-z0-9._-]+$/.test(c.handle || "")) errors.push(`channel "${c.name || "?"}": handle should look like "@ChannelName"`);

      const slugOf = c => c.toLowerCase().replace(/&/g, "and").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
      const isSponsored = sel => page.$$eval(sel, as => as.filter(a => !a.relList.contains("sponsored")).length);

      // Home (since 1 Nov 2026): the app news front page; the category list is on /how-tos/.
      const leadHref = await page.$eval(".front .lead-story h2 a", a => a.getAttribute("href")).catch(() => "");
      if (!/^\/news\/[a-z0-9-]+\/$/.test(leadHref)) errors.push("home: the lead story should link to its /news/<slug>/ page (run node scripts/build-pages.js)");
      if (!(await page.$$eval(".front .srows li", e => e.length))) errors.push('home: no stories under "Latest app news"');
      if (await isSponsored(".front .dmini a")) errors.push('home: deal links missing rel="sponsored"');
      if (data.NEWSLETTER.ready && !(await page.$(".front [data-join] .newsletter"))) errors.push("home: the newsletter box is missing");
      if (leadHref) {
        await page.click(".front .lead-story h2 a");
        await page.waitForURL("**" + leadHref, { timeout: 5000 }).catch(() => errors.push("home: the lead story link does not open its page"));
        await page.goBack();
        await page.waitForSelector(".front", { timeout: 3000 }).catch(() => {});
        if (!(await page.$(".front"))) { errors.push("back button does not return to the front page"); await page.goto(FILE); }
      }

      // How-tos (Kevin, 1 Nov: "maybe have just the search bar"): the search first, then one line of links to every
      // category that has tools, each pointing at its /category/<name>/ page.
      await page.goto(BASE + "/how-tos/");
      const catHrefs = await page.$$eval(".catline a", as => as.map(a => a.getAttribute("href")));
      const withTools = data.CATEGORIES.filter(c => data.TOOLS.some(t => t.category === c));
      const expectHrefs = withTools.map(c => `/category/${slugOf(c)}/`);
      if (catHrefs.length !== withTools.length) errors.push(`how-tos links ${catHrefs.length} categories, expected ${withTools.length}`);
      else if (catHrefs.join() !== expectHrefs.join()) errors.push("how-tos category links don't point at /category/<name>/ pages");
      if (!(await page.$("#q"))) errors.push("how-tos: the search box is missing");
      // The search finds videos (how-tos/search.json, loaded on the first search).
      await page.fill("#q", "wise");
      await page.waitForSelector("#res:not([hidden]) li", { timeout: 8000 }).catch(() => errors.push("how-tos: the search shows no results for \"wise\""));
      await page.goto(FILE);

      // Old "#" links (YouTube descriptions) forward to the real pages.
      for (const [hash, to] of data.CATEGORIES.map(c => [slugOf(c), `/category/${slugOf(c)}/`]).concat([["about", "/about/"]])) {
        await page.goto(FILE + "#" + hash);
        await page.waitForURL("**" + to, { timeout: 5000 }).catch(() => {});
        if (page.url() !== BASE + to) errors.push(`useandlike.com/#${hash} does not forward to ${to}`);
      }

      // Each category page: all its tools with Visit buttons; each tool page: a Visit button to its short link.
      const mainPage = page;
      const pageCheck = async (p, label, page = mainPage) => {
        const res = await page.goto(BASE + p);
        if (!res || res.status() !== 200) { errors.push(`${label}: page missing (run node scripts/build-pages.js)`); return null; }
        if (await page.$eval('link[rel="canonical"]', l => l.href).catch(() => "") !== "https://useandlike.com" + p)
          errors.push(`${label}: canonical link should be https://useandlike.com${p}`);
        const width = await page.evaluate(() => document.documentElement.scrollWidth);
        if (width > 390) errors.push(`${label} scrolls sideways on a phone (${width}px wide)`);
        const text = await page.evaluate(() => [document.title, (document.querySelector('meta[name="description"]') || {}).content || "",
          ...[...document.querySelectorAll("main h1, main .lead, main .desc, main .note, main .checks li, main.info p, main .dek, main .callout p, main .todo p, main .details p")].map(e => e.textContent)].join(" | "));
        const bad = text.match(BANNED);
        if (bad) errors.push(`${label}: superlative "${bad[0]}" in the page text`);
        // The share picture (og:image) must be one of our files (story pictures: node scripts/story-pictures.js).
        const og = await page.$eval('meta[property="og:image"]', m => m.content).catch(() => "");
        if (og) {
          const file = path.join(ROOT, decodeURIComponent(new URL(og).pathname));
          if (!og.startsWith("https://useandlike.com/") || !fs.existsSync(file)) errors.push(`${label}: share picture ${og} is missing (run node scripts/story-pictures.js)`);
        }
        return page;
      };
      for (const c of data.CATEGORIES) {
        const p = `/category/${slugOf(c)}/`;
        if (!(await pageCheck(p, `category page "${c}"`))) continue;
        const rows = await page.$$eval(".row", e => e.length);
        const expected = data.TOOLS.filter(t => t.category === c).length;
        if (rows !== expected) errors.push(`category page "${c}": ${rows} tools, expected ${expected}`);
        if (await isSponsored(".row a.name, .row a.visit")) errors.push(`category page "${c}": affiliate link missing rel="sponsored"`);
      }
      const noindex = new Set();
      for (const t of data.TOOLS) {
        const p = `/tool/${t.slug}/`;
        if (!(await pageCheck(p, `tool page "${t.name}"`))) continue;
        const visit = await page.$$eval("a.visit", as => as.map(a => ({ href: a.getAttribute("href"), sponsored: a.relList.contains("sponsored") })));
        if (!visit.length || visit.some(v => v.href !== "/" + t.slug || !v.sponsored))
          errors.push(`tool page "${t.name}": Visit button should go to /${t.slug} with rel="sponsored"`);
        if (await page.$('meta[name="robots"][content*="noindex"]')) noindex.add(p);
      }
      for (const p of ["/about/", "/how-we-choose/", "/how-we-make-money/", "/work-with-us/", "/how-tos/", "/news/"]) await pageCheck(p, `page ${p}`);
      // App news: every story file has its page. Four tabs share the list (1 Jan 2027: 2,800 stories one by one took
      // 15+ minutes); each tab is set up like the main one and every page gets the same checks.
      const newsDir = path.join(ROOT, "data", "news");
      const stories = fs.existsSync(newsDir) ? fs.readdirSync(newsDir).filter(f => f.endsWith(".json")) : [];
      let nextStory = 0, storiesChecked = 0;
      await Promise.all([1, 2, 3, 4].map(async () => {
        const tab = await browser.newPage({ viewport: { width: 390, height: 844 }, colorScheme: scheme });
        tab.on("pageerror", e => errors.push(`[${scheme}] page error on ${tab.url()}: ${e.message}`));
        tab.on("console", m => m.type() === "error" && errors.push(`[${scheme}] console on ${tab.url()}: ${m.text()}`));
        await tab.route("https://subscribe-forms.beehiiv.com/**", r => r.fulfill({ contentType: "text/javascript", body: "" }));
        while (nextStory < stories.length) {
          const f = stories[nextStory++];
          storiesChecked++;
          if (!(await pageCheck(`/news/${f.replace(/\.json$/, "")}/`, `story page ${f}`, tab))) continue;
          const og = await tab.$eval('meta[property="og:image"]', m => m.content).catch(() => "");
          if (!og.includes("/img/stories/")) warnings.push(`story page ${f}: no story picture yet (run node scripts/story-pictures.js, then node scripts/build-pages.js)`);
        }
        await tab.close();
      }));
      if (storiesChecked !== stories.length) errors.push(`only ${storiesChecked} of ${stories.length} story pages were checked`);
      console.log(`info ${storiesChecked} story pages checked`);

      // The sitemap lists the pages search engines should show (not the "noindex" ones), and they exist.
      const sitemap = fs.existsSync(path.join(ROOT, "sitemap.xml")) ? fs.readFileSync(path.join(ROOT, "sitemap.xml"), "utf8") : "";
      const listed = [...sitemap.matchAll(/<loc>https:\/\/useandlike\.com(\/[^<]*)<\/loc>/g)].map(m => m[1]);
      if (!listed.length) errors.push("sitemap.xml is missing or empty (run node scripts/build-pages.js)");
      for (const p of listed) {
        if (noindex.has(p)) errors.push(`sitemap.xml lists ${p}, which is marked noindex`);
        if (!fs.existsSync(path.join(ROOT, p, "index.html")) && p !== "/") errors.push(`sitemap.xml lists ${p}, which doesn't exist`);
      }
      console.log(`info ${listed.length} pages in the sitemap; ${noindex.size} tool pages wait for more content (noindex)`);
      await page.goto(FILE);

      // Videos tab: a button per category plus "All"; videos.js loads, cards page in with "Show more".
      await page.click("#nav-videos");
      await page.waitForFunction(() => location.hash === "#videos");
      await page.waitForFunction(() => window.CHANNEL_VIDEOS && !document.querySelector(".loading"), null, { timeout: 15000 }).catch(() => {});
      const vdata = await page.evaluate(() => ({ n: (window.CHANNEL_VIDEOS || []).length, tools: window.CHANNEL_VIDEO_TOOLS || [], ids: (window.CHANNEL_VIDEOS || []).map(r => r[0]), used: [...new Set((window.CHANNEL_VIDEOS || []).map(r => window.CHANNEL_VIDEO_TOOLS[r[3]]))] }));
      if (!vdata.n) errors.push("videos.js did not load (run python3 scripts/build-videos.py)");
      const toolNames = new Set(data.TOOLS.map(t => t.name));
      for (const t of vdata.tools) if (!toolNames.has(t)) warnings.push(`videos.js lists videos for "${t}", which is no longer in TOOLS (re-run scripts/build-videos.py)`);
      const total = data.VIDEOS.length + vdata.n;
      const chips = await page.$$eval(".chips .chip", e => e.length);
      if (chips !== data.CATEGORIES.length + 1) errors.push(`Videos tab has ${chips} category buttons, expected ${data.CATEGORIES.length + 1}`);
      const cards = await page.$$eval(".vgrid .vcard", e => e.length);
      if (cards !== Math.min(24, total)) errors.push(`Videos tab shows ${cards} videos at first, expected ${Math.min(24, total)}`);
      const allShown = await page.evaluate(() => { const b = document.querySelector("button.more"); let i = 0;
        while (b && !b.classList.contains("hidden") && i++ < 1000) b.click(); return document.querySelectorAll(".vgrid .vcard").length; });
      if (allShown !== total) errors.push(`"Show more" reaches ${allShown} videos, expected ${total}`);
      for (const v of data.VIDEOS) {
        const id = (v.url.match(/[?&]v=([\w-]{11})$/) || [])[1];
        if (!id) errors.push(`video "${v.title}": URL should end in ?v= and an 11-character video ID`);
        else if (!fs.existsSync(path.resolve(__dirname, "..", "thumbs", id + ".jpg"))) warnings.push(`video "${v.title}": no thumbnail at thumbs/${id}.jpg`);
      }
      const noThumb = vdata.ids.filter(id => !fs.existsSync(path.resolve(__dirname, "..", "thumbs", id + ".jpg")));
      if (noThumb.length) warnings.push(`${noThumb.length} channel videos have no thumbnail yet (run python3 scripts/build-videos.py)`);
      let catTotal = 0, searchRows = 0;
      for (const c of data.CATEGORIES) {
        await page.goto(FILE + "#videos-" + slugOf(c));
        await page.waitForFunction(() => !document.querySelector(".loading"), null, { timeout: 8000 }).catch(() => {});
        catTotal += await page.evaluate(() => { const b = document.querySelector("button.more"); let i = 0;
          while (b && !b.classList.contains("hidden") && i++ < 1000) b.click(); return document.querySelectorAll(".vgrid .vcard").length; });
        searchRows += await page.$$eval(".vrow", e => e.length);
      }
      if (catTotal !== total) errors.push(`category video pages show ${catTotal} videos, expected ${total}`);
      const withVideos = new Set(data.VIDEOS.map(v => v.tool).filter(Boolean).concat(vdata.used));
      const expectSearch = data.TOOLS.filter(t => !withVideos.has(t.name)).length;
      if (searchRows !== expectSearch) errors.push(`${searchRows} tools offer channel search, expected ${expectSearch}`);
      await page.goto(BASE + "/category/" + slugOf(data.CATEGORIES[0]) + "/");
      const tabs = await page.$$eval("a.visit", as => [...new Set(as.map(a => a.target === "_blank" ? "new" : "same"))]);
      console.log(`info links open in: ${tabs.join(", ")} tab`);
    }
    const width = await page.evaluate(() => document.documentElement.scrollWidth);
    if (width > 390) errors.push(`[${scheme}] page scrolls sideways on a phone (${width}px wide)`);
    await page.screenshot({ path: path.join(process.env.CHECK_OUT || require("os").tmpdir(), `useandlike-${scheme}.png`), fullPage: true });
    await page.close();
  }

  if (ONLINE) {
    const page = await browser.newPage();
    for (const [slug, url] of redirects) {
      if (/example\.com/.test(url)) continue;
      try {
        const res = await page.goto(url, { timeout: 20000, waitUntil: "domcontentloaded" });
        const status = res ? res.status() : 0;
        if (status >= 400) warnings.push(`/${slug}: link returned HTTP ${status} (${url})`);
        // Yazing sends brands it doesn't (or no longer) carry to its general coupon page, with HTTP 200.
        else if (/yazing\.com\/topdeals/.test(page.url())) warnings.push(`/${slug}: Yazing doesn't have this brand (any more), the link ends on its general coupon page (${url})`);
        else console.log(`ok   /${slug} -> ${page.url()}`);
      } catch (e) { warnings.push(`/${slug}: link could not be opened (${e.message.split("\n")[0]})`); }
    }
  }

  await browser.close();
  server.close();
  warnings.forEach(w => console.log("WARN " + w));
  errors.forEach(e => console.log("FAIL " + e));
  console.log(errors.length ? `\n${errors.length} problem(s) found.` : `\nAll checks passed (${warnings.length} warning(s)).`);
  process.exit(errors.length ? 1 : 0);
})();
