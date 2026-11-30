"""Central configuration for the Daily Mainboard IPO Watch workflow."""
from __future__ import annotations

import glob
import os
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

# --- Primary data source: IPOWatch only (rule 5.9 forbids silent substitution) ---
SOURCE_NAME = "IPOWatch"
SUBSCRIPTION_URL = "https://ipowatch.in/ipo-subscription-status-today/"
GMP_URL = "https://ipowatch.in/ipo-grey-market-premium-latest-ipo-gmp/"
BASE_URL = "https://ipowatch.in"

# Chromium shipped with the image. Overridable for other machines. The image's
# build number changes (1194 until 22 Oct 2026, 1243 after), so look for whichever
# is installed instead of pinning one path.
def _find_chromium() -> str:
    for pattern in ("/opt/pw-browsers/chromium-*/chrome-linux*/chrome",
                    "/opt/pw-browsers/chromium"):
        found = sorted(glob.glob(pattern))
        if found:
            return found[-1]
    return "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"


CHROMIUM_PATH = os.environ.get("IPOWATCH_CHROMIUM") or _find_chromium()

# A real desktop UA: IPOWatch serves a different (lighter) table to bot UAs.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

HTTP_TIMEOUT_S = 45
# The sandbox's egress proxy re-terminates TLS with its own CA.
CA_BUNDLE = os.environ.get("IPOWATCH_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")

PAGE_TIMEOUT_MS = 45_000
# Only used by the browser fallback in fetch.render_pages.
SETTLE_MS = 2_500

# Sentinels required by the accuracy rules (section 5).
NOT_UPDATED = "Not updated"      # rule 5.6 - data not published yet
NOT_VERIFIED = "Not verified"    # rule 5.10 - present but unconfirmable

# The user's own rule (section 6 originally said 10%; changed to 25% on 15 Oct 2026
# because with GMPs of 11-70% a 10% line flagged every IPO and told the reader nothing).
# Strictly above this is flagged: the fire emoji in the text, the HIGH GMP tag and orange edge in the image.
GMP_HIGHLIGHT_THRESHOLD_PCT = 25.0

# Quiet signature on the image (footer line and a faint ring watermark in the orange band).
# Set IPOWATCH_BRAND to change the wording; set it to an empty string to switch the mark off.
BRAND_NAME = os.environ.get("IPOWATCH_BRAND", "Inner Circle")

# The author's initial, set quietly after the brand name (IPOWATCH_INITIAL changes it, empty hides it).
BRAND_INITIAL = os.environ.get("IPOWATCH_INITIAL", "_mj")

OUTPUT_DIR = os.environ.get("IPOWATCH_OUTPUT", "output")
