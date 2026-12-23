"""Deterministic HTML -> PNG creative (spec section 7).

No generative imaging anywhere. Every figure is interpolated into the DOM as
text from the verified dataset, and each figure element carries a
`data-verify` key so verify.py can read the numbers back out of the rendered
page and prove the image matches the dataset.

Visual language is the Loop / Inner Circle house style shared with the Loop
and India Stock Watch apps: dark #111 ground, the orange striped band as the
masthead, DM Sans for words, Bebas Neue for figures, 4px corners, and colour
used for status only (green = positive GMP, orange = brand / high GMP).
Sizes are roughly 3x the apps' phone tokens because the PNG is 1080px wide
and read at about a third of that in a chat thread.
"""
from __future__ import annotations

import html
import os
from typing import Optional

from .config import BRAND_INITIAL, BRAND_NAME, CHROMIUM_PATH, GMP_HIGHLIGHT_THRESHOLD_PCT, SOURCE_NAME
from .fonts import DISPLAY_STACK, FONT_STACK, font_face_css
from .listing import listing_glance_text, strip_listings
from .merge import Dataset, rank_by_gmp
from .report import glance_text, image_more_text, image_rows, run_time_label, subscription_stale_date
from .models import IPO

CARD_W = 1080
# WhatsApp crops very tall images in the chat thread, so the card is held to
# 4:5 or squarer by stepping through denser layout tiers until it fits.
MAX_H = 1350
TIERS = (0, 3, 5, 6)   # design pass v2 (7 Dec): three sizes instead of six, so type is consistent from day to day

_RING_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='white' stroke-width='5'>"
             "<circle cx='50' cy='50' r='44'/><circle cx='50' cy='50' r='27'/><circle cx='50' cy='50' r='10' fill='white' stroke='none'/></svg>")
RING_BG = "url(\"data:image/svg+xml;utf8," + _RING_SVG.replace("<", "%3C").replace(">", "%3E").replace("#", "%23") + "\")"

