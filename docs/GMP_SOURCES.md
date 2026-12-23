# Where the GMP comes from (owner's decision, 23 Dec 2026)

IPOWatch removed its GMP page (18-22 Dec) after SEBI's GMP advisories of 23 Nov and 16 Dec 2026 (as reported in
news coverage; the SEBI text itself was not opened). The owner asked, speaking personally, to keep reporting GMP
from whatever source works, to track the sources, and to carry a clear disclaimer. SEBI's advisory is addressed to
market infrastructure institutions, registered intermediaries and regulated entities; the owner was told once that
those rules can still reach someone who works for a registered firm.

**In use: https://ipogyan.in/** (home page table). Terms (2 Sep 2026) forbid only scraping that puts "undue load"
on the site; we read it once per run. GMP there is "entered manually by our team", so every figure carries its own
"updated on" date; older than 3 days is not shown. IPOWatch is still read for Retail / Total subscription and its
"Upcoming IPOs" strip.

## Sites checked on 23 Dec 2026

| Site | GMP shown | Used? | Why |
|---|---|---|---|
| ipogyan.in | yes | **yes** | terms allow light reading; no AI-crawler block |
| ipotrack.in | yes, freshest | no | terms ban bots and scrapers without written consent |
| ipomarket.in | yes | no | terms ban scraping without written permission |
| ipomaster.net | yes | no | terms ban copying or republishing without written consent |
| ipo-gmp.in | yes | no | robots.txt blocks Claude and other AI readers |
| investorgain.com | column removed | no | no GMP |
| chittorgarh.com | none on the IPO page | no | no GMP |
| IPOWatch | removed | subscription only | page now redirects to home |

The sources disagreed by a lot that morning (Krishna Buildspace Rs0 to Rs10; Sagar Defence Rs0.50 to Rs4), so treat
any single GMP as rough. A second source needs written permission from its owner (ipotrack.in or ipomarket.in).

## Rules

- Never rename GMP (for example to "unlisted price") to get round the advisory.
- Never read a site whose terms or robots.txt forbid it, and never work around a block or bot check.
- The daily figures are kept in the `history` branch datasets (`gmp`, `gmp_as_of`, `gmp_source`). Trends compare
  only figures from the same source.
- If IPOGyan's table headings or type badges change, the run stops rather than guess (`ipo_watch/ipogyan.py`).
