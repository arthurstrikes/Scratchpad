"""Settings for Theme Watch. Every figure comes from NSE's own public files."""
from __future__ import annotations

import os
import sys
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Reuse IPO Watch's Telegram sender, fonts and Chromium finder (same repo).
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "ipo_watch"))

DATA_DIR = os.environ.get("THEMEWATCH_DATA", os.path.join(ROOT, "data"))
OUT_DIR = os.path.join(ROOT, "output")
CA_BUNDLE = os.environ.get("IPOWATCH_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

ARCHIVE = "https://nsearchives.nseindia.com"
BHAV_URL = ARCHIVE + "/products/content/sec_bhavdata_full_{ddmmyyyy}.csv"
INDEX_URL = ARCHIVE + "/content/indices/ind_{name}.csv"

# The universe: NSE's Nifty Total Market (about 750 stocks), each tagged with
# one of NSE's ~22 sectors ("Industry" column). Themes are NSE's own index
# member lists. Names here are the file stems on NSE's archive (case matters).
UNIVERSE_LIST = "niftytotalmarket_list"
THEMES = {
    "Auto": "niftyautolist",
    "Bank": "niftybanklist",
    "PSU Bank": "niftypsubanklist",
    "Financial Services": "niftyfinancelist",
    "Fin Services 25/50": "niftyfinancialservices25_50list",
    "Fin Services ex-Bank": "niftyfinancialservicesexbank_list",
    "Capital Markets": "niftyCapitalMarkets_list",
    "FMCG": "niftyfmcglist",
    "IT": "niftyitlist",
    "Media": "niftymedialist",
    "Metal": "niftymetallist",
    "Pharma": "niftypharmalist",
    "Healthcare": "niftyhealthcarelist",
    "MidSmall Healthcare": "niftymidsmallhealthcare_list",
    "Realty": "niftyrealtylist",
    "Consumer Durables": "niftyconsumerdurableslist",
    "Oil & Gas": "niftyoilgaslist",
    "Energy": "niftyenergylist",
    "Chemicals": "niftyChemicals_list",
    "Cement": "niftyCement_list",
    "Capital Goods": "niftyCapitalGoods_list",
    "India Defence": "niftyindiadefence_list",
    "Railways PSU": "niftyIndiaRailwaysPSU_list",
    "CPSE": "niftycpselist",
    "PSE": "niftypselist",
    "Infrastructure": "niftyinfralist",
    "Core Housing": "niftycorehousing_list",
    "Commodities": "niftycommoditieslist",
    "Consumption": "niftyconsumptionlist",
    "MidSmall Consumption": "niftymidsmallindiaconsumption_list",
    "MNC": "niftymnclist",
    "Services": "niftyservicelist",
    "India Manufacturing": "niftyindiamanufacturing_list",
    "India Digital": "niftyindiadigital_list",
    "Tourism": "niftyindiatourism_list",
    "Mobility": "niftymobility_list",
    "Media & Ent (WAVES)": "niftyWaves_list",
    "IPO": "niftyIPO_list",
}

# --- Method (plain words in METHOD_NOTE, printed in every report) ---
HISTORY_SESSIONS = 260          # about one year of trading days
DMA = 50                        # 50-day simple average of closes
NEAR_HIGH_PCT = 10.0            # "near 52-week high" = within 10% of it
MIN_STOCKS = 5                  # a group needs 5 stocks with data to be ranked
LOOKBACK = 5                    # rank change measured over 5 sessions
VERDICT_PLACES = 3              # move of 3+ places = Improving / Weakening
STEAM_PTS = 5.0                 # breadth move of 5+ pts in 2 sessions = Building / Fading
TOP_N = 5
WATCHLIST = [s.strip() for s in os.environ.get(
    "THEMEWATCH_WATCHLIST", "India Defence,IT").split(",") if s.strip()]
SPLIT_TOLERANCE = 0.02          # prev-close jump >2% vs our last close = corporate action