CSS = f"""
:root{{
  --bg:#111111; --surface:#1A1A1A; --surface-2:#202020; --line:#2A2A2A;
  --ink:#F5F5F5; --ink-2:#B0B0B0; --ink-3:#8A8A8A;
  --brand:#FF6B35; --brand-soft:#2A1810; --brand-fill:#C94A1A; --brand-fill-2:#9E3410;
  --good:#4CAF50; --bad:#FF4444; --warn:#F5B301; --warn-soft:#2B2410;
  --band-v:24px; --band-b:22px; --h1:44px; --when:60px; --gap:22px;
  --pad:13px; --nm:28px; --sub:20px; --pct:52px; --kv:44px; --fine:17px;
}}
.t1{{--band-v:18px; --band-b:16px; --h1:38px; --when:50px; --gap:16px;
    --pad:10px; --nm:26px; --sub:18px; --pct:46px; --kv:38px; --fine:16px}}
.t2{{--band-v:14px; --band-b:12px; --h1:34px; --when:44px; --gap:12px;
    --pad:7px; --nm:24px; --sub:17px; --pct:41px; --kv:34px; --fine:15px}}
.t3{{--band-v:10px; --band-b:8px; --h1:30px; --when:36px; --gap:8px;
    --pad:7px; --nm:23px; --sub:16.5px; --pct:38px; --kv:30px; --fine:14.5px}}
.t4{{--band-v:8px; --band-b:6px; --h1:27px; --when:31px; --gap:6px;
    --pad:4px; --nm:21px; --sub:15px; --pct:33px; --kv:27px; --fine:13px}}
.t3 .eyebrow{{margin-bottom:4px;font-size:12px}}
.t3 .glance{{padding-top:8px;font-size:17px}}
.t3 .tile .tn{{font-size:13.5px;margin-top:2px}}
.t3 .tile{{padding:9px 14px 8px}}
.t3 .kpi{{padding:7px 16px 6px}}
.t3 .kpi .kn{{margin-top:2px;font-size:16px}}
.t3 .kpis{{margin-top:12px}}
.t3 .ftr{{margin-top:10px;padding-top:8px}}
.t3 .legend{{font-size:14px;line-height:1.45;margin-bottom:2px}}
.t3 .legend+.legend{{margin-bottom:6px}}
.t3 .warn .wl{{margin-bottom:3px;font-size:11.5px}}
.t3 .src{{font-size:14px}}
.t3 .sheet,.sheet.t3{{padding-bottom:12px}}
.t3 .sec-h{{margin-bottom:6px}}
.t4 .glance{{padding-top:5px;font-size:16px}}
.t4 .tile{{padding:6px 12px 5px}} .t4 .tile .tv{{margin-top:2px}} .t4 .tile .tn{{margin-top:1px;font-size:13px}}
.t4 .kpi{{padding:5px 14px 4px}} .t4 .kpi .kv{{margin-top:3px}} .t4 .kpis{{margin-top:8px}}
.t4 .legend{{font-size:13px;line-height:1.35}} .t4 .src{{font-size:13px}}
.t4 .warn{{padding:7px 14px;font-size:14px;line-height:1.4;margin-bottom:8px}} .t4 .warn .wl{{margin-bottom:2px}}
.t5{{--band-v:6px; --band-b:5px; --h1:25px; --when:28px; --gap:4px;
    --pad:2.5px; --nm:19.5px; --sub:14px; --pct:29px; --kv:24px; --fine:12.5px}}
.t5 .glance{{padding-top:3px;font-size:15px}} .t5 .legend{{font-size:12.5px}} .t5 .src{{font-size:12.5px}}
.t5 .warn{{padding:5px 12px;font-size:13px}} .t5 .sec-h h2{{font-size:14px}} .t5 .nm{{line-height:1.05}}
.t5 .kpi .kv{{margin-top:1px}} .t5 .tile .tv{{margin-top:0}} .t5 .sec-h.slim2{{margin-top:6px}}
.t4 .sec-h.slim2{{margin-top:10px}} .t4 .gmp2{{margin-top:1px}}
.t4 .sheet,.sheet.t4{{padding-bottom:8px}}
.t3 .flag,.t3 .urg{{padding-top:3px;padding-bottom:2px}}
.t3 .tr,.t3 .rs{{font-size:16px}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{CARD_W}px;background:var(--bg);color:var(--ink);font-family:{FONT_STACK};
     -webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums lining-nums}}
.sheet{{background:var(--bg);padding-bottom:22px}}
.num{{font-family:{DISPLAY_STACK};font-weight:400;line-height:1;letter-spacing:.5px}}

/* ---------- signature: the orange band ---------- */
.band{{position:relative;overflow:hidden;color:#fff;padding:var(--band-v) 40px var(--band-b);
      background:linear-gradient(135deg,var(--brand-fill) 0%,var(--brand-fill-2) 100%);
      display:flex;justify-content:space-between;align-items:flex-end;gap:24px}}
.band:after{{content:"";position:absolute;inset:0;opacity:.13;pointer-events:none;
      background:repeating-linear-gradient(45deg,#fff 0 5px,transparent 5px 26px)}}
.band:before{{content:"";position:absolute;right:-70px;top:50%;width:300px;height:300px;margin-top:-150px;
      opacity:.11;pointer-events:none;background:{RING_BG} center/contain no-repeat}}
.band>*{{position:relative;z-index:1}}
.eyebrow{{font-size:14px;font-weight:700;letter-spacing:5px;text-transform:uppercase;
         opacity:.82;margin-bottom:10px}}
h1{{font-size:var(--h1);font-weight:700;line-height:1;letter-spacing:.3px}}
.when{{text-align:right;flex:none}}
.when .num{{font-size:var(--when);display:block}}
.when small{{display:block;font-size:15px;font-weight:700;letter-spacing:4px;
            text-transform:uppercase;opacity:.82;margin-top:6px}}

main{{padding:4px 40px 0}}

/* ---------- section headers ---------- */
.sec-h{{display:flex;align-items:center;gap:12px;margin:var(--gap) 2px 10px}}
.sec-h h2{{font-size:16px;font-weight:500;letter-spacing:4.5px;text-transform:uppercase;
          color:var(--ink-3)}}
.sec-h .dot{{width:11px;height:11px;border-radius:50%;flex:none}}
.dot.open{{background:var(--good)}}
.dot.up{{background:var(--brand)}}
.dot.lst{{background:var(--ink-3)}}
.lrow{{display:flex;align-items:center;gap:20px;padding:calc(var(--pad) - 3px) 24px calc(var(--pad) - 3px) 27px;
      border-top:1px solid var(--line)}}
.lrow:first-child{{border-top:0}}
.lrow .lname{{flex:1;min-width:0;display:flex;align-items:center;gap:12px}}
.lrow .nm{{font-size:calc(var(--nm) - 2px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.lrow .flag{{color:var(--ink-3);white-space:nowrap}}
.lm{{display:flex;align-items:baseline;gap:8px;flex:none}}
.lm .fl{{font-size:13px}}
.sec-h.slim{{margin-top:calc(var(--gap) - 6px);margin-bottom:6px}}
.sec-h.slim .num{{font-size:22px}}
.sv{{font-size:34px}}
.sv.up{{color:var(--good)}} .sv.down{{color:var(--bad)}} .sv.flat{{color:var(--ink-3)}} .sv.neutral{{color:var(--ink-2)}}
.sec-h .rule{{flex:1;height:1px;background:var(--line)}}
.sec-h .num{{font-size:30px;color:var(--ink-2)}}

/* ---------- IPO rows ----------
   Two lines per IPO inside one list, divided by hairlines - the India Stock
   Watch watchlist pattern. Keeps a full day near a square image. */
.rows{{background:var(--surface);border:1px solid var(--line);border-radius:6px;overflow:hidden}}
.row{{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:24px;
     padding:var(--pad) 24px var(--pad) 22px;border-top:1px solid var(--line);border-left:5px solid transparent}}
.row:first-child{{border-top:0}}
.row.hot{{border-left-color:var(--brand)}}
.nmrow{{display:flex;align-items:center;gap:14px;flex-wrap:wrap;min-width:0}}
.nm{{font-size:var(--nm);font-weight:700;line-height:1.15;letter-spacing:.2px}}
/* urgency: filled amber pills, deliberately unlike the outlined orange High GMP tag */
.urg{{font-size:12.5px;font-weight:700;letter-spacing:2.4px;text-transform:uppercase;
     border-radius:12px;padding:5px 11px 4px;white-space:nowrap}}
.urg.today{{background:var(--warn);color:#111}}
.urg.tomorrow{{background:var(--warn-soft);color:var(--warn)}}
.chg{{font-size:calc(var(--sub) - 3px);font-weight:700;white-space:nowrap}}
.chg.up{{color:var(--good)}} .chg.down{{color:var(--bad)}} .chg.flat{{color:var(--ink-3)}}
.glance{{font-size:20px;font-weight:500;color:var(--ink-2);padding:14px 2px 0;letter-spacing:.2px}}
.tiles{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}
.tile{{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:12px 16px 11px}}
.tile .kl{{font-size:12.5px;font-weight:500;letter-spacing:2.6px;text-transform:uppercase;color:var(--ink-3)}}
.tile .tv{{font-size:calc(var(--kv) - 2px);margin-top:6px;color:var(--ink)}}
.tile .tv.up{{color:var(--good)}} .tile .tv.down{{color:var(--bad)}}
.tile .tn{{font-size:14.5px;color:var(--ink-3);margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.sec-h.slim2{{margin-top:max(calc(var(--gap) + 2px),16px);margin-bottom:8px}}
.arow{{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:20px;
      padding:calc(var(--pad) - 2px) 24px calc(var(--pad) - 2px) 27px;border-top:1px solid var(--line)}}
.arow:first-child{{border-top:0}}
.arow .pct{{font-size:calc(var(--pct) - 6px)}}
.flag{{font-size:12.5px;font-weight:700;letter-spacing:2.6px;text-transform:uppercase;
      color:var(--brand);border:1.5px solid currentColor;border-radius:3px;padding:5px 7px 4px}}
.sub{{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px 0;margin-top:5px;
     font-size:var(--sub);color:var(--ink-2)}}
.f{{display:inline-flex;align-items:baseline;gap:8px}}
.f+.f:before{{content:"·";color:var(--ink-3);margin:0 14px}}
.fl{{font-size:14px;font-weight:500;letter-spacing:2.6px;text-transform:uppercase;color:var(--ink-3)}}
.fv{{font-weight:500;color:var(--ink)}}
.fv.na{{color:var(--ink-3);font-weight:400;font-style:italic}}
.gmp{{text-align:right;flex:none}}
.pct{{display:block;font-size:var(--pct);color:var(--good);white-space:nowrap}}
.pct.flat{{color:var(--ink-3)}}
.pct.neg{{color:var(--bad)}}
.gmp2{{display:flex;align-items:center;justify-content:flex-end;gap:11px;margin-top:3px}}
.rs{{font-size:19px;font-weight:500;color:var(--ink-3);white-space:nowrap}}
.tr{{font-size:19px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}}
.tr.up{{color:var(--good)}} .tr.down{{color:var(--bad)}} .tr.flat{{color:var(--ink-3)}}
.tr.new{{color:var(--brand);font-size:14px;letter-spacing:2.4px;text-transform:uppercase;
        border:1.5px solid currentColor;border-radius:3px;padding:3px 6px 2px}}
.tr.na{{color:var(--ink-3);font-weight:400;font-style:italic;font-size:16px}}
svg.spark{{display:block;flex:none}}
.lab{{display:block;font-size:13px;font-weight:500;letter-spacing:3px;text-transform:uppercase;color:var(--ink-3);margin-bottom:2px}}
.more{{padding:var(--pad) 24px var(--pad) 27px;border-top:1px solid var(--line);font-size:var(--sub);color:var(--ink-3);font-style:italic}}
.wkcard{{display:grid;grid-template-columns:104px minmax(0,1fr);gap:14px;align-items:start;margin-top:var(--gap);
        background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--line);border-radius:6px;
        padding:var(--pad) 24px var(--pad) 20px}}
.wkcard.deadline{{border-left-color:var(--warn)}}
.wkrail{{display:flex;flex-direction:column;align-items:flex-start;gap:0;padding-top:2px}}
.wkrail .dow{{font-size:17px;font-weight:700;color:var(--ink-2);letter-spacing:.4px}}
.wkrail .dd{{font-size:calc(var(--pct) * 1.45);color:var(--ink);line-height:.95}}
.wkrail .dmon{{font-size:17px;font-weight:500;color:var(--ink-3)}}
.wkrail .tag{{margin-top:6px;font-size:12.5px;font-weight:700;color:var(--warn);background:var(--warn-soft);
             border-radius:12px;padding:4px 10px 3px}}
.wkbody{{display:flex;flex-direction:column;gap:calc(var(--pad) * .9)}}
.wkgrp{{display:grid;grid-template-columns:188px minmax(0,1fr);gap:10px;align-items:baseline}}
.wkgrp .gl{{display:flex;align-items:center;gap:10px;font-size:calc(var(--sub) + 1px);font-weight:500;color:var(--ink-2)}}
.wkgrp .gd{{width:10px;height:10px;border-radius:50%;flex:none;background:var(--ink-3)}}
.wkgrp.k-close .gl{{color:var(--warn);font-weight:700}} .wkgrp.k-close .gd{{background:var(--warn)}}
.wkgrp.k-open .gd{{background:var(--good)}} .wkgrp.k-list .gd{{background:var(--brand)}}
.wkrows{{display:flex;flex-direction:column;gap:3px;min-width:0}}
.wkrow{{display:flex;justify-content:space-between;align-items:baseline;gap:16px}}
.wkrow .nm,.wkinline .nm{{font-size:var(--nm);font-weight:700;line-height:1.15}}
.wkrow .dt{{font-size:var(--sub);color:var(--ink-2);white-space:nowrap}}
.wkinline{{display:flex;flex-wrap:wrap;gap:2px 0}}
.wkinline .nm:not(:last-child):after{{content:"·";color:var(--ink-3);margin:0 12px;font-weight:400}}
.fine{{display:flex;flex-wrap:wrap;gap:2px 0;margin-top:4px;font-size:var(--fine);color:var(--ink-3)}}
.fine .f+.f:before{{margin:0 12px}}
.fine .fl{{font-size:12.5px}}
.fine .fv{{color:var(--ink-2);font-weight:500}}
.empty{{background:var(--surface);border:1px dashed var(--line);border-radius:6px;
       padding:24px;text-align:center;color:var(--ink-3);font-size:19px}}

/* ---------- leaders: the KPI strip ---------- */
.kpis{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:22px}}
.kpi{{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:13px 18px 12px}}
.kpi .kl{{font-size:13.5px;font-weight:500;letter-spacing:3px;text-transform:uppercase;color:var(--ink-3)}}
.kpi .kv{{font-size:var(--kv);margin-top:8px;color:var(--ink)}}
.kpi .kv.good{{color:var(--good)}}
.kpi .kn{{font-size:18px;font-weight:700;color:var(--ink-2);margin-top:6px;
         overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.kpi .kn.na{{color:var(--ink-3);font-weight:400;font-style:italic}}

/* ---------- design pass v2, option 2: one compact context card (leaders + track record) ---------- */
.ctx{{margin-top:14px;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:8px 16px 9px}}
.crow{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 16px}}
.crow.four{{grid-template-columns:repeat(4,minmax(0,1fr))}}
.cx{{min-width:0;padding:2px 0}}
.cl{{font-size:13.5px;font-weight:500;letter-spacing:.4px;color:var(--ink-3);white-space:nowrap}}
.cv{{font-size:30px;line-height:1.05;margin-top:1px;color:var(--ink)}}
.cv.good,.cv.up{{color:var(--good)}} .cv.down{{color:var(--bad)}} .cv.mute{{color:var(--ink-3)}}
.cn{{font-size:15px;font-weight:600;color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}}
.cn.na{{color:var(--ink-3);font-weight:400;font-style:italic}}
.chead{{margin:7px 0 3px;padding-top:7px;border-top:1px solid var(--line);font-size:13.5px;font-weight:500;color:var(--ink-3)}}
.crow.four .cn{{font-weight:400;font-size:13.5px;color:var(--ink-3)}}
.t3 .ctx{{margin-top:10px;padding:6px 14px 7px}} .t3 .cv{{font-size:27px}} .t3 .cn{{font-size:14px}}
.t5 .ctx,.t6 .ctx{{margin-top:6px;padding:4px 12px 5px}} .t5 .cv,.t6 .cv{{font-size:24px}} .t5 .cl,.t6 .cl{{font-size:12.5px}}
.t5 .cn,.t6 .cn{{font-size:13px}} .t5 .chead,.t6 .chead{{margin:4px 0 2px;padding-top:4px;font-size:12.5px}}

/* ---------- breathing room (owner, 7 Dec: the third block looked rushed): the tight tiers keep a floor of space
   between sections and inside the closed / recently-listed rows ---------- */
.t5 .sec-h,.t6 .sec-h{{margin-top:9px;margin-bottom:5px}}
.t5 .sec-h.slim,.t6 .sec-h.slim{{margin-top:10px;margin-bottom:5px}}
.t5 .arow,.t6 .arow{{padding-top:5px;padding-bottom:5px}}
.t5 .lrow,.t6 .lrow{{padding-top:4px;padding-bottom:4px}}
.t5 .ctx,.t6 .ctx{{margin-top:9px}}
.t5 .ftr,.t6 .ftr{{margin-top:8px;padding-top:7px}}

/* ---------- listing scorecard, same pass (7 Dec): sentence-case labels, roomier rows, the gap as the point ---------- */
.lcard .row{{padding:20px 26px 20px 22px}}
.lcard .lab{{text-transform:none;letter-spacing:.6px;font-size:16px}}
.lcard .rs{{font-size:19px}}
.lcard .fine{{margin-top:8px;font-size:calc(var(--fine) + 1px)}}
.lcard .fine .fl{{font-size:calc(var(--fine))}}
.lcard .fine .f:last-child .fv{{color:var(--ink);font-weight:700}}

/* ---------- footer ---------- */
.ftr{{margin-top:20px;padding-top:14px;border-top:1px solid var(--line)}}
.warn{{background:var(--brand-soft);border-left:4px solid var(--brand);border-radius:4px;
      padding:12px 16px;font-size:15px;color:var(--ink);margin-bottom:14px;line-height:1.55}}
.legend{{font-size:15px;color:var(--ink-3);line-height:1.6;margin-bottom:4px;text-wrap:pretty}}
.legend+.legend{{margin-bottom:10px}}
.warn{{text-wrap:pretty}}
.warn .wl{{font-size:12.5px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--brand);margin-bottom:6px}}
.legend span+span:before{{content:"·";margin:0 12px}}
.src{{display:flex;justify-content:space-between;align-items:center;gap:16px;
     font-size:15px;color:var(--ink-3)}}
.src b{{color:var(--ink-2);font-weight:700}}
.brand{{display:inline-flex;align-items:center;gap:8px;color:var(--ink-3);letter-spacing:3px;
       text-transform:uppercase;font-size:13px;font-weight:500;opacity:.85}}
.brand svg{{display:block;flex:none}}
.brand .sig{{font-style:normal;text-transform:none;letter-spacing:.5px;font-size:16px;font-weight:700;
            color:var(--brand);opacity:.9;margin-left:2px;padding-left:12px;border-left:1px solid var(--line)}}
.src .stale{{color:var(--warn)}}

/* ---------- design pass v2: one calm type system ----------
   Labels are sentence case and quiet (the structure, not the shouting, carries the hierarchy); figures and
   names carry the weight; fine print is larger and shorter-lined. Status pills stay as the only capitals. */
.fl{{text-transform:none;letter-spacing:.2px;font-size:calc(var(--sub) - 1px);font-weight:500;color:var(--ink-3)}}
.fine .fl{{font-size:calc(var(--fine) - 1px)}}
.sec-h h2{{font-size:15px;letter-spacing:3.2px}}
.tile .kl,.kpi .kl{{text-transform:none;letter-spacing:.6px;font-size:15px;color:var(--ink-3)}}
.t3 .tile .kl,.t3 .kpi .kl{{font-size:14px}}
.t5 .tile .kl,.t5 .kpi .kl{{font-size:13.5px}}
.t5{{--nm:20px; --sub:14.5px; --fine:13.5px; --pad:3px}}
.t5 .legend{{font-size:13.5px}} .t5 .src{{font-size:13.5px}}
.t6{{--nm:19.5px; --sub:14px; --fine:13px; --pad:2.5px; --pct:29px}}
.legend{{font-size:15.5px;line-height:1.5}}
.t3 .legend{{font-size:14.5px}}
.row.hot{{background:linear-gradient(90deg,rgba(255,107,53,.07),transparent 38%)}}
.nm{{letter-spacing:.1px}}
"""


