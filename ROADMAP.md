# IPO Watch: living roadmap

> **The build story and achievements page is `ACHIEVEMENTS.md`** (plain language, written 6 Dec 2026; update it when something notable ships).

The one page that answers: where are we, what went wrong, what is open, and
what would make this world class. Written in plain language. `CLAUDE.md` holds
the rules and the technical history; this page holds the plan.

**Keeping it alive:** whoever works on this updates the page in the same change
(done, found, decided, still open). Dated entries, newest first. Nothing here
is ever deleted, only marked done.

Last updated: 7 Dec 2026. **Fresh session? Read section 0 first.**

**2 Jan 2027 (owner's requests):** safety-net "healthy" line is now 40 s (was 45). The Sunday wrap trigger now re-arms itself first and
sets the week's listing and closing reminders even if the wrap fails. The owner allowed IPO4u (ipo4u.in) as another source: NOT in use yet.
The session's network blocks the site, its terms and robots.txt have not been read, and they must be checked before anything reads it.

**23 Dec, evening:** the owner got the routine's report at 5:02 PM AND a second one from the safety net: the run took 53 s, under
the old 55 s "healthy" line (the IPOGyan reader makes far fewer requests). Safety-net threshold now 45 s (trigger prompt updated).
Sillverton and Svatantra scorecards sent; NSE's list matched.

### 23 Dec 2026: GMP IS BACK, FROM IPOGYAN (owner: "report gmp from whatever source you find, track them, make a note and add apt disclaimer", from a personal point of view)

Live from this change. IPO list, GMP and dates: ipogyan.in; subscription and extra upcoming IPOs: IPOWatch. Every GMP
shows its "as of" date; older than 3 days is hidden; disclaimer in the text, caption, midday message and image;
"none above 25% GMP" is no longer claimed when no GMP is known. Sources compared and the reasons for each in
`docs/GMP_SOURCES.md`. The Default environment now allows the seven sites checked. **Open:** ask ipotrack.in or
ipomarket.in for written permission if the owner wants a second source to cross-check; watch IPOGyan's freshness
(hand-entered); IPOGyan lists upcoming IPOs late, so some show GMP "Not updated".

### 23 Dec 2026: WHY GMP DISAPPEARED - a SEBI advisory (owner asked to check across sites)

Web search only (sebi.gov.in and other sites are not on this environment's network allowlist, so **no primary text or other site was opened; treat wording as secondhand**). Reports say SEBI issued a caution on 23 Nov 2026 and an advisory on 16 Dec 2026 telling market infrastructure institutions, registered intermediaries and regulated entities (one report: and persons acting on their behalf) not to publish or circulate IPO GMP, nor link to or associate with sites that do. Reported as an advisory, not a regulation; no penalty named; reports say it does not itself bind unregistered websites. IPOWatch (our source) renamed it "Unlisted Price" (11 Dec), removed the GMP columns (17-18 Dec) and removed the page (22 Dec). Reported stopped: IPO Ji, IPO Decode, IPO Guru, IPO Dhan; InvestorGain reported dropped/frozen. Some small sites still appear in search with 22-23 Dec figures that disagree with each other (Sagar Defence Rs1 to Rs5). Note that our weekly wrap, listing scorecards and track record still print the GMP we reported earlier. **Owner to decide** whether GMP stays in any output, after checking their own position (employer/regulated-entity ties, and those of the people they forward to). No other source is to be used without an explicit yes; do not rename GMP to get round the advisory.

### 22 Dec 2026: IPOWATCH REMOVED ITS GMP PAGE - THE DAILY RUN CANNOT RUN AS BUILT (read this first)

GMP figures vanished from IPOWatch's GMP table on 18 Dec (every GMP read "Not updated" for days 18-21 Dec; honest, nothing guessed). On 22 Dec at about 2 PM IST the page `/ipo-grey-market-premium-latest-ipo-gmp/` began answering **HTTP 308 permanent redirect to the home page** ("/"), which has no table and no mention of GMP at all (its menu is now Upcoming IPO, IPO Calendar, Live Subscription, Allotment, Review). The run stops by design ("returned no tables ... nothing published"), and **two failure notices went to the owner's Telegram** from the closing-day update attempts (the second was my one retry; never retry again: the page size was identical, 98741 bytes, so it is deterministic). The subscription page still works (HTTP 200, 10 cards). The 5:00 PM routine will also stop and send its own "could not run" notice until the owner decides.
**Decisions needed from the owner (nothing built yet; all change what is published):** (A) rebuild the reader to use IPOWatch's remaining pages (home "Upcoming IPOs" list with dates and price band, Live Subscription cards, IPO Calendar, Allotment) and publish a report WITHOUT GMP (subscription, dates, price band, listing results from NSE); (B) pause the daily report until a GMP source exists; (C) find another GMP source (needs the owner's explicit yes; the standing rule is not to substitute another site). The evening listing scorecards (NSE data) and the Week-Ahead card are unaffected as long as they have saved reports to read; the "GMP said" lines will keep using the last GMP we published.

### 7 Dec 2026: SAVE POINT before compaction - read this first, then the 29 Nov block below for older history

**Delivery now (one copy a day, user: "send me only 1 copy everyday").** The 5:00 PM routine `trig_01RLth6vAxrBZNfhHCXmWNDV` (fires about 5:12 PM IST) is the one
Telegram sender. The safety net `trig_01AnmiV5iED3Xe8jVFkVd7zD` now fires at 5:25 PM IST (11:55 UTC), bound to THIS persistent session: it checks the routine's `last_run`
(SUCCEEDED, fired today, at least 55 s; a blocked run is 33-35 s, a real one about 72 s). Healthy -> `python3 -m ipo_watch.run --silent` (saves history, sends nothing).
Not healthy or unsure -> run normally and send. Sundays also: `--mode week` (Week-Ahead card) after the silent run. **Compact this session, never start a fresh one** (triggers and reminders are bound to it).

**Built and merged 6 Dec:** Week-Ahead card (`--mode week`, dates only for closed IPOs awaiting listing; redesigned, no one-line summary, one name size), `--silent`,
real run time in the header, image capped at 10 rows plus tiers 4 and 5, listing date only (no Allot), brand mark (Inner Circle, `_mj`), text file dropped from Telegram,
cut-down-page guard in `check_pages`, `% CHANGE` column handled. 131 tests. `ACHIEVEMENTS.md` is the build story.

**Design pass v2 on the DAILY image (user: "go with option 2", then "merge it" after the spacing fix) - MERGED 7 Dec (PR 99), live from the next daily run.** Spacing fix after owner feedback ("third section looks rushed"): tight tiers keep a floor of space between sections and in the closed / recently-listed rows; 4 Dec and 5 Dec now 1080x1341 (tier 5, strip kept), 1 Dec 1203. Busy days sit close to the 1350 limit: a day with a few more rows will drop the Recently-listed strip from the picture (it stays in the text); watch the run log's `1080xNNNN`. Original note follows. Branch `claude/design-pass-v2` (commits 7ef102e type system,
d3acb07 option 2). Option 2 folds "Highest GMP / Top Retail / Top Total" and the GMP track-record tiles into ONE compact card (all data-verify keys unchanged, 131 tests pass).
Real days: 1 Dec 1080x1203 (tier 3, was 1245), 4 Dec 1080x1314 (tier 5, was 1332), 5 Dec 1080x1302 (tier 5, was 1319). Honest finding: the saving is modest (17-42 px);
busy days still need tier 5 (tier 4 does not fit 4 Dec / 5 Dec), so the gain is consistency and calm, not much bigger type on busy days. Previews sent. 
The listing scorecard design has not been touched; it follows whichever direction is chosen.

**Listing scorecard, same design pass (7 Dec, owner: "do the same for the listing scorecard", then "merge it") - MERGED (PR 101), live from the next scorecard (first one: Tue 8 Dec, Matangi Rubber, 7:30 PM IST).** Counts-only glance line (new verified key `glance`, `listing.listing_glance_text`), sentence-case labels, roomier rows, bold gap, brand signature. 132 tests. A three-listing day is 1080x810.

**21 Dec: IPOWatch added an "IPO Rating" column** (its own opinion) to the GMP table. Unread and harmless today (the real name column comes first), but its name starts with "ipo", so a reorder could have taken it for the name; `parse.BANNED` now lists "ipo rating" and "rating", fingerprint re-pinned, test added (136 tests). GMP is still missing from IPOWatch's page on 21 Dec (day 5, "Not updated" everywhere).

