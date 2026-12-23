# Daily Mainboard IPO Watch: the build story

*Written 6 Dec 2026, in plain language. This is the achievements page for the project: what we built, why,
what broke along the way, what we learned, and where it can go next. The living plan is `ROADMAP.md`; the
rules and technical history are in `CLAUDE.md`. This page is the one to show people.*

---

## The one-minute version

Every day at about 5 PM India time, a small robot reads the IPO market, checks every number, draws a clean
one-page picture of it, and delivers it to the owner's phone, ready to share on WhatsApp. It never guesses.
If it cannot be sure of a number, it says "Not updated" or "Not verified" instead. If the source website
changes shape overnight, the robot notices, stops, and says so, rather than publishing something wrong.

It has run since **29 Aug 2026**, has survived about a dozen unannounced changes to its source website,
and grew from a text report into a small product: image, trend lines, closing-day alerts, listing-day
scorecards, a Sunday wrap, and a running scoreboard of how reliable grey-market premiums (GMP) have been.

**By the numbers (as of 6 Dec 2026)**

| | |
|---|---|
| Live since | 29 Aug 2026 (14 weeks) |
| Daily reports delivered | every day since mid-September |
| Source-website changes survived | about a dozen, each fixed the same day; no wrong figure published that we know of |
| Changes shipped and merged | about 90, each tested before it went live |
| Automatic checks (tests) | 129, covering the rules the owner set |
| Code | about 4,900 lines of application code, about 1,700 lines of tests, 16 modules |
| Figures checked on every image | 70 to 125 a day, each read back from the finished picture and compared to the data |
| Listings scored against reality | 25 (the scoreboard window), more every week |
| Ways it can reach the owner | Telegram (live), Claude chat (backup), GitHub (built, proven in 3 dry runs, waiting on a decision) |

---

## 1. What we built

Think of it as a newsroom of one, working a fixed shift:

1. **The reader.** Opens the IPO website like a person would, reads two pages (subscription and grey-market
   premium), then follows each IPO's own page for the extra facts. When the site became a JavaScript app,
   the reader learned to use a real browser. When one table became several pages, it learned to click through.
2. **The checker.** Two pages must agree before anything is published. The site announces "N IPOs tracked"
   and the robot counts the rows it read; if the numbers differ, the day is stopped. Only Mainboard IPOs that
   are open or upcoming are shown. SME issues and the big-investor columns (QIB, NII) are never shown.
3. **The calculator.** GMP % is always worked out by us (GMP divided by the upper price band), never copied
   from the website. The "vs yesterday" trend compares against what we ourselves published.
4. **The designer.** One tall picture in the owner's own house style (dark, orange band, clean figures),
   held to a 4:5 shape so WhatsApp does not crop it. Every figure on it carries a tag.
5. **The proofreader.** After drawing, the robot opens its own picture, reads every tagged figure back out,
   and compares it to the data. A single mismatch stops the run. This check is never loosened.
6. **The messenger.** Sends the picture to the owner's Telegram with a two-line summary, then a short
   copy-ready block for the WhatsApp caption. One tap shares the image to WhatsApp, one paste adds the caption.
7. **The historian.** Saves each day's verified figures, so tomorrow's report can say what changed, and so
   scorecards can be built from our own record.

**The family of reports**

| Report | When | What it does |
|---|---|---|
| Daily IPO Watch | about 5 PM IST | Open and upcoming IPOs, subscription, GMP, trend, dates, ranking, track record |
| Closing-day update | 2:00 PM on an IPO's last day | Short text: subscription and GMP at the busiest moment |
| Listing-day scorecard | evening of a listing | What the IPO actually did (issue to open, open to close) beside what GMP had said |
| Sunday wrap | Sunday evening | The week's listings versus our GMP, what is coming, the scoreboard |
| Week-Ahead card (6 Dec) | Sunday evening | A day-by-day calendar for the next 7 days: opens, last day to apply, allotment, listing, with price band and minimum amount |
| Failure notice | only when needed | "Could not run today, nothing was guessed" |

---

## 2. Why we built it

- The owner shares a clear daily IPO update on WhatsApp with a small trading community, including the people
  through whom the owner applies for IPOs, so it has to be dependable and instantly understandable.
- (Original reason:) the owner shares a clear daily IPO update on WhatsApp. Doing that by hand means visiting a cluttered website
  on a phone, copying numbers, retyping, and hoping nothing is wrong or stale.
- Grey-market numbers are noisy and unofficial. A report that quietly mixes sources, rounds oddly, or
  repeats Friday's figures on a Sunday does harm. The goal was a report people can trust **because it is
  strict about what it does not know**.
- A good update should answer, at a glance: what is open, how is it moving, what do I need to put in, when
  does it list, and how reliable has this signal been in the past?

**The principles we held to the whole way**

1. Never guess a number. Failing closed is always correct.
2. Report numbers, never advice. No "buy", no ranking as recommendations.
3. Every figure traces to a source page, or to arithmetic we show.
4. Say what you do not know ("Not updated", "Not verified") in plain words.
5. Decide and explain in plain language; ask first for anything that changes the numbers, the design, the
   schedule or how it is delivered.