def _e(s: object) -> str:
    return html.escape(str(s), quote=True)


def _field(label: str, value: str, key: str, na: bool) -> str:
    cls = "fv na" if na else "fv"
    lab = f'<span class="fl">{_e(label)}</span>' if label else ""
    return f'<span class="f">{lab}<span class="{cls}" data-verify="{_e(key)}">{_e(value)}</span></span>'


def _pct_class(ipo: IPO) -> str:
    if ipo.gmp_pct is None or ipo.gmp_pct == 0:
        return "pct num flat"
    return "pct num" if ipo.gmp_pct > 0 else "pct num neg"


_SPARK = {"up": "#4CAF50", "down": "#FF4444", "flat": "#8A8A8A"}


def _spark(ipo: IPO) -> str:
    """Tiny GMP line for the last days. Pure graphic: every number it is
    drawn from is already in the dataset; no text, so nothing to verify."""
    t = ipo.trend
    if not t or t.status != "ok" or len(t.series) < 2:
        return ""
    vals = [float(v) for v in t.series]
    lo, hi = min(vals), max(vals)
    w, h, pad = 76, 28, 3
    span = (hi - lo) or 1.0
    pts = [(pad + i * (w - 2 * pad) / (len(vals) - 1),
            h - pad - (v - lo) / span * (h - 2 * pad) if hi != lo else h / 2)
           for i, v in enumerate(vals)]
    col = _SPARK[t.direction or "flat"]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lx, ly = pts[-1]
    return (f'<svg class="spark" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<polyline points="{line}" fill="none" stroke="{col}" stroke-width="2.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.6" fill="{col}"/></svg>')