**Reminders armed 20 Dec (weekly wrap sent):** closing-day 08:30 UTC: 21 Dec Hotel Polo + Ujin + Carlsberg + Appl `trig_01CQZ3WLVAdCjDmHE2XBtT6S`, 22 Dec Anjali + NDR InvIT `trig_01RnFZY8J5tc3EJC9dtFWCpR`, 24 Dec Supreet + Krishna + Sagar `trig_01VXyFayMryNKd7sjTfpvUJs`. Listing scorecard 14:00 UTC: 24 Dec Hotel Polo + Ujin + Carlsberg + Appl `trig_01H1ynacb4ThA9KBcrkLS8PK`. Next wrap Sun 27 Dec 11:40 UTC `trig_01FvgM9ATi91NVt2n7tETqr7` (arms Transline's 30 Dec close and the 28-31 Dec listings of Anjali, Supreet, Krishna, Sagar, NDR). Reminder prompts now say to compare the scorecard run with NSE's own list.

**18 Dec: two IPOWatch/NSE surprises.** (1) **IPOWatch's GMP page showed no GMP at all** (table and cards: only price band, dates, last updated, which still read 17 Dec), at the 5:25 PM IST check and again at 7:30 PM; every GMP in that day's report read "Not updated" (honest, nothing guessed, no other site used). Whether this is a pause or a permanent change is unknown; check each day. Open questions for the owner: a "GMP unavailable today" notice, or stop the run when every GMP is missing (neither built; both change what is published). (2) **Oravel Stays (Oyo)** listed on NSE (PRISMOYO) 18 Dec but got no scorecard at 7:30 PM: IPOWatch's bracketed nickname made our name longer than NSE's "Oravel Stays Limited". `listing.match_symbol` now also tries the name without brackets (exact first, unique prefix, ambiguity still skipped); test added (135 tests); the scorecard was sent late that evening.

**17 Dec: IPOWatch moved GMP out of the GMP table.** The table kept only name, price band, date, type, status, last updated; the GMP figure (and the trend arrow and the estimated "Unlisted Price") now appear only in a card list under it (`gmp-mobile-box`). Every GMP came back "Not updated" (33 gaps in the report) until `parse._fill_gmp_from_cards` read the cards: a row's GMP is taken from the card with the same name only if the card's price band agrees with the table's; the estimate and the arrow are never read. Fingerprint re-pinned, test added (134 tests). The 5:02 PM routine's copy that day may have carried "Not updated" GMPs (its session is not visible), so a corrected report was sent after the fix. Open idea (ask first, it changes when we publish): stop the run if every open Mainboard IPO has no GMP.

**11 Dec: IPOWatch swapped the GMP table's `% CHANGE` column for `Unlisted Price`** (its own estimated listing price and gain, e.g. `₹167.00 (31.50%)`). Nothing published was wrong (it sat after Price Band so the band won), but a reordered table could have taken it for the price. `parse.BANNED` now lists "unlisted", fingerprint re-pinned, test added (133 tests). Merged as a parser repair.

**Reminders armed 13 Dec (weekly wrap sent):** closing-day 08:30 UTC: 14 Dec Lalbaba + Social Worth `trig_01EMfxZrDXEKKHST2JrFX8gp`, 15 Dec Atomberg + Oravel `trig_01MMMnPcPtc8WNmDA6QDtLFZ`. Listing scorecards 14:00 UTC: 17 Dec Lalbaba + Social Worth `trig_01UUwkVKNm2ViBUAwKGxayhY`, 18 Dec Atomberg + Oravel `trig_01BwPWEgxKWfRR6YnNLKcLCC` (14, 15, 16 Dec scorecards were armed on 6 Dec). Next wrap Sun 20 Dec 11:40 UTC `trig_01NhP78gEC8Hu5HJEvqX9haS`; it arms Hotel Polo Towers + Ujin Pharma (close 21 Dec) and Anjali Labtech + NDR InvIT (close 22 Dec). Lesson: if a closing-day reminder reaches the session after 5 PM IST (session restart), do not send it (it would say "final numbers follow in the 5:00 PM update").

**Reminders armed 6 Dec (weekly wrap done, sent):** closing-day 08:30 UTC: 8 Dec `trig_015jPgEPJH7ByJqaPJ9bjVSh`, 9 Dec `trig_01HxfrvfzDffnCejdNFjdq3j`, 10 Dec `trig_01GL5XXCeWHpm1Fc8W91LdRv`, 11 Dec `trig_01GvA6XPLfFJ4XyKFoKXKLtK`. Listing scorecards 14:00 UTC: 11 Dec `trig_01WiLGWZXV3tAta3aK1far2x`, 14 Dec `trig_011broMiPP67v6vDSFZ3XjVC`, 15 Dec `trig_01XDF1WKNBYZarvGFcuA2H5K`, 16 Dec `trig_01F3so3LjxNAzSSbgyZuHmd3`. Next weekly wrap: Sun 13 Dec 11:40 UTC `trig_01XzSeRYwL21NtT9v7hfxt8f` (it re-arms itself and the next week's reminders).

**Decisions (6 Dec):** GitHub go-live deferred (a real test showed GitHub can be served a cut-down page; guard added; needs a clean second real test and the owner's yes). Backup stays
(it is also the memory-keeper). Audience: a small trading community plus the people the owner applies through. Public version and logo: not yet (swap the logo in for the ring mark when shared).

**Open / next:** (1) design pass v2 merged; look at tomorrow's real image. (2) Sunday 6 Dec 11:40 UTC weekly wrap (`trig_01GCvZDPEjCKMoctZ2X2FCNy`): run `--mode weekly`, paste, re-arm 13 Dec 11:40 UTC, and
schedule the coming week's closing-day reminders (08:30 UTC) and listing scorecards (14:00 UTC): closing 8 Dec Integris, Tmc, Travelstack; 9 Dec Gujarat Victory; 10 Dec Mehta Hitech, Milestone Gears;
11 Dec InCred, Veritas (Encube 7 Dec already set, `trig_01LNsoVNPtXYDjwPG5w2HoNV`). Listings existing: 8 Dec Matangi `trig_01TbnQqh3niTETV1wQwgybHx`, 9 Dec Swara + Monomark `trig_01L1sjQKZN5YYZPGRG2KJNRm`,
10 Dec Encube `trig_01FNjb8ndLW9ReNvK9mC5VyM`; missing 11 Dec (Integris, Tmc, Travelstack), 14 Dec Gujarat, 15 Dec Mehta + Milestone, 16 Dec InCred + Veritas (NSE's date wins).
(3) Mon 7 Dec 12:15 UTC GitHub dry-run check (`trig_01P5bUqYnxfojzDfwuMvF7JZ`): dry run only, may FAIL on the new guard if GitHub gets a cut-down page; never message the user on a FAIL, log a row.
(4) Check each day's run log `1080xNNNN` (4:5 limit) and `LAYOUT CHANGE`. (5) Ideas, in order: monthly "GMP Reality Check" card, allotment-day nudge, SME Watch (only if the SME rule is widened).

### 29 Nov 2026: STATE OF PLAY - save point, read this first (everything below it is history)

**How the daily update reaches the user now.** Two paths, both live:
1. The **5:05 PM IST backup** trigger `trig_01AnmiV5iED3Xe8jVFkVd7zD` (switched back on 12 Nov) fires into the long-running interactive session, which
   runs the report by hand: work in `/home/user/Scratchpad` (NOT `~/Scratchpad`), `python3 -m pip install -q -r requirements.txt`, curl-check IPOWatch (200),
   `python3 -m ipo_watch.run --outdir output > /tmp/runNN.log 2>&1`, send PNG + .txt with SendUserFile, paste the report in a code block, quote the Telegram
   line, flag odd things. Cross-check a few figures against the saved snapshot in `output/snapshots/` (all 12 days so far matched).
2. The **5:00 PM routine** `trig_01RLth6vAxrBZNfhHCXmWNDV` (fires about 5:12 PM IST) is intermittent: delivered 1 Nov, blocked by the permission checker 12 Nov.
   **The user asked on 29 Nov to test-fire it** (session `cse_013sUuJqjDDPcnSFvi3JQ5DG`, 12:01 PM IST); the user will confirm from Telegram whether it delivered.
   **Unanswered:** does the user get a second copy of each daily report around 5:13 PM? If yes, the routine works and the backup can be paused
   (needs the user's say-so; `update_trigger enabled=false`); if no, keep the backup.
   **Result 29 Nov: the test-fired routine DELIVERED at 12:02 PM IST** (user's Telegram screenshots: image, plain photo caption, full report in a code block, and the third short
   WhatsApp-caption block with Copy button, all present). One success is not proof (it delivered 1 Nov, blocked 12 Nov): keep the backup until the user has seen the routine's own
   scheduled ~5:12 PM copy on several days, then ask before pausing it. Quirk: a report run at midday still prints "5:00 PM IST" in its header and uses the page data of that moment.
- The session also sends, as self-re-arming one-off `send_later` reminders: the **Sunday weekly wrap** (11:40 UTC; the 29 Nov one is `trig_01NARSUQmCSTtXVpzMwZu88A`;
  each one must re-arm the next Sunday and schedule the coming week's scorecards) and the **evening listing scorecards** (14:00 UTC = 7:30 PM IST, run
  `--mode listing` in the background, NSE's listing date wins). Done: Crystal Crop (26 Nov, +2.21% vs GMP 5.51%), Mahanadi Coalfields (27 Nov, -1.47% vs GMP 0.00%).
  **To schedule at the 29 Nov wrap:** Foodlink F&B Holdings lists 3 Dec, Matangi Rubber 8 Dec, Swara Baby Products 9 Dec (IPOWatch dates; NSE wins);
  Monomark Engineering 9 Dec, Encube Ethicals 10 Dec, Integris Medtech undated.
- **GitHub dry-run check** (`trig_01P5bUqYnxfojzDfwuMvF7JZ`, Mondays 12:15 UTC): 16 Nov PASS, 23 Nov PASS, 30 Nov PASS = **3 of 3 (30 Nov): user asked about going live, waiting for an explicit yes**. Per the plan, asking the user
  (plain words, wait for an explicit yes) about going live: cron lines `30 11 * * *` daily, `30 8 * * *` midday, `55 11 * * *` watchdog, `30 13 * * 1-5` listing,
  `30 12 * * 0` weekly (UTC), retire the 5:05 PM backup, the user deletes the 5:00 PM routine. New-layout pass rule: log shows `image data check passed`, no
  403/ABORTED, and the rows read match the page's announced counts (the old "100 subscription rows" rule no longer applies: that page lists only open IPOs).
  **The built-in GitHub tools were retired in late Nov: use `gh api` (REST only; `gh pr` / GraphQL refused). Dispatch:
  `gh api -X POST repos/arthurstrikes/Scratchpad/actions/workflows/ipo-watch.yml/dispatches -f ref=main -f 'inputs[send_telegram]=false'`;
  open a PR with `gh api -X POST repos/.../pulls`, merge with `gh api -X PUT repos/.../pulls/N/merge -f merge_method=squash`.**

**Decisions the user has made (do not undo without asking):**
- 17 Nov, "let's go with your recommendations": every daily send ends with a third **short WhatsApp caption** message (under 1,000 characters, tap-to-copy), because WhatsApp
  trims an image caption at 1,024 characters and the full report is longer. The full report is unchanged. **Not yet confirmed by the user that it arrived and pastes untrimmed.**
- Earlier, still in force: Telegram is the delivery channel (direct WhatsApp automation declined 29 Aug; unofficial libraries and phone automation will not be built);
  saved reports go to the `history` branch automatically (12 Nov); High GMP flag above 25%; GMP % shown whole from 10%; urgency tags only for closing today/tomorrow;
  QIB/NII never shown; never guess a number; no investment advice; merge low-risk fixes myself and tell the user.

**DIRECT WHATSAPP DELIVERY: SCRAPPED FOR NOW (user, 29 Nov 2026).** Nothing was built. Do not raise it again unless the user does. For the record, research of 19-20 Nov: WhatsApp Cloud API
costs per recipient for one daily message are about Rs0.115 + GST (utility, about Rs50 a year) or Rs0.8631 + GST (marketing, about Rs372 a year); a daily market summary may be classed as marketing;
figures are third-party (Meta's own page was not reachable from the sandbox); templates need a fixed format; setup needs a spare number and business verification that only the user can do. Every other
free route breaks WhatsApp's terms. Telegram plus the short caption (below) stays the delivery.

**CLOSING-DAY UPDATE: YES (user, 29 Nov: "ok").** `--mode midday` (text only, tap-to-copy, only for Mainboard IPOs whose last bidding day is today; prints "nothing to send" otherwise) is now sent at
**2:00 PM IST (08:30 UTC) on closing days** by self-re-arming `send_later` reminders in this session, the same pattern as the scorecards. Scheduled 29 Nov: 30 Nov Foodlink F&B Holdings
(`trig_01Dm46xiW9yXff1nqE2zqELW`), 3 Dec Matangi Rubber (`trig_01SH2SCnndqdWtotbsigYg2u`), 4 Dec Swara Baby Products and Monomark Engineering (`trig_01S16N4zPFE2ZHB8bCmW8sCR`), 7 Dec Encube Ethicals
(`trig_01LNsoVNPtXYDjwPG5w2HoNV`). Integris Medtech has no verified dates yet: schedule when it does. **The Sunday weekly-wrap reminder must also schedule the coming week's closing-day reminders
from the latest daily report (closing dates), next to the listing scorecards.** Tested 29 Nov: the mode runs and, with nothing closing, says so and sends nothing.

**Routine's own scheduled copy SEEN, 29 Nov (user's Telegram screenshots, 20:24 IST):** two complete sets in the chat, the backup's at 17:06 and the 5:00 PM routine's at 17:13 (image, short caption, full report, short WhatsApp block; figures identical), plus the weekly wrap at 17:10. That is day 1 of the 'several days' needed before the backup is paused; user has NOT yet been asked to pause it (ask after about 3 more days of both copies).

**30 Nov incident log:** IPOWatch added a `% CHANGE` column to the GMP table (its own estimated gain). Report unaffected; column banned in `parse.BANNED`, fingerprint re-pinned, fixture and test added (119 tests). Foodlink closing-day update delivered 2:01 PM IST. Routine's own 5:13 PM copy: day 2 to be confirmed by user.

**6 Dec, Week-Ahead card built (user: 'proceed as per your recommendations, will take a look at live'):** `--mode week`, 131 tests, picture verified (74 figures on the first preview). First live card: Sunday 6 Dec after the 5:25 PM safety-net run. DECIDED (owner: 'you decide'): the Week-Ahead also shows allotment and listing DATES ONLY for IPOs that closed in the last 7 days and have not listed (Swara, Matangi etc.); the rule that keeps closed IPOs out of the daily report is unchanged. Card redesigned the same day (day cards, date as hero, deadline in amber, glance line); verified 79 figures on the preview. Next: apply the same design pass to the daily image and listing scorecard AFTER the owner has seen the live Week-Ahead (do not destabilise the live daily run on a Sunday). Next in the order I recommended: monthly GMP Reality Check card, allotment-day nudge, SME Watch (only if the SME rule is widened).

**7 Dec, design pass v2 on the DAILY image (owner: 'proceed with the design pass'): PREVIEWED, NOT MERGED.** Branch `claude/design-pass-v2` (pushed): sentence-case quiet labels, larger fine print, a soft orange wash on High GMP rows, three type sizes plus a last-resort fourth (was six) so type is consistent from day to day. Honest result: an improvement in calm and legibility, NOT '5x'; busy days end at about 1,330 px (limit 1,350) because larger type costs height. A bigger step needs the owner to choose what to simplify (options sent in chat). Do not merge without the owner's yes.

**6 Dec, Week-Ahead polish (owner asked 'one line summary needed? font sizing uniform?'):** removed the one-line summary from the card and its text block (it repeated the cards and 'N last days' counted events, not IPOs) and made every IPO name the same size (allotment/listing names had been 3px smaller). The DAILY image keeps its signed-off glance line unless the owner asks otherwise. Compacting the session: owner will do it after 6 PM IST on 6 Dec.

**6 Dec, answers and decisions (user replies to the build-story questions):** (1) AUDIENCE (closes A8): a small trading community, including the people through whom the owner applies for IPOs; it must be dependable and instantly understandable; the heavier delivery routes (Business API, Channels) stay unneeded for now. (2) Public/shareable polished version: NOT YET, logged for the future (shorter one-page PDF or post, brand included, internal mistakes left out). (3) Logo: NOT YET, owner will share later; swap it for the ring mark when it arrives. (4) GitHub test send: owner said 'you decide'. DONE 6 Dec 09:32 UTC: one real run with Telegram on. Telegram delivery from GitHub WORKS and the history branch save by the workflow works. BUT the run was served a cut-down subscription page (0 rows, no count line), did not abort, and delivered a report full of 'Not updated' (and its dataset reached the history branch; removed again the same hour). Fixed same day: `run.check_pages` now stops the run when the subscription page has no rows and no count line while the GMP page lists open Mainboard IPOs (130 tests). DECISION: do NOT go live on GitHub yet; Cloudflare can still serve GitHub cut-down pages, and one more clean real test is needed after the safeguard. The routine plus the 5:25 PM safety net stay the engine. (5) Next report to build: owner asked me to think; recommendation sent in chat (Week-Ahead application calendar first, monthly GMP Reality Check second), awaiting the owner's pick.

**6 Dec, later (user: 'if things are working correctly, send me only 1 copy everyday'):** built `--silent` and moved the backup to 5:25 PM IST with a health check on the routine (see CLAUDE.md). Trade-off to know: the backup no longer pre-checks the image height before the routine's copy goes out (the 10-row cap makes an overrun unlikely). Revisit when GitHub goes live.

**6 Dec (user: 'you decide' on pausing the backup; 'why is the time static'):** (1) header time now the real run time (see CLAUDE.md). (2) DECISION: the 5:05 PM backup STAYS ON until the GitHub go-live, because it is not only a backup: the daily run in THIS session saves the report history that trend lines, subscription changes, the GMP track record and the listing scorecards read back (the history branch shows only this session's saves, one commit a day; the routine's fresh container does not appear to save). Pausing it would degrade those. The routine did fire 5 Dec 11:42 UTC (72 s, SUCCEEDED, a plausible real run). Revisit at GitHub go-live (the workflow saves history itself). Option offered: make this session's copy silent (save data, no duplicate message).

**6 Dec (user: 'Yes, cap the image at 10 rows'):** done and merged. Open IPOs first, upcoming by nearest start date, the rest as one '+N more' line on the image (verified like every figure); caption lists all; 127 tests. The earlier 'structural fix' item below is now closed for rows (awaiting/recently-listed sections are still uncapped).

**3 Dec incident (same class):** 4 open + 7 upcoming = 1370px at tier 4 (limit 1350); added tier 5 (1255px) and a test. The 5:06 PM Telegram copy had gone out at 1370px. A structural fix (the image should never overrun, e.g. fold the lowest-GMP upcoming rows into a '+N more in the text' line) is on the list; ask the user before changing what the image shows.

**2 Dec incident:** the 5:06 PM backup image was 1441px tall (9 IPOs, 3 open), past the 4:5 limit; the layout only had four density tiers. Fixed same day with tier 4 (1240px) and a test; the 5:06 PM Telegram copy had already gone out at 1441px, later copies use the fix. Lesson: the 4:5 check is a preference order, not a hard stop, so busy days must be checked in the run log (`1080xNNNN`).

**2 Dec (user, after seeing both 1 Dec copies in the new format: the routine's 5:14 PM copy arrived in the new format too, routine days seen: 29 Nov, 1 Dec): 'ditch the text file'.** Daily Telegram is now image + two-line caption + short WhatsApp block only (124 tests). Backup stays ON until the user decides (asked 2 Dec).

**30 Nov polish pass (user: go ahead):** by hand using Impeccable's typeset/layout/distill vocabulary (README read, licence Apache-2.0, NOT installed: it writes `.impeccable/` files into the repo and runs via npx, not worth it for a fixed PNG). Changes: Data notes box got a small 'DATA NOTES' label and balanced wrapping; legend split into two deliberate lines (definitions / disclaimers) and enlarged one step; more room above the track-record header; footer text one step larger on the densest tier. No numbers or structure changed; image 1080x1262, 71 figures verified, 123 tests pass.

**30 Nov, later (user): brand = 'Inner Circle' for now, logo to come; add initial `_mj` (done, footer, orange after a hairline); drop the Allot date everywhere in the image, keep Listing only (done). User said the rest is good to go.**

**30 Nov decisions (user: retire the lengthy chat content = yes; watermark and extras = my call):** built and merged: (1) full report now one `.txt` document instead of chat blocks; image caption cut to two lines; short WhatsApp block still last; (2) upcoming rows in the image show Allot/List dates; (3) quiet brand signature (footer + faint ring in the band), wording `config.BRAND_NAME` = 'Inner Circle' is MY placeholder, ask the user for exact text/logo; (4) tests 123. Not built, on the list: a sentence on GMP overshoot in the Sunday wrap; a 'band awaited' label (blocked by the Not updated rule). Go-live on GitHub: user chose to WAIT (decide after Wed 2 Dec; also do one real test send from GitHub first).

**Re-armed 29 Nov (weekly wrap sent, Telegram delivered):** next weekly wrap Sun 6 Dec 11:40 UTC (`trig_01GCvZDPEjCKMoctZ2X2FCNy`). Listing scorecards at 14:00 UTC (7:30 PM IST): 3 Dec Foodlink (`trig_01KZfNmPnVbS7zMs5Y6h9Snz`), 8 Dec Matangi Rubber (`trig_01TbnQqh3niTETV1wQwgybHx`), 9 Dec Swara + Monomark (`trig_01L1sjQKZN5YYZPGRG2KJNRm`), 10 Dec Encube Ethicals (`trig_01FNjb8ndLW9ReNvK9mC5VyM`). Dates are IPOWatch's; NSE's date wins, so check at each wrap.

**Other open user questions:** (a) ~~did the short caption arrive and paste untrimmed~~ **CLOSED 29 Nov by the user** (the 29 Nov routine test-fire delivered all three messages; the user's WhatsApp screenshot showed the full report pasted as a caption, 2,203 characters over the 1,024 limit, which is why the short caption exists; they were given the 3-step use: share the image, paste the LAST short Telegram message as its caption, paste the long message as a normal chat message; the user closed the point); (b) the two-reports-a-day question above; (c) ~~closing-day update~~ answered yes 29 Nov (see above); (d) the narrow name-matching rule
for names IPOWatch splits across its two pages (SFC Environmental); (e) whether to resend the corrected BLS scorecard (recommended no).

**What went wrong lately (and the lessons):**
- 18 Nov: nine old listed SME cards on the open-IPO page leaked "could not confirm Mainboard vs SME" notes into the report; closed unknown-board rows are now silent (PR 71).
- 24 Nov: IPOWatch added a recently-listed table on the GMP page ("List Date", "Issue Price"); its rows were read as live IPOs; the announced-count check stopped the run; fixed, fixture pinned (PR 73).
- 25 Nov: the GMP table became paged (10 a page) and is served with only page 1; the reader now renders in a browser and clicks through every page (PR 74). Three "could not run"
  notices reached the user on 25 Nov and one on 24 Nov before the fixes; the user was told to ignore them.
- 27 Nov: the backup container was reset again (Python add-ons and `output/` gone); `python3 -m pip install -r requirements.txt` then the run restored 120 saved files from the `history` branch by itself.
  **The routine's and the backup's stored prompts say `pip install` and `~/Scratchpad`: use `python3 -m pip` and `/home/user/Scratchpad`.**
- Lesson, three times now: IPOWatch changes its pages with no notice; the count check and the layout canary catch it; fix the same day, pin the real page as a fixture, add a test, log it.
- Weekends: IPOWatch does not refresh subscription figures; the report says so ("Subscription figures are from <date>").

**Daily duties for whoever runs this:** fetch/pull main; curl-check; run; grep the log for `ABORTED`, `LAYOUT CHANGE`, `telegram ->`; compare a few figures with the snapshot; send files; paste the report;
flag only what is odd; never message the user about a GitHub dry-run FAIL; ask before changing schedules, delivery, published numbers or design. 118 tests pass (`python3 -m pytest tests -q`).

### 25 Nov 2026: the GMP table became paged and stopped the run again
IPOWatch tracked 11 IPOs, showing 10 a page; the reader saw 10 and the count check aborted (nothing wrong published, three 'could not run' notices were sent before the fix). Fixed by clicking through every page in the browser (PR 74). Lesson: two IPOWatch layout surprises in two days, both caught by the count check; keep it.

### 24 Nov 2026: new listed-IPOs table stopped the daily run once
The GMP page added a recently-listed table whose headings looked like an IPO list, so 10 listed companies were read as live IPOs; the announced-count check aborted the run (nothing wrong was published; the user got the 'could not run' notice, then the real report after the fix, same evening). Fixed and pinned (PR 73). Lesson: IPOWatch keeps adding tables; the count check is what catches it.

### 18 Nov 2026: first real open Mainboard card read correctly
Crystal Crop Protection opened; retail 1.26x and total 1.40x matched IPOWatch's card. The page now also lists 9 old listed SME cards (no GMP row); their 'could not confirm board' notes leaked into the report, fixed the same day (closed rows of unknown board stay silent). Telegram's copy of the 18 Nov report carried those 9 notes at the bottom; the chat copy was cleaned.

### 17 Nov 2026: short WhatsApp caption added
The user's WhatsApp trimmed the pasted report under the image (caption limit 1,024; report 1,589). Each daily send now ends with a third, short tap-to-copy message (under 1,000 characters, same figures). Live from the 17 Nov 5:05 PM report; check that it arrived. Full report unchanged.

### Latest (1 Nov 2026) - read before the older notes below, which are from 18 Oct

- **The 5:00 PM routine (`trig_01RLth6vAxrBZNfhHCXmWNDV`) delivered on its own for the first time since 11 Sep.** The user
  confirmed two Telegram messages on 1 Nov: 5:06 PM (the session backup) and 5:13 PM (the routine, which now fires about
  5:13 PM, not 5:00). So it is no longer "dead". **Done 1 Nov (user: "do it yourself"):** the 5:05 PM backup trigger is PAUSED (not deleted; re-enable with
  `update_trigger enabled=true`). The user compared the two 1 Nov messages: the routine's 5:13 PM report looked identical to the
  backup's, except it has no weekly wrap. So this session now only sends the **Sunday weekly wrap** and the **evening listing
  scorecards**, both as self-re-arming one-off reminders (`send_later`); the daily report comes from the routine alone.
  If a day's report does not arrive, run it by hand and consider re-enabling the backup. The routine had failed on several earlier
  days, so watch it for a week.
- **Live engine path changed:** the container was reset on 28 Oct; the session checkout is `/home/user/Scratchpad`, not
  `/root/Scratchpad` (see CLAUDE.md, "Container reset"). Saved reports from 15-27 Oct were lost and partly rebuilt.
- **GitHub dry-run check is weekly (Mondays), first PASS 26 Oct** (1 of 3). Renamed from "daily" on 1 Nov.
- **11 Nov 2026: reader rebuilt for IPOWatch's JavaScript pages** (rendered in the browser; new card reader; strict type check;
  count and both-empty cross-checks). Live test on 11 Nov: both lists empty, so the report says no Mainboard IPOs are open or upcoming.
  Details in CLAUDE.md. Not yet seen with a real Mainboard IPO: check the first live one. The GitHub dry-run streak restarts from 0.
  Daily alerts 8-10 Nov were this change; the 8 Nov weekly wrap carried a stale 1 Nov "coming up" list.
- **12 Nov 2026: saved reports now persist** (user: "go ahead"): runs restore from / save to the `history` branch automatically (`history.py`);
  27 files from 28 Oct - 12 Nov were saved. Also: the 5:00 PM routine was blocked by the permission checker again on 12 Nov, so the backup
  trigger was switched back on; a zero price band is now "Not updated"; first real Mainboard row of the new site seen (Crystal Crop Protection).
- **Open:** merge rule for names IPOWatch splits across its two pages (second case, "SFC Environmental", 27-29 Oct); user's yes needed.

---

## 0. Where we left off (18 Oct 2026) - read this first

**Live engine today:** the 5:05 PM backup trigger (`trig_01AnmiV5iED3Xe8jVFkVd7zD`) fires into the long-running
interactive session, which runs `python3 -m ipo_watch.run --outdir output` from `~/Scratchpad`
(= `/root/Scratchpad`), sends the PNG and .txt, pastes the report, and states the Telegram line.
**Capture the whole run log to a file** (`> /tmp/run.log`) - on 16 Oct the Telegram line was lost by piping to `tail`.
The 5:00 PM routine is still dead (classifier) and only the user can delete it in the Routines list.

**GitHub secrets: DONE 18 Oct** (Telegram send from GitHub proven; failure notice arrived). **Go-live is PAUSED**: IPOWatch returned 403 / a reduced page to GitHub's runners on 18 Oct (G24). Re-test with a dry run (`ipo-watch.yml`, `send_telegram` false) on later days; go live only after a dry run parses ~290 subscription rows and the GMP rows. **Waiting on the user:**
(2) their yes to the open proposals (G17 closed-awaiting-listing section; cash-for-lots, upgrade 4).
**Then:** dispatch the daily workflow once with `send_telegram` on, confirm arrival, add the cron lines
(daily `30 11 * * *`, midday `30 8 * * *`, watchdog `55 11 * * *`, listing `30 13 * * 1-5`, weekly `30 12 * * 0`, all UTC),
retire the 5:05 PM backup (classifier may block `update_trigger`), user deletes the 5:00 PM routine.

**Built 16-18 Oct (all merged to main):** Tonbo minimum-investment fix; Data note when a minimum is missing;
trend measured against the figure *we* published; then the decision aids (below).
**Also remember:** reminder `trig_01SNDhTcCYzauXQsXpk7aHax` fires 20 Oct 14:00 UTC to run the listing scorecard for
HD Fire Protect from the session (skip if the GitHub listing workflow is live). Seed the `history` branch with the
backfilled listing results after any merge that changes their format (see section 6b).

**Dry runs no longer e-mail "Run failed" (19 Oct):** the user saw GitHub failure e-mails for the test runs. The daily check now runs with `continue-on-error`, so a dry run never fails the job; **judge PASS/FAIL only from the log** (`parsed N subscription rows, M GMP rows` and `image data check passed`), not from the run conclusion. Real sends still fail loudly.

**Standing duties (the user asked on 19 Oct: do these without being reminded):**
1. **GitHub dry-run check, every day.** Trigger `trig_01P5bUqYnxfojzDfwuMvF7JZ` (12:15 UTC = 5:45 PM IST, fires into the long-running session) dispatches `ipo-watch.yml` with `send_telegram` false, reads the log and adds a line to the table below. PASS = succeeded, at least 100 subscription rows, at least 1 GMP row, image check passed. Say nothing to the user on a FAIL. **After three passes in a row, tell the user and ask for a yes** before going live (schedules, retiring the 5:05 PM backup). Never send a real run from this check.
2. **Sundays:** after the daily report, also run `python3 -m ipo_watch.run --mode weekly --outdir output > /tmp/weekly.log 2>&1` (the weekly wrap) until the GitHub weekly schedule is live; attach nothing, just confirm the Telegram line in the reply.
3. **20 Oct, 7:30 PM IST:** listing scorecard for HD Fire Protect (reminder `trig_01SNDhTcCYzauXQsXpk7aHax`).
4. Every daily run: save the whole log to a file, report the Telegram line, flag oddities in two or three lines.

### GitHub go-live test log (dry runs, nothing sent)

| Date | Result | Notes |
|---|---|---|
| 18 Oct | FAIL | 403 on the plain request; browser fallback got a reduced page (15 subscription rows, 0 GMP); run now aborts in that case |
| 19 Oct | FAIL | Reduced page again (15 subscription rows, 0 GMP rows); run aborted as designed. Pass streak: 0 |
| 20 Oct | FAIL - **root cause found** | The new log diagnostic showed IPOWatch's GMP page answered GitHub's runner with Cloudflare's "Just a moment... Performing security verification" bot check (0 tables); the subscription page came back cut down (15 rows). IPOWatch treats GitHub's datacenter addresses as bots. Getting past that would mean evading its security check, which we will not do. **Decision:** GitHub is not viable as the engine unless IPOWatch allows it; the session backup stays. Check cadence reduced to weekly (Mondays) |
| 26 Oct | **PASS (first ever)** | Run 7 on GitHub parsed 294 subscription rows and 12 GMP rows; the image check passed (51 figures verified). One IPO's trend page could not be read (Bombay Coated), a normal best-effort note. Pass streak: 1 of 3. Keep the weekly check; one pass does not show Cloudflare has stopped blocking GitHub (it blocked on 18-20 Oct) |
| 2 Nov | **PASS** | Run 8 on GitHub parsed 307 subscription rows and 14 GMP rows; image check passed (31 figures verified). Trend page for the one open IPO could not be read (best-effort note) and BLS's allotment/listing dates came back "Not updated" there. Pass streak: 2 of 3. Next check Mon 9 Nov; a third pass means asking the user about going live |
| 9 Nov | FAIL (not GitHub's fault) | Run 9 aborted: IPOWatch's subscription page returned no tables, the same JavaScript rebuild seen from the session on 8 Nov (see CLAUDE.md, "BIG CHANGE"). Pass streak reset to 0. The check is only meaningful again once the reader is rebuilt for the new pages |
| 16 Nov | **PASS** (new-layout test) | Run 10 on GitHub rendered both IPOWatch pages in Chromium with no 403 or bot check: 0 subscription rows (correct, no IPO open), 3 GMP rows matching the page's own count, 2 Mainboard upcoming published (Crystal Crop Protection, Mahanadi Coalfields), trend and key dates read for both, image check passed (22 figures verified). Same result as the session's own run. The old '100 or more subscription rows' test no longer applies since the page only lists open IPOs. Pass streak: 1 of 3 (restarted after the 9 Nov fail). Next check Mon 23 Nov; the open-card reader is still untested on GitHub until Crystal Crop opens 18 Nov |
| 23 Nov | **PASS** (new-layout test) | Run 11 on GitHub rendered both IPOWatch pages with no 403 or bot check and read exactly what the session's own run read: 10 subscription cards (1 open plus 9 old listed SME cards), 9 GMP rows, 1 open and 4 upcoming Mainboard IPOs published, trend and key dates read for all 5, image check passed (52 figures verified). Nothing sent. Pass streak: 2 of 3. Next check Mon 30 Nov; a third pass means asking the user about going live |
| 30 Nov | **PASS** (new-layout test) | Run 12 on GitHub rendered both IPOWatch pages with no 403 or bot check and read exactly what the session's own 5:06 PM run read: 10 subscription cards, 12 GMP rows (counts matched the pages' own, so the count check passed), 1 open and 6 upcoming Mainboard IPOs published, image check passed (66 figures verified). Nothing sent (Telegram not configured on a dry run). Pass streak: **3 of 3**. User asked to decide on going live: do NOT change any schedule or delivery until they say an explicit yes. |

**How the user likes to work:** not a programmer; wants plain language ("explain like a 10th standard student");
decide technical things myself; ask before changing published numbers, design, schedule or delivery; wants
UI/UX and user empathy to drive choices; never investment advice.

---

## 1. What "world class" means here (the bar we measure against)

| Quality | The standard | Where we are |
|---|---|---|
| **Accurate** | Every number traces to the source page; nothing guessed; the image provably equals the data | Met. GMP % is computed by us; the image is read back and checked; 55 rule tests |
| **On time** | The report lands in Telegram by about 5:10 PM IST every day | Met since 16 Sep, but only via the 5:05 PM backup (see gap G5) |
| **Never silent** | A broken day is announced, never mistaken for a quiet one | Half met: failure notices built 15 Oct; the "nothing arrived" alarm is built but not switched on |
| **Hands-off** | Runs with no person and no Claude session | Not yet. **Proven on GitHub (15 Oct dry run succeeded)**; waiting for two secrets (A1) to send from there |
| **Useful at a glance** | Answers "is it moving, what do I need, when does it list" without opening a link | Mostly: trend, minimum investment and dates added 15 Oct. Listing outcomes still missing |
| **Reads well in WhatsApp** | Fits the chat thread, copies cleanly, forwards cleanly | Built (4:5 fit, tap-to-copy, WhatsApp bold). Not yet confirmed on your phone (A4) |
| **Learns** | Tracks how reliable GMP turned out to be against the real listing | Started 18 Oct: one-line GMP track record (last 25 listings) in text and image. Only 10 listings have a GMP on record so far; it sharpens with every listing |

## 2. Achievements

| Date | What |
|---|---|
| 29 Aug 2026 | Pipeline live: reads IPOWatch, verifies, builds image + text, strict accuracy rules |
| 10-11 Sep | Moved to 5 PM; Telegram delivery confirmed end to end |
| 15 Sep | Backup trigger created to get around the permission block on the 5 PM routine |
| 25 Sep - 5 Oct | Kept working through **five** IPOWatch layout changes (timestamp column removed, a name mismatch, an SME leak in the conflicts note, then three name-format changes in three days) |
| 12 Oct | Audited the two routines; confirmed the 5 PM one is still blocked and cannot be paused from inside a session |
| 14 Oct | Fixed the wrong "8:00 PM" label; new look in the Loop / Inner Circle style; WhatsApp bold; tap-to-copy block |
| 15 Oct | **GMP trend with sparkline**, minimum investment, allotment + listing dates, image held to 4:5, Telegram failure notices, closing-day midday update, GitHub runner + watchdog (staged and **proven by a dry run**), history branch, compressed + more patient fetching. Tests 20 -> 56 |
| 15 Oct (later) | **Listing-day scorecard** built and replayed on real NSE data (21 past listings matched, e.g. Nityas Gems listed +6.67% vs GMP 4.00%; Vishal Nirmiti -2.27% vs +9.09%). Compact photo caption. Tests 56 -> 68 |
| 15 Oct (late) | Listing scorecard also **proven on GitHub's runner** (replayed 8 Oct, same result) |
| 15 Oct (night) | Listing results now also in the **daily image** (slim strip: listing gain, day 1, GMP said; 3 rows down to 1 as space allows). High GMP flag raised to above 25%. Tests -> 72 |
| since 16 Sep | Daily report delivered every day through the backup (about 30 days) |
| 16 Oct | Found why Tonbo had no minimum investment (its detail page has a different web address; our guess redirected to the GMP page). Fixed by following the page's own "IPO Details" button. A missing minimum now also shows under Data notes |
| 18 Oct | **Trend baseline fixed:** IPOWatch revised its own 17 Oct figures after we published, so "vs yesterday" showed "no change" while the GMP had moved. The trend now compares against the figure we published |
| 18 Oct | **Decision aids built (user said "all"):** "Closes today / tomorrow / N days left" tag, a counts-only "at a glance" line, subscription change since our previous update, a one-line GMP track record over the last 25 listings, and a Sunday weekly wrap. Backfill saved 21 past listings (10 with a GMP on record). Tests 75 -> 82 |

## 3. Gaps and misses (honest list, including mine)

| # | What | Why it matters | Status |
|---|---|---|---|
| G1 | The "8:00 PM" label stayed wrong for **5 weeks** (10 Sep to 14 Oct) | Nobody looked at the finished image after the schedule changed. You caught it, not a check | Fixed. Lesson: after any schedule or config change, look at the real output and search for the old value |
| G2 | The subscription time (`17:41`) was labelled as *today* even when it was yesterday's | A stale figure looked fresh. Present since launch | Fixed 15 Oct |
| G3 | The page fetch had **no retry** | One dropped connection = no report that day. Present since launch | Fixed 15 Oct (4 tries, waits of 5/15/30 s) |
| G4 | The 5 PM routine has been failing **silently since 9 Sep**, and the platform still shows "succeeded" | Five weeks of a broken job that looked healthy | Understood and documented. Cannot be paused from a session (A3) |
| G5 | **Single point of failure:** the daily report only exists because *this* session stays alive | If the session is archived or reset, reports stop with no warning | Fix staged: the GitHub runner (A1-A3) |
| G6 | No alarm if a day is missed | You found out by checking, not by being told | Built 15 Oct (watchdog), not yet switched on |
| G7 | IPOWatch changed its layout 5 times in 2 weeks; our only defence is "abort if nothing parses" | A subtle change (like the name suffixes) can degrade quality without aborting | Open: layout canary (I4) |
| G8 | No archive of past reports outside a container | History disappears if the container does | **Built 15 Oct:** `history` branch seeded with 28 Sep - 14 Oct, filled by each real GitHub run |
| G9 | `README.md` and `install_schedule.sh` still describe the old 8 PM setup; `CLAUDE.md` still says "20 tests" | Misleading to a newcomer | Open (A9) |
| G10 | The 12 Oct complaint "not working for many days" was never root-caused (the test message arrived; likely phone notifications) | Could recur | Open: the watchdog + failure notices would make it provable |
| G11 | Nothing checks the image *layout* (overflow, clipping); tests only check the figures | A cosmetic regression could ship unseen | Open: visual regression test (I6) |
| G12 | Tap-to-copy and the WhatsApp crop are untested on a real phone (I cannot test inside WhatsApp) | Might not behave as designed | Needs you (A4) |
| G13 | I sent 100+ requests to IPOWatch in one hour while testing, and IPOWatch was slow or timing out for both the sandbox and GitHub that afternoon | Partly my doing, partly the site. Nightly load is only 18 requests | Mitigated: gzip, longer waits, retries, own-history fallback. Test with saved pages |
| G14 | I suggested a **Telegram channel** for your WhatsApp contacts. That was weak: they can only follow it if they use Telegram | Misleading idea | Withdrawn unless your audience uses Telegram (A8) |
| G15 | The trend compares against IPOWatch's own daily record; our own previous report can differ (Jio: 200 vs 220) | Two honest baselines | Needs your preference (A5) |
| G17 | ~~**Closed IPOs disappear~~ (**closed 18 Oct: section built, only for GMP above 25%**) **Closed IPOs disappear between close and listing.** HD Fire Protect closed 15 Oct and lists 20 Oct, but is in no report in between, although allotment and listing are what an applicant cares about then | An applicant loses the very dates they need most | **Proposal to the user:** a small "Closed - awaiting allotment / listing" section (dates only, no subscription). Needs their yes: it changes the published-IPO rule |
| G18 | On 16 Oct Tonbo's minimum investment was missing and nothing said so | A silent gap | Fixed 16 Oct; now a Data note appears |
| G19 | The "vs yesterday" trend used IPOWatch's *revised* row, not what we published (Sahajanand showed no change on a Rs 20 fall) | Misleading trend | Fixed 18 Oct (supersedes G15 and A5) |
| G20 | IPOWatch does not refresh subscription on weekends, so Sat/Sun reports repeat Friday's multiples | Looks fresh, is not | Now visible: the new subscription-change tag reads "no change"; the stamp is in the footer |
| G21 | I lost the Telegram result line on 16 Oct by piping the run log through `tail` | Could not confirm delivery to the user | Process fix: always save the whole log to a file |
| G22 | GMP track record rests on only 10 listings with a GMP on record (our reports began 28 Sep) | Small sample | Text states the real count; shown only from 5 upward; grows daily |
| G32 | IPOWatch gave HD Fire Protect a listing date a day early (20 Oct; NSE: 21 Oct). The awaiting row would have vanished a day before the listing and the scorecard run missed | A wrong date in a published report, on the IPO the user cares most about | Fixed 21 Oct: NSE's date overrules IPOWatch's, with a Data note when they differ. Scorecard re-scheduled for the evening of 21 Oct |
| G31 | **HD Fire Protect's listing scorecard was at risk:** NSE's list of securities lacked it on listing morning (latest entry 14 Oct), and listing mode would have said "nothing lists today" | The very IPO the user cares most about | Fixed 20 Oct: trusts IPOWatch's listing date, keeps polling, sends a "not out yet" note, replay next day |
| G30 | Reports on weekends repeated Friday's figures with only a small footer stamp | Stale numbers looked fresh | Fixed 20 Oct: "⏳ figures are from <date>" line and an amber stamp in the image |
| G29 | No early warning when IPOWatch changes its layout (5+ changes in 3 weeks; 19 Oct nearly cost a report) | Silent degradation | Built 20 Oct: layout canary (operator-only `LAYOUT CHANGE` log lines); closes backlog I4 |
| G28 | The 19 Oct image came out 1433px tall (over 4:5): 7 IPOs + awaiting + track record exceeded the densest tier | WhatsApp crops very tall images | Fixed 19 Oct: a fourth density tier; test added; corrected image re-sent |
| G27 | **19 Oct 5:05 PM run aborted: IPOWatch changed the subscription header "IPO" to "1"** (0 rows parsed; failure notice reached Telegram; the abort rule worked as designed) | A silent layout change nearly cost the day | Fixed same hour (parser treats a numeric/blank first header as the name column) and the report re-run; layout canary (I4) would catch this earlier |
| G26 | **Second feedback round, 18 Oct (late), all four built:** High GMP flag back to the exact value (25.4% is flagged); subscription change only when meaningful (0.1x and 5%), for Retail **and** Total, compact in the image; track-record fourth tile rewritten as plain "GMP accuracy: 5 of 10 within 10 pts"; issue price added to the awaiting-listing section | Plain words and less noise | Done; retested live |
| G25 | **User feedback 18 Oct (evening), all five built:** whole-number GMP %, distinct urgency tags only for today/tomorrow, weekend carry-forward of the last move, GMP track record as a 25-listing scoreboard, "Closed - awaiting listing" for GMP above 25% (closes G17) | The report was cluttered where it should be calm | Done 18 Oct; retested live the same evening |
| G24 | **First real GitHub send (18 Oct) failed: IPOWatch answered GitHub's runner with HTTP 403.** The failure notice reached Telegram (so the secrets work). After the browser fallback the page loaded but was a reduced one (15 subscription rows instead of ~290, no GMP rows), and the run still produced a report full of "Not updated" | GitHub cannot be the main engine while IPOWatch treats its runners as bots; and a half-empty report must never be sent | Run now aborts unless **both** pages parse (fix 18 Oct). Browser fallback kept. Retry GitHub dry runs in a day or two; if still blocked, the session backup stays the engine (go-live paused) |
| G23 | The photo caption does not travel to WhatsApp (tested by the user 15 Oct) | Image and text stay two steps | Answered A4. Options in 5b; caption kept simple |
| G16 | On 15 Oct IPOWatch's extra pages timed out, so the first GitHub dry run showed "GMP trend: Not updated" for most IPOs | The design degrades honestly, but a real send would look thin | Mitigations shipped (see G13); re-check on the next live run |

## 4. Open actions

| # | Action | Owner | Needs |
|---|---|---|---|
| A1 | Add two GitHub secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`): repo **Settings > Secrets and variables > Actions** | **You** | 3 minutes. I can walk you through it |
| A2 | Run the GitHub workflow once with Telegram on and confirm it arrives | Me + you | A1 |
| A3 | Go live: switch on the three schedules, retire the 5:05 PM backup, delete the dead 5:00 PM routine in the Routines list on claude.ai | Me (code) + **you** (the routine, I am blocked from it) | A2 and your yes |
| A4 | ~~Tell me~~ **Answered 15 Oct:** image shares straight to WhatsApp; the caption does not come along; text is copied separately. Original question: tell me how tonight's image looks in WhatsApp, whether tap-to-copy pastes with bold, **and whether the photo's caption comes along when you share the photo from Telegram to WhatsApp** (decides step 2 in section 5b) | **You** | Tonight's report. You said you'll share after the 5:05 PM run |
| A5 | ~~Pick the trend baseline~~ 15 Oct: IPOWatch's record; **changed 18 Oct (user: yes) to the figure we published the day before** | done | |
| A6 | ~~Where listing results come from~~ **Decided 15 Oct:** exchange data (NSE): issue price to first-day open, and separately first-day open to close. Built the same day | done | |
| A7 | ~~Second source~~ **Decided 15 Oct (my call, you said numbers need not match):** NSE's official data is the independent check for listing facts; no second GMP website, because GMP sites differ by nature and a cross-check would add noise, not safety | done | |
| A8 | Who receives the report (individuals or WhatsApp groups) and how many? Decides whether the WhatsApp Business route (5b, step 3) is worth it | **You** | One line |
| A9 | Refresh `README.md`, `install_schedule.sh`, the test count in `CLAUDE.md` | Me | Nothing |

## 5. Innovation and automation backlog

Ordered by value for effort. "Needs" says what blocks it.

### Reliability and automation
| # | Idea | Value | Needs |
|---|---|---|---|
| I1 | **GitHub runner as the real engine** (built, staged) | Removes the single point of failure; no Claude session needed | A1-A3 |
| I2 | **"Nothing arrived" watchdog** (built, staged) | A missed day announces itself | A1-A3 |
| I3 | **Midday closing-day update** (built, staged) | Catches the last-day subscription surge | A1-A3 |
| I4 | **Layout canary:** compare the page's column headings and structure to a pinned fingerprint every day and warn *before* a change degrades the report | Five layout changes in two weeks says this is the biggest accuracy risk | Me |
| I5 | **History branch** (done 15 Oct, seeded; written by the GitHub run once live) | Real history, trend fallback anywhere, feeds I7 and I8 | A1-A3 to start filling |
| I6 | **Visual regression test:** render fixtures and compare pixels | Stops silent layout breakage | Me |
| I7 | **Delivery health line** ("30 of 30 days delivered, median 5:06 PM") in a weekly note | Proof of reliability | I5 |

### More useful content
| # | Idea | Value | Needs |
|---|---|---|---|
| I8 | **Listing-day scorecard** (done 15 Oct, matched 21 past listings): issue price to first-day open, first-day open to close, next to the GMP we last reported and the gap in points. Evening card + text; the daily report shows the last 3 days. Next: a running GMP accuracy score (I8b) | The most differentiating idea here | Evening schedule needs A1-A3 |
| I9 | **Date reminders.** Done 18 Oct for the closing day ("Closes today / tomorrow / N days left" in text and image). Still open: "allotment tomorrow", "lists tomorrow" | Small, high value | Me |
| I10 | **Weekly Sunday summary:** built 18 Oct (`--mode weekly`, workflow `ipo-watch-weekly.yml`, manual-only). Lists the week's listings vs GMP and what is coming up | Useful recap | Schedule needs A1-A3 |
| I11 | **Subscription momentum** (day-by-day retail multiple, last-day surge) | Shows demand building, not just a number | I5 |
| I12 | **Big-move alert** (GMP jumps or falls sharply versus the morning) | Time-sensitive signal | Runner (I1) |

### Next-wave ideas (added 15 Oct, night)
| # | Idea | Value | Needs |
|---|---|---|---|
| I18 | **GMP accuracy scoreboard** in the scorecard and a weekly note: running average gap, how often GMP overstated, accuracy by GMP band. Backfill already possible (see section 5c) | Turns every listing into evidence about how far GMP can be trusted | Me; data exists |
| I19 | **Date reminder lines** in the daily report: "allotment tomorrow", "lists tomorrow" | Small and high value; dates already collected | Me |
| I20 | **GMP freshness stamp per IPO** ("GMP as of 12:10") from the IPO page's own update time | A stale number becomes visible instead of looking fresh | Me |
| I21 | **Big-move alert:** message only when a GMP moves sharply against the morning (checked every 30-60 min on open days) | Time-sensitive; silent otherwise | GitHub live (A1-A3) |
| I22 | **Subscription curve** per open IPO (day by day, last-day surge) from saved pages | Shows demand building, not just today's multiple | I5 (done) |
| I23 | **One-link status page** (Loop style): last delivery, GMP trend per IPO, accuracy scoreboard | One place to look, no scrolling Telegram | Your OK; reads the `history` branch |
| I24 | **Duplicate-aware backup:** the Claude-session backup first checks the `history` branch and skips if GitHub already delivered today | Lets both run safely during and after go-live; true standby | A1-A3 |
| I25 | Hindi (or other language) caption variant | Wider audience | Your audience |

### Delivery and design
| # | Idea | Value | Needs |
|---|---|---|---|
| I13 | One-IPO share cards (square, one IPO per image) | Easier to forward one IPO | Your wish |
| I14 | Hindi or other-language caption variant | Wider audience | Your audience (ask) |
| I15 | Second source used **only** to flag disagreement | Catches a bad IPOWatch figure | A7 |
| I16 | Telegram channel | Only for recipients who use Telegram (see 5b) | A8 |
| I17 | WhatsApp Business Cloud API (about Rs 60 a year for one message a day; more per recipient) | The only compliant way to post to WhatsApp automatically, to **individual opted-in numbers** (not groups) | Previously declined; see 5b step 3 |

### 5d. UI / UX and user-empathy backlog (added 18 Oct)

Guiding question for every item: *what does the person need in the first ten seconds, on a phone, possibly in a hurry?*

| # | Idea | Why it helps the reader | Status |
|---|---|---|---|
| U1 | Closing tag on each open IPO and a counts-only glance line | Answers "what needs me today?" without reading dates | **Done 18 Oct** |
| U2 | Subscription change since the last update | Shows demand moving, not just a number | **Done 18 Oct** |
| U3 | GMP track record sentence | Keeps the reader's trust calibrated: GMP is a rumour, not a promise | **Done 18 Oct** |
| U4 | "Closed - awaiting allotment/listing" section (G17) | The applicant's next dates never vanish | Proposed, needs yes |
| U5 | Cash needed for 1 / 2 / 3 lots | Answers "how much do I put in?" | Proposed (upgrade 4), not requested |
| U6 | "Allotment tomorrow" and "Lists tomorrow" tags | Same logic as the closing tag, for the later dates | Proposed (I9) |
| U7 | One-IPO share cards | Easy to forward just one IPO | Backlog (I13) |
| U8 | Hindi or other-language caption | Wider audience | Backlog (A8) |
| U9 | Quiet-day wording: on weekends say plainly "IPOWatch has not refreshed since Friday" | Honest about stale numbers | Idea; the footer stamp covers it today |
| U10 | Accessibility check of the image (contrast, minimum text size on a phone) | Readable in sunlight and for older eyes | Backlog |

### 5c. Evidence so far: how far GMP missed (15 Oct, from NSE vs our saved reports)

Small samples; read as direction, not proof. Not investment advice.

- **21 listings matched** (28 Sep - 14 Oct): average listing gain +15.4%, median +4.7%;
  14 listed above issue, 3 flat, 4 below. Open-to-close on day 1: average -0.4%,
  closed lower than it opened in 11 of 21.
- **10 of them have a GMP on record:** GMP said +15.2% on average, actual +15.1%,
  but the *average miss per IPO was 13.1 points* and GMP overstated in 6 of 10.
  GMP above 25% (2 IPOs): said +33.8%, actual +63.6%. GMP of 25% or less (8): said
  +10.6%, actual +3.0%, 5 of 8 listed above issue.
- Biggest misses: Orient Cables (+38.97 pts), Moneyview (+20.58), Acevector
  (-17.75), German Green Steel (-15.83).

### 5b. Getting it into WhatsApp with less effort (smart options, in order)

WhatsApp cannot be automated for groups, so the aim is fewer taps for you and
nothing lost on the way:

1. **Done 15 Oct: a compact summary now rides on the photo as its caption.**
   If Telegram carries the caption across when you share the photo to WhatsApp
   (I could not verify this from here and it may differ by phone; please test, A4), one long-press -> Share ->
   WhatsApp sends the image **and** the summary together.
   **Tested 15 Oct by the user: the image shares straight to WhatsApp, the caption
   does NOT travel; the text has to be copied separately (A4 answered).** So step 2
   below is the live question.
2. **The caption does not travel:** a small share page (the Web Share button
   sends image + text together to WhatsApp in one tap), linked from the Telegram
   message. It needs a public GitHub Pages page (your OK, and one setting
   click from you). The page would hold only the day's public IPO figures.
3. **Only if you want zero taps to a fixed list of people:** the WhatsApp
   Business Cloud API. Individuals who have opted in, not groups; roughly
   Rs 0.12-0.15 per message plus tax, a business phone number, Meta verification
   and approved templates. Real effort, so only if the audience justifies it.
4. A Telegram channel only helps recipients who already use Telegram.

## 6. Decisions log

| Date | Decision |
|---|---|
| 29 Aug | Direct WhatsApp delivery declined (terms, ban risk). Telegram chosen |
| 10 Sep | Daily time moved to 5:00 PM IST |
| 15 Sep | Backup trigger bound to an existing session accepted |
| Standing | Only Mainboard, Open/Upcoming; SME excluded; QIB/NII never shown; GMP % computed by us; "Not updated" / "Not verified" wording; never guess a number |
| 14 Oct | Creative follows the Loop / Inner Circle house style; text uses WhatsApp bold; report in a tap-to-copy block |
| 15 Oct | "Take up all proposed changes"; GMP trend and direction is a priority. Image held to 4:5 (my call; one constant to change) |
| 15 Oct | Listing results appear in the same daily creative as a slim strip (your yes to my suggestion); on a very full day it shrinks to one row, and to text only if even that cannot fit 4:5 |
| 15 Oct | **High GMP flag raised from above 10% to above 25%** (your suggestion; I agreed: with GMPs of 11-70% the old line flagged every IPO). Rule printed in the legend |
| 15 Oct | Trend baseline stays IPOWatch's daily record. Listing results come from NSE: issue to first-day open, and open to close separately. No second GMP website (numbers need not match); NSE is the independent check. **Scope change:** listing results are now published (the old rule was open/upcoming only) |

| 18 Oct | Trend baseline = the GMP **we published** the day before (your yes). Decision aids 1, 2, 3, 5, 6 approved ("all"); track record uses the **last 25 listings**; upgrade 4 (cash for 1-3 lots) not requested, left open |
| 20 Oct | User delegated ("you decide and execute"). Built: plain caption, stale-data cue, layout canary, listing robustness. Declined for now with reasons: share page / Business API (audience unknown), cash-for-lots (minimum already shown), allotment/listing tags (user limited urgency tags to closing days), removing the KPI strip (signed-off design) |
| 18 Oct (late) | Second feedback round adopted: exact-value High GMP flag; subscription move shown only if at least 0.1x and 5% (both Retail and Total); "GMP accuracy" tile = listings within 10 points of GMP; issue price in the awaiting section |
| 18 Oct (evening) | User feedback, all adopted: GMP % shown whole from 10% up; urgency tags only for today and tomorrow in a distinct amber pill; weekend shows the last real move; track record = 25-listing scoreboard; "Closed - awaiting listing" section **only for GMP above 25%** (rule exception) |

## 6b. Scheduled follow-ups (so nothing depends on memory)

| When | What | Notes |
|---|---|---|
| Sundays | Weekly wrap from the session (`python3 -m ipo_watch.run --mode weekly --outdir output`) until the GitHub schedule is live | First edition 18 Oct. Needs the listing results on record: run `--mode backfill --outdir output` once after a fresh checkout, and keep the `history` branch copy updated |
| 21 Oct 2026, 7:30 PM IST | Listing scorecard for **HD Fire Protect (NSE lists it on 21 Oct, not 20)**: `python3 -m ipo_watch.run --mode listing --outdir output`; replay next day with `--date 2026-10-21` if NSE data is late | Added 21 Oct |
| 21 Oct 2026, ~1:51 PM IST | Catch-up check: if HD Fire Protect's scorecard was not sent on 20 Oct, replay it with `--mode listing --date 2026-10-20` (reminder `trig_01GsbsPyVuX4n4NvXoe1bnPy`); also grep the daily log for `LAYOUT CHANGE` | Added 20 Oct |
| 20 Oct 2026, 7:30 PM IST | Run the listing scorecard from the Claude session for **HD Fire Protect** (first real listing under the new feature) | Reminder `trig_01SNDhTcCYzauXQsXpk7aHax`. If the GitHub listing workflow is live by then, skip it and delete the reminder (avoids a duplicate message) |
| 7 Dec | **FAIL** (cut-down subscription page) | Run on GitHub (dry run, nothing sent) read 0 subscription rows against 20 GMP rows, while the session's own run on the same day read 10 subscription cards and 5 open Mainboard IPOs. The layout canary flagged the subscription page ('heading row no longer seen'); the report came out with Retail/Total 'Not updated' for every open IPO, although the image check passed (102 figures). So GitHub was again served a cut-down subscription page, and the 6 Dec guard did not stop it (the page evidently still announced a count, so the no-count rule did not fire). Nothing was sent. Pass streak: 0. **Do not go live.** Possible follow-up (not built; changes what we publish, ask first): stop the run whenever the GMP page lists open Mainboard IPOs but the subscription page yields no rows, whatever it announces |
| 14 Dec | **PASS** (new-layout test) | Run on GitHub (dry run, nothing sent) rendered both IPOWatch pages with no 403, bot check or cut-down page and read exactly what the session's own 5:25 PM run read: 10 subscription rows, 20 GMP rows (counts matched the pages' own), 4 open and 6 upcoming Mainboard IPOs, trend read for 9 of 10 and key dates for all 10, image check passed (110 figures verified, 1080x1232, identical to the session's). No layout-change notes. Pass streak: **1 of 3** (restarted after the 7 Dec fail). Next check Mon 21 Dec; do NOT go live without three passes and the owner's explicit yes |
| 21 Dec | **PASS** (new-layout test) | Run on GitHub (dry run, nothing sent) rendered both IPOWatch pages with no 403, bot check or cut-down page and read exactly what the session's own 5:25 PM run read: 10 subscription rows, 20 GMP rows, 6 open and 4 upcoming Mainboard IPOs, key dates for all 10, image check passed (118 figures verified, 1080x1205, identical to the session's). Note: IPOWatch's GMP column has been missing since 18 Dec, so a pass here says GitHub can read the pages, not that GMP exists. Pass streak: **2 of 3**. Next check Mon 28 Dec; a third pass means asking the owner about going live (explicit yes needed; GMP availability should be part of that conversation) |
| 28 Dec | **PASS** | Run 17 on GitHub (dry run, nothing sent) read 10 subscription rows and 110 IPOGyan rows (first run on the IPOGyan reader, so GitHub can reach ipogyan.in), 3 open Mainboard IPOs, GMP for 3/3, image check passed (50 figures, 1080x1276), the same as the session's own 5:26 PM run. No 403 and no layout-change note. Pass streak: **3 of 3**. Owner to be asked about going live (explicit yes needed). Before any switch: the 5:00 PM routine now delivers, so it must be turned off to avoid two copies; there is no GitHub workflow for the Sunday Week-Ahead card; GitHub's timer can start late |

## 7. Platform facts worth remembering

- The cloud permission classifier blocks the unattended 5 PM routine, and blocks me from pausing it. Only you can, in the Routines list. Details: `CLAUDE.md`, cause 6 and 8.
- "Succeeded" on a routine means the session did not crash, not that anything was delivered.
- IPOWatch changes layout without notice. The parser matches by heading text, never position.
- Heavy testing from the sandbox gets throttled by IPOWatch. Test with saved pages.