---

## 3. Problems it solved

| Problem | How it is solved now |
|---|---|
| Manual daily copying, error-prone and slow | Fully automatic, with a human only receiving and sharing |
| Websites change without warning | Header-based reading, a count check, a layout "canary", same-day fixes with a saved sample and a test each time |
| A wrong number is worse than no number | Fail closed; failure notices; "Not updated / Not verified" wording |
| Stale data looking fresh (weekends, yesterday's timestamp) | An explicit "figures are from <date>" line and an amber stamp |
| WhatsApp cuts long captions and crops tall images | A 4:5 picture, a short caption block under 1,000 characters, a 10-row cap on the image |
| "Is this GMP any good?" | A scoreboard of 25 real listings: how far GMP missed, how often it was too high |
| Needing a person at the keyboard | Scheduled routine, a session safety net, and a GitHub version proven in dry runs |
| One missed day going unnoticed | Watchdog, failure notices, a health check on the routine each evening |
| Duplicate messages | One Telegram copy a day; the safety net runs silently when the routine delivered |

---

## 4. Iterations and learnings

### How the product grew (from the owner's feedback)

- **29 Aug:** first live version: text report, strict rules.
- **Sep:** moved to 5 PM; Telegram chosen after WhatsApp automation was researched and declined (it breaks
  Meta's terms and risks the owner's number; the official route is paid and restrictive).
- **14 Oct:** the house style (Loop / Inner Circle), WhatsApp bold, tap-to-copy.
- **15 Oct:** trend with sparkline, minimum investment, key dates, closing-day update, the listing scorecard
  from NSE's own files, the first GitHub runner, the history branch. Tests 20 to 72 in one day.
- **18 Oct:** decision aids, the GMP scoreboard, the "closed, awaiting listing" section for strong GMPs, and
  three rounds of the owner's feedback: whole-number percentages, only-meaningful changes, plain wording.
- **20-21 Oct:** the layout canary, stale-data cue, NSE as the authority on listing dates.
- **Nov:** the site became a JavaScript app (8 Nov) and the reader was rebuilt for it; real Mainboard cards
  appeared and were read correctly; a listed-IPO table and then a paged table each stopped the run once and
  were fixed within the day; a short WhatsApp caption; closing-day updates switched on; 3 passing dry runs
  on GitHub.
- **30 Nov - 6 Dec:** leaner delivery (image plus short caption), listing dates on the image, a quiet brand
  signature, a polish pass, a 10-row cap so the picture can never overrun, the real run time shown instead
  of a fixed "5:00 PM", and one Telegram copy a day.

### What went wrong, and what it taught us

| What happened | The lesson |
|---|---|
| The wrong time label ("8:00 PM") stayed for five weeks after the schedule changed | After any change, **look at the real output** and search for the old value. A user caught it, not a check |
| A stamp like `17:41` was treated as "today" when it was yesterday's | Dates need a rule, not a guess; fixed with a test |
| One dropped connection once cost a whole day | Retries with patient waits; a fallback to our own history |
| The 5 PM routine failed silently for weeks while the platform said "succeeded" | **"Succeeded" is not "delivered."** Always report the delivery line, and keep a backup |
| The site changed its table about a dozen times (header names, name suffixes, a new column, paging, a second table) | Read by header text, never by position; count what you read against what the site says; keep real samples as fixtures |
| Two busy days produced a picture taller than 4:5 | Tests checked the numbers, not the shape. Fixed by a cap and by checking the picture's height in every log |
| I once sent 100+ requests to the site while testing | Test on saved pages; keep the live load small and polite |
| Early on I suggested a channel that would not reach WhatsApp contacts | Check the idea against how the audience actually uses their phones |
| A routine and a backup both sending meant two copies a day | Give each a clear role: one sender, one quiet safety net |
| The first GitHub send-out (6 Dec) delivered a report full of "Not updated", because GitHub was served a cut-down page and the checks let it through | A dry run passing three times is not proof. Do one real test before going live, and treat "page has no rows and no count line" as a stop sign. Fixed the same day, with a test |
| The first GitHub attempt was refused by the site's bot protection | We do not try to evade protection. We waited, then proved it works from a normal browser path |

---

## 5. Achievements

- A real product, live for 14 weeks, trusted daily, built by a non-programmer directing in plain language.
- **Provable accuracy:** every figure on the picture is read back and checked, on every run.
- **Resilience:** survived a full rebuild of the source website into a JavaScript app, plus about ten smaller
  surprises, each fixed the same day with a test so it cannot return.
- **Honesty built in:** a layout canary, count checks, failure notices and a never-guess rule.
- **A feedback loop that works:** the owner's reactions turned into shipped changes within hours, with the
  decision and the reason written down every time.
- **A track record, not just a report:** a running scoreboard of how GMP compared with reality. Across the
  21 listings that had a GMP on record (as of 5 Dec): GMP landed within 10 points of the real listing gain in
  14, the average miss was 9.7 points, and GMP was too high in 12. That is a genuine, original data set.
- **Three delivery paths** (Telegram, chat, GitHub) with a clear owner for each, and a health check.
- **Good habits:** about 100 merged changes, 131 tests, a plain-language guide, a living roadmap, an honest
  gaps list (including our own mistakes), and a decisions log.
- **One copy a day, by design (6 Dec):** a silent safety-net mode and a health check on the routine, so the owner gets a single report and the backup still keeps the memory.
- **Week-Ahead card (6 Dec):** a calendar of what to apply for, and when allotment and listing fall, built from already-verified data and checked figure by figure like the daily picture.
- **A busy-day rule that holds:** a 10-row cap, six density tiers and tests that keep every picture within WhatsApp's 4:5 shape.
- **A lesson turned into a guard (6 Dec):** the first real GitHub send got a cut-down page from the source site; we found it, removed the bad record, and now the run refuses to publish on that signal.
- **Design pass v2 (7 Dec, live):** calmer type, one compact context card and proper breathing room after the owner spotted a cramped block; every figure still verified, 131 tests green. The listing scorecard got the same treatment the same day (132 tests).
- **Brand and polish:** the owner's house style, a quiet signature, a polished, phone-first picture.

---

## 6. Innovation and automation potential

### What is reusable (the engine, not just the report)

The core pattern is a **verify-then-publish pipeline**: read a messy source, check it against itself, calculate
what must be calculated, draw it, read the drawing back, compare it with the data, and only then deliver.
That pattern fits many daily or weekly reports:

- other market snapshots (SME IPOs, buybacks, rights issues, results-season calendars, mutual-fund NAV moves)
- recurring one-page briefs for a team or a client list
- any report where "never publish a wrong number" matters more than speed

### Near-term ideas (small, high value)

| Idea | Why | Needs |
|---|---|---|
| GitHub go-live (hands-free, no session needed) | Removes the last single point of failure; saves history itself | The owner's yes; three dry runs have already passed |
| Silent-failure alarm that does not depend on a session | A missed day is announced to the owner automatically | Part of go-live |
| Cap or fold the other sections of the picture too | Keeps the picture inside 4:5 on any day | Small change |
| Weekly insight line from the scoreboard ("GMP was too high in N of this week's listings") | Turns the dataset into a regular finding | Enough listings per week |
| Visual regression test for the picture's layout | Catches cosmetic breakage that figure checks cannot | Small build |
| Logo in place of the ring mark | Branding | The owner's file |

### Bigger ideas (need a decision)

- **A shareable web page** of the daily report (read on any phone, nothing to forward).
- **WhatsApp Channels or Business** delivery, if the audience grows beyond personal sharing. Costs and rules
  are researched; the current route stays free and simple.
- **Self-repairing layout changes:** when the canary fires, the robot proposes the fix and a test for the
  owner's approval; today the fix is made by the operator within the day.
- **Plain-language explainers** for new readers (what is GMP, what does "retail 80x" mean), kept as a
  separate educational layer, never as advice.
- **A longer scoreboard** with more listings and a comparison by size or subscription band.

### Where automation already pays

- No daily typing, copying or checking by the owner.
- Scheduled closing-day and listing-day reports run from reminders.
- Records are saved automatically and restored after a machine reset.
- Every layout surprise leaves behind a sample, a test and a note.

---

## 7. How to describe it (use as needed)

**One line:** "A self-checking daily IPO report that reads the market, proves every number, and lands on my
phone ready to share, built and run by an AI team under my direction."

**Short blurb:** "Daily Mainboard IPO Watch reads the IPO market each afternoon, computes its own grey-market
percentages, draws a phone-first picture in my house style, checks every figure on that picture against the
data, and delivers it to Telegram for WhatsApp sharing. It adds closing-day alerts, listing-day scorecards
and a weekly wrap, and keeps a running scoreboard of how GMP compared with real listings. It has survived
about a dozen source-site changes without publishing a wrong figure that we know of."

*Reports show numbers, never investment advice.*
- **11 Dec 2026: caught a column swap before it could matter.** IPOWatch replaced the GMP table's `% CHANGE` with `Unlisted Price` (its own estimated gain). The layout canary flagged it the same hour, the published numbers were unaffected, and the column is now permanently banned from being read (test added).
- **17 Dec 2026: read GMP from a changed page within hours.** IPOWatch took the GMP column out of its main table and kept the figure only in a card list. The checks showed the gap the same evening (a full report of "Not updated"), the reader was taught the cards with a price-band cross-check, and a corrected report went out before the evening scorecards needed it.
- **18 Dec 2026: caught a missed listing the same evening.** NSE listed Oravel Stays under a slightly different name than IPOWatch's "Oravel Stays (Oyo)"; the scorecard run only found one of the two listings. Spotted by comparing NSE's own list with the run's result, fixed in the name matching (brackets ignored as a second try, ambiguity still skipped), and the missing scorecard went out within the hour.
- **23 Dec 2026: GMP restored within hours of the source disappearing.** IPOWatch removed GMP after a SEBI advisory. Seven other sites were checked for terms and freshness, the one that permits light reading was wired in, and every figure now carries its date and a plain disclaimer.