def _trend_chip(ipo: IPO, kid: str) -> str:
    text = ipo.trend_text
    if text is None:
        return ""
    t = ipo.trend
    cls = "new" if t.status == "new" else (t.direction or "na")
    return f'<span class="tr {cls}" data-verify="{kid}.trend">{_e(text)}</span>'


def _chg_class(text: str) -> str:
    return "up" if text.startswith("▲") else "down" if text.startswith("▼") else "flat"


def _sub_field(ipo: IPO, kid: str, which: str) -> str:
    """Retail or Total with its change since our last report, only when meaningful."""
    chg = ipo.sub_change_short(which)
    extra = (f'<span class="chg {_chg_class(chg)}" data-verify="{kid}.{which}_chg">{_e(chg)}</span>'
             if chg else "")
    na = (ipo.retail_sub if which == "retail" else ipo.total_sub) is None
    return (f'<span class="f"><span class="fl">{which.title()}</span>'
            f'<span class="{"fv na" if na else "fv"}" data-verify="{kid}.{which}">'
            f'{_e(ipo.retail_text if which == "retail" else ipo.total_text)}</span>{extra}</span>')


def _row(ipo: IPO, idx: int, show_sub: bool, today=None) -> str:
    """One IPO as a two-line row: name above, its figures inline below."""
    kid = f"ipo{idx}"
    hot = " hot" if ipo.is_hot else ""
    flag = '<span class="flag">High GMP</span>' if ipo.is_hot else ""
    closes = ipo.closes_label(today)
    if closes:
        when = "today" if closes == "Closes today" else "tomorrow"
        flag += f'<span class="urg {when}" data-verify="{kid}.closes">{_e(closes)}</span>'

    fields = [
        _field("", ipo.date_range_text, f"{kid}.dates", False),
        _field("", ipo.price_display, f"{kid}.price", False),
    ]
    if show_sub:
        fields.append(_sub_field(ipo, kid, "retail"))
        fields.append(_sub_field(ipo, kid, "total"))
    else:
        if ipo.min_invest_text:
            fields.append(_field("", ipo.min_invest_text, f"{kid}.min", False))
        if ipo.listing_text:
            fields.append(_field("List", ipo.listing_text, f"{kid}.list", False))

    fine = ""
    if show_sub:
        extra = []
        if ipo.min_invest_text:
            extra.append(_field("", ipo.min_invest_text, f"{kid}.min", False))
        if ipo.listing_text:
            extra.append(_field("Listing", ipo.listing_text, f"{kid}.list", False))
        if extra:
            fine = f'<div class="fine">{"".join(extra)}</div>'

    return f"""
    <div class="row{hot}">
      <div>
        <div class="nmrow"><span class="nm" data-verify="{kid}.name">{_e(ipo.name)}</span>{flag}</div>
        <div class="sub">{"".join(fields)}</div>{fine}
      </div>
      <div class="gmp">
        <span class="{_pct_class(ipo)}" data-verify="{kid}.gmppct">{_e(ipo.gmp_pct_text)}</span>
        <div class="gmp2">{_spark(ipo)}<span class="rs">GMP <span data-verify="{kid}.gmp">{_e(ipo.gmp_text)}</span></span>{_trend_chip(ipo, kid)}</div>
      </div>
    </div>"""


def _await_row(ipo: IPO, idx: int) -> str:
    k = f"aw{idx}"
    fields = [_field("", f"Closed {ipo.close_date.strftime('%d %b')}", f"{k}.closed", False),
              _field("Issue", ipo.price_display, f"{k}.price", False),
              _field("Retail", ipo.retail_text, f"{k}.retail", ipo.retail_sub is None),
              _field("Total", ipo.total_text, f"{k}.total", ipo.total_sub is None)]
    dates = []
    if ipo.listing_text:
        dates.append(_field("Listing", ipo.listing_text, f"{k}.list", False))
    fine = f'<div class="fine">{"".join(dates)}</div>' if dates else ""
    return f"""
    <div class="arow">
      <div>
        <div class="nmrow"><span class="nm" data-verify="{k}.name">{_e(ipo.name)}</span></div>
        <div class="sub">{"".join(fields)}</div>{fine}
      </div>
      <div class="gmp">
        <span class="{_pct_class(ipo)}" data-verify="{k}.gmppct">{_e(ipo.gmp_pct_text)}</span>
        <div class="gmp2"><span class="rs">GMP <span data-verify="{k}.gmp">{_e(ipo.gmp_text)}</span></span></div>
      </div>
    </div>"""


def _context_strip(ds: Dataset) -> str:
    """Design pass v2, option 2 (owner, 7 Dec): the leaders and the GMP track record folded into ONE quiet
    card, so the IPO rows above keep the height. Every figure keeps the data-verify key it always had."""
    from .merge import leader
    top_gmp = next((i for i in rank_by_gmp(ds) if i.gmp_pct is not None), None)
    top_ret, top_tot = leader(ds, "retail_sub"), leader(ds, "total_sub")

    def lead(label: str, ipo: Optional[IPO], value: str, key: str, good: bool) -> str:
        if ipo is None:
            return (f'<div class="cx"><div class="cl">{_e(label)}</div>'
                    f'<div class="cv num mute">—</div>'
                    f'<div class="cn na">{"No IPO open today" if not ds.open_ipos else "Not updated"}</div></div>')
        return (f'<div class="cx"><div class="cl">{_e(label)}</div>'
                f'<div class="cv num{" good" if good else ""}" data-verify="{key}.val">{_e(value)}</div>'
                f'<div class="cn" data-verify="{key}.name">{_e(ipo.name)}</div></div>')

    def stat(label: str, value: Optional[str], key: str, tone: str = "", note: str = "") -> str:
        if value is None:
            return ""
        return (f'<div class="cx"><div class="cl">{_e(label)}</div>'
                f'<div class="cv num {tone}" data-verify="{key}">{_e(value)}</div>'
                f'<div class="cn">{_e(note)}</div></div>')

    sign = lambda t: "up" if t.startswith("+") else "down" if t.startswith("-") else ""  # noqa: E731
    out = ['<div class="ctx">',
           '<div class="crow">',
           lead("Highest GMP", top_gmp, top_gmp.gmp_pct_text if top_gmp else "", "lead_gmp", True),
           lead("Top Retail", top_ret, top_ret.retail_text if top_ret else "", "lead_ret", False),
           lead("Top Total", top_tot, top_tot.total_text if top_tot else "", "lead_tot", False),
           "</div>"]
    tr = ds.track_record
    if tr:
        out += [f'<div class="chead" data-verify="trk.title">{_e(tr.title)}</div>',
                '<div class="crow four">',
                stat("Avg listing gain", tr.gain_text, "trk.gain", sign(tr.gain_text or ""), "issue → first-day open"),
                stat("Opened above issue", tr.up_text, "trk.up", "", "gained on day one"),
                stat("Avg first day", tr.day1_text, "trk.day1", sign(tr.day1_text or ""), "open → close"),
                stat("GMP accuracy", tr.acc_text, "trk.acc", "", tr.acc_note or "") if tr.acc_text else "",
                "</div>"]
    out.append("</div>")
    return "".join(out)


def _section(title: str, dot: str, rows: list[str], empty: str, count: Optional[int] = None) -> str:
    body = f'<div class="rows">{"".join(rows)}</div>' if rows else f'<div class="empty">{_e(empty)}</div>'
    return (f'<div class="sec-h"><span class="dot {dot}"></span><h2>{_e(title)}</h2>'
            f'<span class="rule"></span><span class="num">{len(rows) if count is None else count}</span></div>{body}')


def _brand_html() -> str:
    """Quiet signature in the footer. Not a data figure, so it carries no data-verify key."""
    if not BRAND_NAME:
        return ""
    ring = ("<svg width='15' height='15' viewBox='0 0 100 100' fill='none' stroke='currentColor' stroke-width='9'>"
            "<circle cx='50' cy='50' r='42'/><circle cx='50' cy='50' r='22'/>"
            "<circle cx='50' cy='50' r='7' fill='currentColor' stroke='none'/></svg>")
    sig = f'<i class="sig">{_e(BRAND_INITIAL)}</i>' if BRAND_INITIAL else ""
    return f'<div class="brand">{ring}<span>{_e(BRAND_NAME)}</span>{sig}</div>'


def build_html(ds: Dataset, tier: int = 0, strip_rows: Optional[int] = None) -> str:
    """strip_rows: how many Recently-listed rows to draw (None = all that qualify, 0 = none)."""
    date_txt = ds.run_date.strftime("%d %b %Y") if ds.run_date else ""

    shown_open, shown_up, hidden = image_rows(ds)
    open_rows = [_row(i, n, True, ds.run_date) for n, i in enumerate(shown_open)]
    off = len(shown_open)
    up_rows = [_row(i, off + n, False, ds.run_date) for n, i in enumerate(shown_up)]
    if hidden:
        up_rows.append(f'<div class="more" data-verify="more">{_e(image_more_text(hidden))}</div>')

    await_html = ""
    if ds.awaiting:
        await_html = (
            '<div class="sec-h"><span class="dot up"></span><h2>Closed · awaiting listing</h2>'
            f'<span class="rule"></span><span class="num">{len(ds.awaiting)}</span></div>'
            '<div class="rows">' + "".join(_await_row(i, n) for n, i in enumerate(ds.awaiting)) + "</div>")

    strip = strip_listings(ds.recent_listings, ds.run_date)
    strip = strip if strip_rows is None else strip[:strip_rows]
    strip_html = ""
    if strip:
        strip_html = (
            '<div class="sec-h slim"><span class="dot lst"></span><h2>Recently listed · NSE</h2>'
            f'<span class="rule"></span><span class="num">{len(strip)}</span></div>'
            '<div class="rows">' + "".join(_strip_row(r, i) for i, r in enumerate(strip)) + "</div>")

    stamps = []
    if ds.subscription_timestamp:
        stamps.append(f"Subscription {_e(ds.subscription_timestamp)}")
    if ds.gmp_timestamp:
        stamps.append(f"GMP {_e(ds.gmp_timestamp)}")
    cls = ' class="stale"' if subscription_stale_date(ds) else ""
    stamp_html = f'<div{cls}>{" &nbsp;·&nbsp; ".join(stamps)}</div>' if stamps else "<div></div>"

    warn_html = ""
    if ds.warnings:
        items = "<br>".join(_e(w) for w in ds.warnings[:4])
        warn_html = f'<div class="warn"><div class="wl">Data notes</div>{items}</div>'

    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>{font_face_css()}{CSS}</style></head>
<body><div class="sheet {" ".join(f"t{k}" for k in range(3, tier + 1)) if tier >= 4 else f"t{tier}"}">
  <div class="band">
    <div><div class="eyebrow">Daily update · Mainboard</div><h1>IPO Watch</h1></div>
    <div class="when"><span class="num">{_e(date_txt)}</span><small>{_e(run_time_label(ds))}</small></div>
  </div>
  <main>
    <div class="glance" data-verify="glance">{_e(glance_text(ds))}</div>
    {_section("Open now", "open", open_rows, "No Mainboard IPOs are open today.", len(ds.open_ipos))}
    {_section("Upcoming", "up", up_rows, "No Mainboard IPOs are scheduled yet.", len(ds.upcoming_ipos))}
    {await_html}
    {strip_html}
    {_context_strip(ds)}
    <div class="ftr">
      {warn_html}
      <div class="legend"><span>GMP = Grey Market Premium</span><span>High GMP = above {GMP_HIGHLIGHT_THRESHOLD_PCT:g}%</span><span>▲/▼ = change since our previous update</span>{"<span>Awaiting listing = closed, GMP above " + f"{GMP_HIGHLIGHT_THRESHOLD_PCT:g}" + "%</span>" if ds.awaiting else ""}{"<span>Listed = issue to first-day open · Day 1 = open to close · GMP said = last reported</span>" if strip else ""}</div>
      <div class="legend"><span>GMP % on upper price band</span><span>{"GMP: unofficial, via IPOGyan · not exchange or SEBI data · not advice" if ds.gmp_source == "IPOGyan" else "GMP is unofficial and can change before listing"}</span></div>
      <div class="src"><div>Source: <b>{_e("IPOGyan · IPOWatch" if ds.gmp_source == "IPOGyan" else SOURCE_NAME)}</b></div>{_brand_html()}{stamp_html}</div>
    </div>
  </main>
</div></body></html>"""


def _sv_class(p) -> str:
    return "flat" if p is None or p == 0 else ("up" if p > 0 else "down")


def _strip_row(r, idx: int) -> str:
    """One slim line per recent listing: name, date, listing gain, day 1, GMP said."""
    k = f"rl{idx}"
    gmp = (f'<div class="lm"><span class="fl">GMP said</span>'
           f'<span class="sv neutral num" data-verify="{k}.gmp">{_e(r.gmp_said_pct_text)}</span></div>'
           if r.gmp_said_pct_text else "")
    return f"""
    <div class="lrow">
      <div class="lname"><span class="nm" data-verify="{k}.name">{_e(r.name)}</span>
        <span class="flag" data-verify="{k}.date">{_e(r.listing_date.strftime("%d %b"))}</span></div>
      <div class="lm"><span class="fl">Listed</span><span class="sv {_sv_class(r.listing_gain_pct)} num" data-verify="{k}.gain">{_e(r.listing_gain_text)}</span></div>
      <div class="lm"><span class="fl">Day 1</span><span class="sv {_sv_class(r.day1_pct)} num" data-verify="{k}.day1">{_e(r.day1_text)}</span></div>
      {gmp}
    </div>"""


def _listing_row(r, idx: int) -> str:
    k = f"l{idx}"
    gain = r.listing_gain_pct
    gcls = "pct num flat" if gain is None or gain == 0 else ("pct num" if gain > 0 else "pct num neg")
    d1 = r.day1_pct
    dcls = "flat" if d1 is None or d1 == 0 else ("up" if d1 > 0 else "down")
    fine = ""
    if r.gmp_said_text:
        extra = [_field("GMP said", r.gmp_said_text, f"{k}.gmp", False)]
        if r.gap_text:
            extra.append(_field("Gap", r.gap_text, f"{k}.gap", False))
        fine = f'<div class="fine">{"".join(extra)}</div>'
    return f"""
    <div class="row">
      <div>
        <div class="nmrow"><span class="nm" data-verify="{k}.name">{_e(r.name)}</span>
          <span class="flag" data-verify="{k}.symbol">{_e(r.symbol)}</span></div>
        <div class="sub">{_field("Issue", r.issue_text, f"{k}.issue", False)}{_field("Open", r.open_text, f"{k}.open", False)}{_field("Close", r.close_text, f"{k}.close", False)}</div>{fine}
      </div>
      <div class="gmp">
        <span class="lab">At listing</span>
        <span class="{gcls}" data-verify="{k}.gain">{_e(r.listing_gain_text)}</span>
        <div class="gmp2"><span class="rs">Day 1</span><span class="tr {dcls}" data-verify="{k}.day1">{_e(r.day1_text)}</span></div>
      </div>
    </div>"""


def build_listing_html(results: list, run_date, tier: int = 0) -> str:
    """The listing-day scorecard card, in the same house style as the daily image."""
    date_txt = run_date.strftime("%d %b %Y") if run_date else ""
    rows = "".join(_listing_row(r, i) for i, r in enumerate(results))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>{font_face_css()}{CSS}</style></head>
<body><div class="sheet {" ".join(f"t{k}" for k in range(3, tier + 1)) if tier >= 4 else f"t{tier}"}">
  <div class="band">
    <div><div class="eyebrow">Listing day · NSE</div><h1>Listing Scorecard</h1></div>
    <div class="when"><span class="num">{_e(date_txt)}</span><small>Actual vs GMP</small></div>
  </div>
  <main>
    <div class="glance" data-verify="glance">{_e(listing_glance_text(results))}</div>
    <div class="sec-h"><span class="dot open"></span><h2>Listed today</h2><span class="rule"></span><span class="num">{len(results)}</span></div>
    <div class="rows lcard">{rows}</div>
    <div class="ftr">
      <div class="legend"><span>Issue = NSE base price</span><span>Listing gain = issue to first-day open</span><span>Day 1 = open to close</span></div>
      <div class="legend"><span>Gap = listing gain minus the GMP % last reported</span><span>GMP is unofficial</span></div>
      <div class="src"><div>Prices: <b>NSE</b> · GMP: <b>as we reported it</b></div>{_brand_html()}<div></div></div>
    </div>
  </main>
</div></body></html>"""


def build_week_html(wa, run_date, tier: int = 0) -> str:
    """The Week-Ahead card: one card per day, the date as the hero, the deadline in amber."""
    days_html = ""
    for i, day in enumerate(wa.days):
        groups = ""
        for g, grp in enumerate(day.groups):
            key = f"d{i}g{g}"
            if grp.kind in ("allot", "list"):
                body = '<div class="wkinline">' + "".join(
                    f'<span class="nm" data-verify="{key}e{j}.name">{_e(e.name)}</span>' for j, e in enumerate(grp.events)) + "</div>"
            else:
                body = '<div class="wkrows">' + "".join(
                    f'<div class="wkrow"><span class="nm" data-verify="{key}e{j}.name">{_e(e.name)}</span>'
                    f'<span class="dt" data-verify="{key}e{j}.detail">{_e(e.detail)}</span></div>' for j, e in enumerate(grp.events)) + "</div>"
            groups += (f'<div class="wkgrp k-{grp.kind}"><div class="gl"><i class="gd"></i>'
                       f'<span data-verify="{key}.kind">{_e(grp.label)}</span></div>{body}</div>')
        tag = f'<span class="tag" data-verify="d{i}.tag">{_e(day.tag)}</span>' if day.tag else ""
        urgent = " deadline" if any(grp.kind == "close" for grp in day.groups) else ""
        days_html += (f'<div class="wkcard{urgent}"><div class="wkrail"><span class="dow" data-verify="d{i}.dow">{_e(day.date.strftime("%a"))}</span>'
                      f'<span class="dd num" data-verify="d{i}.date">{_e(day.date.strftime("%d"))}</span>'
                      f'<span class="dmon" data-verify="d{i}.mon">{_e(day.date.strftime("%b"))}</span>{tag}</div>'
                      f'<div class="wkbody">{groups}</div></div>')
    date_txt = run_date.strftime("%d %b %Y") if run_date else ""
    body = days_html or '<div class="empty">No Mainboard IPO dates fall in the next 7 days.</div>'
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>{font_face_css()}{CSS}</style></head>
<body><div class="sheet {" ".join(f"t{k}" for k in range(3, tier + 1)) if tier >= 4 else f"t{tier}"}">
  <div class="band">
    <div><div class="eyebrow">Plan your week · Mainboard</div><h1>Week Ahead</h1></div>
    <div class="when"><span class="num" data-verify="wk.title">{_e(wa.title)}</span><small>Issued {_e(date_txt)}</small></div>
  </div>
  <main>
    {body}
    <div class="ftr">
      <div class="legend"><span>Last day to apply = the final day bids are accepted</span><span>Dates can change; NSE's date wins for listings</span></div>
      <div class="legend"><span>Includes allotment and listing dates of IPOs that closed in the last 7 days</span><span>Not investment advice</span></div>
      <div class="src"><div>Source: <b>{_e(wa.source)}</b></div>{_brand_html()}<div></div></div>
    </div>
  </main>
</div></body></html>"""


_LAST: dict = {"tier": 0, "width": CARD_W, "height": 0, "listings": 0}


def last_render_info() -> dict:
    """Layout tier, CSS-pixel size and whether the listings strip made it in."""
    return dict(_LAST)


def _render(candidates, out_path: str, scale: int = 2):
    """Render the first candidate that fits 4:5 (else the last, tightest one) and
    read every figure back out of the live DOM.

    `candidates` is a list of (meta, html_builder) in order of preference.
    Returns (rendered, meta, height)."""
    from playwright.sync_api import sync_playwright

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    html_path = os.path.splitext(out_path)[0] + ".html"
    kwargs = {"args": ["--no-sandbox", "--disable-dev-shm-usage",
                       "--force-color-profile=srgb", "--font-render-hinting=none"]}
    if CHROMIUM_PATH and os.path.exists(CHROMIUM_PATH):
        kwargs["executable_path"] = CHROMIUM_PATH

    with sync_playwright() as p:
        browser = p.chromium.launch(**kwargs)
        page = browser.new_page(viewport={"width": CARD_W, "height": 800},
                                device_scale_factor=scale)
        for n, (meta, build) in enumerate(candidates):
            html_doc = build()
            page.set_content(html_doc, wait_until="load")
            page.wait_for_timeout(300)
            height = page.eval_on_selector(".sheet", "e => Math.ceil(e.getBoundingClientRect().height)")
            if height <= MAX_H or n == len(candidates) - 1:
                break
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(html_doc)
        rendered = page.eval_on_selector_all(
            "[data-verify]",
            "els => Object.fromEntries(els.map(e => [e.dataset.verify, e.textContent.trim()]))",
        )
        # Shoot the sheet element, not the page: the card then crops exactly
        # to its content instead of being padded out to the viewport height.
        page.locator(".sheet").screenshot(path=out_path)
        browser.close()
    return rendered, meta, height


def render_png(ds: Dataset, out_path: str, scale: int = 2) -> tuple[str, dict[str, str]]:
    """Render the daily creative. Returns (png_path, rendered) where `rendered`
    maps each data-verify key to the text actually painted on the image;
    verify.py compares that against the dataset before the PNG is accepted.

    Preference order: roomiest layout tier with the Recently-listed strip, then
    denser tiers with it, and only if none fits 4:5 the same tiers without it
    (the listings are then still in the text report)."""
    n_strip = len(strip_listings(ds.recent_listings, ds.run_date))
    variants = [(n, t) for n in range(n_strip, 0, -1) for t in TIERS]
    variants += [(0, t) for t in TIERS]
    candidates = [((n, t), (lambda n=n, t=t: build_html(ds, t, n))) for n, t in variants]
    rendered, (n, tier), height = _render(candidates, out_path, scale)
    _LAST.update(tier=tier, width=CARD_W, height=height, listings=n)
    return out_path, rendered


def render_week_png(wa, run_date, out_path: str, scale: int = 2) -> tuple[str, dict[str, str]]:
    """Render the Week-Ahead card (checked by verify.check_week)."""
    candidates = [(t, (lambda t=t: build_week_html(wa, run_date, t))) for t in TIERS]
    rendered, tier, height = _render(candidates, out_path, scale)
    _LAST.update(tier=tier, width=CARD_W, height=height, listings=0)
    return out_path, rendered


def render_listing_png(results: list, run_date, out_path: str,
                       scale: int = 2) -> tuple[str, dict[str, str]]:
    """Render the listing-day scorecard card (checked by verify.check_listing)."""
    candidates = [(t, (lambda t=t: build_listing_html(results, run_date, t))) for t in TIERS]
    rendered, tier, height = _render(candidates, out_path, scale)
    _LAST.update(tier=tier, width=CARD_W, height=height, listings=0)
    return out_path, rendered
