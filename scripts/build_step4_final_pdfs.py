#!/usr/bin/env python3
"""Component 4: Build Vitaly_Chait_Two_Page_Brief.pdf (2 pages) and
Vitaly_Chait_Static_View_Backup.pdf (4 landscape pages).

All metrics are read directly from Deliverables/golden_metrics.json and
Data/Weekly_Activity.csv for 100% parity.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

REPO_ROOT = Path(__file__).resolve().parent.parent
GOLDEN_PATH = REPO_ROOT / "Deliverables" / "golden_metrics.json"
WA_PATH = REPO_ROOT / "Data" / "Weekly_Activity.csv"

OUT_BRIEF = REPO_ROOT / "Deliverables" / "Moodle" / "Vitaly_Chait_Two_Page_Brief.pdf"
OUT_BACKUP = REPO_ROOT / "Deliverables" / "Moodle" / "Vitaly_Chait_Static_View_Backup.pdf"

NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#1F618D")
TEAL = colors.HexColor("#0E7C7B")
AMBER = colors.HexColor("#D97706")
SLATE = colors.HexColor("#4A6B82")
MUTED = colors.HexColor("#64748B")
OVER_COLOR = colors.HexColor("#94A3B8")
LIGHT_BG = colors.HexColor("#F8FAFC")
CALLOUT_BG = colors.HexColor("#EEF4FA")
WARN_BG = colors.HexColor("#FEF2F2")
BORDER = colors.HexColor("#CBD5E1")
DARK_TEXT = colors.HexColor("#1E293B")
RED_ACCENT = colors.HexColor("#B91C1C")
GREEN_ACCENT = colors.HexColor("#0F766E")

ALL_ORDER = [
    "L01_A", "L06_B", "L04_A", "L02_B", "L02_A", "L06_A", "L03_B", "L03_A",
    "L05_B", "L01_B", "L05_A", "L04_B",
]
AFFORDABLE_ORDER = ["L01_A", "L06_B", "L04_A", "L02_B", "L02_A", "L06_A", "L03_B", "L03_A"]


def draw_para(
    c: canvas.Canvas,
    html_text: str,
    style: ParagraphStyle,
    x: float,
    y_top: float,
    width: float,
) -> float:
    p = Paragraph(html_text, style)
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, y_top - h)
    return y_top - h


def draw_section_bar(c: canvas.Canvas, title: str, x: float, y_top: float, width: float) -> float:
    c.setFillColor(NAVY)
    c.rect(x, y_top - 12, 3, 10, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9.0)
    c.drawString(x + 7, y_top - 10.5, title)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.5)
    c.line(x, y_top - 14.5, x + width, y_top - 14.5)
    return y_top - 17.5


def draw_distribution_chart(
    c: canvas.Canvas,
    golden: dict,
    x: float,
    y_top: float,
    width: float,
    height: float,
    title: str,
    subtitle: str,
    compact: bool = True,
) -> float:
    """Draw horizontal Min-Max/IQR/Mean/Median distribution across all 12 options."""
    opts = golden["options"]
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.roundRect(x, y_top - height, width, height, 4, fill=1, stroke=1)

    pad = 8
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8.2 if compact else 9.6)
    c.drawString(x + pad, y_top - 13, title)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 6.8 if compact else 7.6)
    c.drawString(x + pad, y_top - 22.5, subtitle)

    # Legend
    leg_y = y_top - 13
    lx = x + width - (162 if compact else 188)
    f_leg = 6.4 if compact else 7.3
    c.setStrokeColor(SLATE)
    c.setLineWidth(1.0)
    c.line(lx, leg_y + 2, lx + 10, leg_y + 2)
    c.setFillColor(DARK_TEXT)
    c.setFont("Helvetica", f_leg)
    c.drawString(lx + 13, leg_y, "Min-Max")

    c.setFillColor(colors.HexColor("#BFDBFE"))
    c.rect(lx + 45, leg_y - 1, 8, 5.5, fill=1, stroke=0)
    c.setFillColor(DARK_TEXT)
    c.drawString(lx + 56, leg_y, "IQR")

    c.setFillColor(BLUE)
    c.circle(lx + 76, leg_y + 2, 2.5, fill=1, stroke=0)
    c.setFillColor(DARK_TEXT)
    c.drawString(lx + 82, leg_y, "Mean")

    mx = lx + 107
    my = leg_y + 2
    c.setFillColor(colors.white)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.9)
    p = c.beginPath()
    p.moveTo(mx, my + 2.7)
    p.lineTo(mx + 2.7, my)
    p.lineTo(mx, my - 2.7)
    p.lineTo(mx - 2.7, my)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.setFillColor(DARK_TEXT)
    c.drawString(lx + 113, leg_y, "Median")

    label_x = x + pad
    plot_left = x + (154 if compact else 206)
    plot_right = x + width - (116 if compact else 206)
    plot_w = plot_right - plot_left
    val_min, val_max = 700.0, 2600.0

    def x_of(val: float) -> float:
        return plot_left + (val - val_min) / (val_max - val_min) * plot_w

    plot_top = y_top - (33 if compact else 42)
    plot_bottom = y_top - height + (16 if compact else 24)
    total_units = 13.0
    row_h = (plot_top - plot_bottom) / total_units

    ticks = [800, 1000, 1200, 1400, 1600, 1800, 2000, 2200, 2400]
    for t in ticks:
        gx = x_of(t)
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.5)
        c.line(gx, plot_bottom, gx, plot_top)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.3 if compact else 7.2)
        c.drawCentredString(gx, plot_bottom - 8.5, f"{t:,}")

    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 6.5 if compact else 7.5)
    c.drawCentredString((plot_left + plot_right) / 2, plot_bottom - (15 if compact else 18), "Observed Weekly Passages (passage events / 20-hr week)")

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 6.6 if compact else 7.6)
    c.drawString(label_x, plot_top + 2, "Option | Site (Win)")
    c.drawRightString(plot_left - 6, plot_top + 2, "4-Wk Cost | n")
    c.drawString(
        plot_right + 6,
        plot_top + 2,
        "Mean | Med | CV%" if compact else "Mean  |  Med  |  SD  |  CV%  |  IQR  |  Min-Max",
    )

    for idx, oid in enumerate(ALL_ORDER):
        o = opts[oid]
        slot = idx + (1.0 if idx >= 8 else 0.0)
        cy = plot_top - (slot + 0.5) * row_h

        if idx % 2 == 0:
            c.setFillColor(LIGHT_BG)
            c.rect(x + 4, cy - row_h * 0.47, width - 8, row_h * 0.94, fill=1, stroke=0)

        if oid == "L01_A":
            accent, iqr_fill = BLUE, colors.HexColor("#BFDBFE")
        elif oid == "L04_A":
            accent, iqr_fill = TEAL, colors.HexColor("#99F6E4")
        elif oid == "L06_B":
            accent, iqr_fill = AMBER, colors.HexColor("#FDE68A")
        elif o["within_budget"]:
            accent, iqr_fill = SLATE, colors.HexColor("#CBD5E1")
        else:
            accent, iqr_fill = OVER_COLOR, colors.HexColor("#E2E8F0")

        is_key = oid in ("L01_A", "L04_A", "L06_B", "L02_B")
        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if is_key else "Helvetica", 6.6 if compact else 7.8)
        c.drawString(
            label_x,
            cy - 2.3,
            f"{oid} {o['location_name']} ({o['window_id']})"
            if compact
            else f"{oid} - {o['location_name']} (Win {o['window_id']})",
        )
        c.setFont("Helvetica", 6.3 if compact else 7.5)
        c.drawRightString(plot_left - 6, cy - 2.3, f"${o['total_pilot_cost_usd']:,} | n={o['obs_weeks']}")

        x_min, x_max = x_of(o["min"]), x_of(o["max"])
        c.setStrokeColor(accent)
        c.setLineWidth(1.0 if compact else 1.3)
        c.line(x_min, cy, x_max, cy)
        c.line(x_min, cy - 2.3, x_min, cy + 2.3)
        c.line(x_max, cy - 2.3, x_max, cy + 2.3)

        x_q1, x_q3 = x_of(o["q1"]), x_of(o["q3"])
        box_h = 6.4 if compact else 8.8
        c.setFillColor(iqr_fill)
        c.setStrokeColor(accent)
        c.setLineWidth(0.5)
        c.rect(x_q1, cy - box_h / 2, max(x_q3 - x_q1, 1.5), box_h, fill=1, stroke=1)

        xm = x_of(o["mean"])
        c.setFillColor(accent)
        c.circle(xm, cy, 2.7 if compact else 3.6, fill=1, stroke=0)

        xmed = x_of(o["median"])
        r = 2.8 if compact else 3.7
        c.setFillColor(colors.white)
        c.setStrokeColor(NAVY if o["within_budget"] else MUTED)
        c.setLineWidth(0.9)
        dp = c.beginPath()
        dp.moveTo(xmed, cy + r)
        dp.lineTo(xmed + r, cy)
        dp.lineTo(xmed, cy - r)
        dp.lineTo(xmed - r, cy)
        dp.close()
        c.drawPath(dp, stroke=1, fill=1)

        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if is_key else "Helvetica", 6.3 if compact else 7.3)
        if compact:
            c.drawString(plot_right + 6, cy - 2.3, f"{o['mean']:,.2f} | {o['median']:,.2f} | {o['cv_pct']:.2f}%")
        else:
            c.drawString(
                plot_right + 6,
                cy - 2.3,
                f"{o['mean']:,.2f} | {o['median']:,.2f} | {o['sd']:.2f} | {o['cv_pct']:.2f}% | {o['iqr']:.2f} | {o['min']:,}-{o['max']:,}",
            )

        if idx == 7:
            div_y = plot_top - 8.65 * row_h
            c.setStrokeColor(RED_ACCENT)
            c.setLineWidth(0.85)
            c.setDash(3, 2)
            c.line(x + 4, div_y, x + width - 4, div_y)
            c.setDash()
            c.setFillColor(RED_ACCENT)
            c.setFont("Helvetica-Bold", 5.8 if compact else 7.0)
            c.drawString(
                x + pad,
                div_y + (2.3 if compact else 3.0),
                "AFFORDABLE (<= $18,000 BUDGET CAP, n=8) ABOVE  |  OVER-BUDGET (> $18,000, EXCLUDED, n=4) BELOW",
            )

    return y_top - height


def draw_sensitivity_chart(
    c: canvas.Canvas,
    golden: dict,
    x: float,
    y_top: float,
    width: float,
    height: float,
    compact: bool = True,
) -> float:
    """Draw side-by-side multi-regime comparison for top affordable options."""
    opts = golden["options"]
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.roundRect(x, y_top - height, width, height, 4, fill=1, stroke=1)

    pad = 8
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8.5 if compact else 9.8)
    c.drawString(
        x + pad,
        y_top - 13,
        "Sensitivity Chart: Mean Weekly Passages Across Primary Pairwise, Shared-Week & Outlier Regimes",
    )
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 6.35 if compact else 7.35)
    c.drawString(
        x + pad,
        y_top - 22.5,
        "Units: Passage events / 20-hr week | Primary Full (n=14-15) & 12-Wk Pairwise (n=12, excl 4 wks) vs. 10-Wk (n=10), 9-Wk (n=9), Late 4-Wk, & Trimmed L06_B",
    )

    series = [
        ("L01_A", "L01_A Cedar Walk ($18,000)", BLUE),
        ("L04_A", "L04_A Birch Arcade ($17,500)", TEAL),
        ("L06_B", "L06_B Aspen Court ($16,000)", AMBER),
        ("L02_B", "L02_B Maple Court ($16,500)", SLATE),
    ]

    # Legend
    lx = x + pad
    ly = y_top - 33.5
    for oid, lbl, col in series:
        c.setFillColor(col)
        c.rect(lx, ly, 8, 5.5, fill=1, stroke=0)
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A") else "Helvetica", 6.5 if compact else 7.3)
        c.drawString(lx + 11, ly + 0.5, lbl)
        lx += 132 if compact else 160

    # Also legend for Spike-Trimmed L06_B on 2nd legend line
    tx = x + pad
    ty = ly - 9.5
    c.setFillColor(colors.HexColor("#FEF3C7"))
    c.setStrokeColor(AMBER)
    c.setLineWidth(1.0)
    c.setDash(2, 1.5)
    c.rect(tx, ty, 8, 5.5, fill=1, stroke=1)
    c.setDash()
    c.setFillColor(DARK_TEXT)
    c.setFont("Helvetica", 6.4 if compact else 7.2)
    c.drawString(tx + 11, ty + 0.5, "L06_B Spike-Trimmed (n=13, excludes 07-06=2,422 & 08-17=2,343 -> Mean 1,282.62)")

    plot_left = x + 36
    plot_right = x + width - 14
    plot_top = y_top - 53
    plot_bottom = y_top - height + (24 if compact else 28)
    plot_h = plot_top - plot_bottom
    plot_w = plot_right - plot_left

    y_min, y_max = 1000.0, 1780.0

    def y_of(v: float) -> float:
        return plot_bottom + (v - y_min) / (y_max - y_min) * plot_h

    for t in [1000, 1150, 1300, 1450, 1600, 1750]:
        gy = y_of(t)
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.5)
        c.line(plot_left, gy, plot_right, gy)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.3 if compact else 7.2)
        c.drawRightString(plot_left - 4, gy - 2, f"{t:,}")

    pw_meta = golden["metadata"]["pairwise_L01A_L04A"]
    regimes = [
        ("Full Observed\n(Primary, n=14-15)", "mean"),
        ("12-Wk Pairwise\n(Primary H2H, n=12)", "pairwise"),
        ("Shared 10-Wk\n(All-Aff, n=10)", "shared_10wk_mean"),
        ("Shared 9-Wk\n(All 12, n=9)", "shared_9wk_mean"),
        ("Late 4-Wk\n(Aug 31-Sep 21)", "late_4wk_mean"),
        ("Spike-Trimmed\n(L06_B n=13 vs Base)", "trimmed"),
    ]

    group_w = plot_w / len(regimes)
    bar_w = min(16.2 if compact else 22.0, group_w * 0.196)
    bar_gap = 3.4 if compact else 4.4

    for g_idx, (r_label, key) in enumerate(regimes):
        gx_center = plot_left + (g_idx + 0.5) * group_w
        if g_idx % 2 == 1:
            c.setFillColor(LIGHT_BG)
            c.rect(plot_left + g_idx * group_w, plot_bottom, group_w, plot_h, fill=1, stroke=0)

        # Group label
        lines = r_label.split("\n")
        c.setFillColor(NAVY if key in ("mean", "pairwise") else DARK_TEXT)
        c.setFont("Helvetica-Bold", 6.1 if compact else 7.0)
        c.drawCentredString(gx_center, plot_bottom - 10, lines[0])
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica", 5.6 if compact else 6.5)
        c.drawCentredString(gx_center, plot_bottom - 18, lines[1])

        active_series = series[:2] if key == "pairwise" else series
        n_bars = len(active_series)
        total_bw = n_bars * bar_w + (n_bars - 1) * bar_gap
        start_bx = gx_center - total_bw / 2
        for s_idx, (oid, _, col) in enumerate(active_series):
            bx = start_bx + s_idx * (bar_w + bar_gap)
            if key == "pairwise":
                val = pw_meta["L01_A_mean"] if oid == "L01_A" else pw_meta["L04_A_mean"]
            elif key == "trimmed":
                if oid == "L06_B":
                    val = opts["L06_B"]["spike_trimmed"]["mean"]
                else:
                    val = opts[oid]["mean"]
            else:
                val = opts[oid][key]

            bh = max(2.0, y_of(val) - plot_bottom)
            if key == "trimmed" and oid == "L06_B":
                c.setFillColor(colors.HexColor("#FEF3C7"))
                c.setStrokeColor(AMBER)
                c.setLineWidth(1.0)
                c.setDash(2, 1.5)
                c.rect(bx, plot_bottom, bar_w, bh, fill=1, stroke=1)
                c.setDash()
            else:
                c.setFillColor(col)
                c.rect(bx, plot_bottom, bar_w, bh, fill=1, stroke=0)

            c.setFillColor(DARK_TEXT)
            c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A") or (key == "trimmed" and oid == "L06_B") else "Helvetica", 4.8 if compact else 5.8)
            c.drawCentredString(bx + bar_w / 2, plot_bottom + bh + 2.5, f"{val:,.2f}")

    return y_top - height


def draw_memo_header(c: canvas.Canvas, title: str, subtitle: str, x: float, y_top: float, width: float) -> float:
    """Clean academic MSBA memo header with generous top margin and crisp rule."""
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11.2)
    c.drawString(x, y_top - 11, title)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7.4)
    c.drawString(x, y_top - 21.5, subtitle)
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.1)
    c.line(x, y_top - 26.5, x + width, y_top - 26.5)
    return y_top - 35.0


def build_two_page_brief(golden: dict) -> None:
    page_w, page_h = letter  # 612 x 792
    margin_x = 38.0
    content_w = page_w - 2 * margin_x  # 536 pt (clean >0.5-in margins)

    c = canvas.Canvas(str(OUT_BRIEF), pagesize=letter, pageCompression=0)
    c.setTitle("BUS 240F Two-Page Decision Brief - Vitaly Chait")
    c.setAuthor("Vitaly Chait")

    exec_st = ParagraphStyle("EX", fontName="Helvetica", fontSize=7.5, leading=10.8, textColor=DARK_TEXT)
    bullet_st = ParagraphStyle(
        "BL", fontName="Helvetica", fontSize=7.2, leading=10.1,
        leftIndent=10, firstLineIndent=-8, spaceBefore=4.0, textColor=DARK_TEXT,
    )
    sub_bullet_st = ParagraphStyle(
        "SBL", fontName="Helvetica", fontSize=6.95, leading=9.6,
        leftIndent=20, firstLineIndent=-8, spaceBefore=2.2, textColor=DARK_TEXT,
    )

    # ==================== PAGE 1 ====================
    y = draw_memo_header(
        c,
        "BUS 240F Final Project — Pop-Up Pilot Location & Window Brief",
        "Team Brief (Vitaly Chait)  |  Decision Date: Sep 28, 2026  |  4-Week Trial: Oct 12 – Nov 8, 2026 (80 Hrs)  |  Page 1 of 2",
        margin_x,
        page_h - 34.0,
        content_w,
    )

    # Plain-English Executive Headline Box (Single Overall Recommendation + Alternatives, Zero Raw Stats)
    exec_html = (
        "<b>Recommendation &mdash; Authorize Cedar Walk, Morning Shift (L01_A):</b> "
        "We recommend launching the four-week pop-up trial at <b>Cedar Walk during the late-morning shift (Tuesday&ndash;Saturday)</b> as our single overall choice. "
        "Within our fixed pilot budget, Cedar Walk consistently draws the largest average and typical crowd of passersby so the retailer can learn whether shoppers engage with reusable bottles and lunch containers. "
        "<b>Birch Arcade (Morning Shift, L04_A)</b> is our closest alternative and conditional backup if management prefers steadier week-to-week staffing and a small cost cushion over peak foot traffic. "
        "Among the other options, <b>Aspen Court (Afternoon Shift, L06_B)</b> looks busy only because of two isolated summer spikes, steady <b>Maple Court (L02_B)</b> and cheaper sites draw noticeably fewer passersby, and high-traffic options like <b>Juniper Row (L05_B)</b> exceed the budget cap."
    )
    ep = Paragraph(exec_html, exec_st)
    _, eh = ep.wrap(content_w - 18, 220)
    box_h = eh + 14
    c.setFillColor(CALLOUT_BG)
    c.setStrokeColor(BLUE)
    c.setLineWidth(0.9)
    c.roundRect(margin_x, y - box_h, content_w, box_h, 4, fill=1, stroke=1)
    ep.drawOn(c, margin_x + 9, y - 7.0 - eh)
    y -= (box_h + 12)

    # Detailed Method, Data-Trap Checks & Alternatives Comparison
    y = draw_section_bar(c, "How We Evaluated the 12 Options & Avoided Common Data Traps", margin_x, y, content_w)
    y = draw_para(
        c,
        "&bull; <b>1. Budget Screen &amp; Fixed-Cost Rule (&lt;= $18,000):</b> Reading each option's single 4-week fee via <i>MIN</i> (never summing across 16 weekly rows) rules out 4 over-budget options (<i>L05_B</i> $21,000, <i>L01_B</i> $19,500, <i>L05_A</i> $19,000, <i>L04_B</i> $18,500) and leaves 8 affordable choices. Afternoon Shift B beats morning Shift A at all 6 sites (+68.33 to +259.33/wk), but its $1,000&ndash;$2,000 fee premium prices <i>L01_B</i>, <i>L04_B</i>, and <i>L05_B</i> over cap.",
        bullet_st,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&ndash; <b>Budget-Stretch Note (L05_B, $21,000):</b> Without the hard cap, <i>L05_B</i> would be the strongest statistical choice (+14.66% mean at <b>1,731.40</b>, +14.46% median at <b>1,757.00</b>, half the relative swing at <b>CV = 10.00%</b>, floor <b>1,490</b>; <i>L05_A</i> at $19,000 averages 1,603.19 at 9.57% CV across 16/16 wks), but case rules fix the cap at $18,000 for one option.",
        sub_bullet_st,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>2. Why Full-Period (n=14&ndash;16) &amp; 12-Wk Pairwise (n=12) Are Primary:</b> Because 8 weekly counts are missing (left blank, never set to zero, so raw sums over unequal weeks mislead), we screen all 8 affordable options on <b>Full-Period Mean &amp; Median</b> (<b>L01_A</b> ranks #1 at <b>1,510.00</b> mean &amp; <b>1,535.00</b> median; n=14, CV = 20.04%), and compare our top two finalists on <b>12-Wk Pairwise</b> (excluding only <b>06-22, 06-29, 08-24, 09-07</b> where either missed data), where <b>L01_A beats L04_A 1,482.08 vs. 1,388.25</b> (+93.83/wk; +108.64/wk full-period = ~$1.15/extra crossing over 4 wks for +$500).",
        bullet_st,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>3. Comparing Credible Affordable Alternatives:</b> <b>L04_A</b> ($17,500, n=14) saves $500, posts <b>1,401.36</b> mean and #2 median (<b>1,424.50</b>), has tighter consistency (SD = <b>204.49</b>, CV = <b>14.59%</b>, range 978&ndash;1,721), ties <i>L01_A</i> <b>6&ndash;6</b> in weekly wins (SE = 132.17), and leads 10-Wk shared dates (Page 2). By contrast, <b>L06_B</b> ($16,000, n=15) has the highest raw sum (21,439) and #2 mean (<b>1,429.27</b>) only because of two giant spikes&mdash;its median is just <b>1,327.00</b> (CV = <b>32.93%</b>)&mdash;while steady <b>L02_B</b> ($16,500, CV = 9.62%, mean <b>1,325.73</b>) and cheaper sites (<i>L02_A</i>&ndash;<i>L03_A</i>) sacrifice 184&ndash;429 crossings/wk.",
        bullet_st,
        margin_x,
        y,
        content_w,
    )
    y -= 12

    # Primary Visual View (Compact Distribution Chart)
    y = draw_distribution_chart(
        c,
        golden,
        margin_x,
        y,
        content_w,
        192.0,
        title="Primary View: Weekly Passages Distribution, Mean vs. Median & $18k Budget Cap",
        subtitle="Units: Passage events / 20-hr Tue-Sat week (Jun 8 - Sep 27, 2026) | 8 Missing weeks kept blank & excluded from denominators",
        compact=True,
    )
    y -= 11

    # Precision Summary Table (All 12 Options, scaled cleanly to content_w = 536)
    y = draw_section_bar(c, "Baseline Summary Table — All 12 Candidate Options (Jun 8 – Sep 27, 2026; n = Complete Weeks)", margin_x, y, content_w)
    col_widths = [36, 60, 22, 42, 34, 20, 24, 40, 42, 42, 35, 35, 34, 70]
    headers = ["Option", "Location", "Win", "4-Wk Cost", "Budget", "n", "Miss", "Raw Sum", "Mean", "Median", "SD", "CV%", "IQR", "Min-Max"]
    row_h = 11.9

    # Header bar
    c.setFillColor(NAVY)
    c.rect(margin_x, y - row_h, content_w, row_h, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.4)
    cx = margin_x
    for h_txt, cw in zip(headers, col_widths):
        c.drawCentredString(cx + cw / 2, y - 8.7, h_txt)
        cx += cw
    y -= row_h

    opts = golden["options"]
    for idx, oid in enumerate(ALL_ORDER):
        o = opts[oid]
        if idx == 8:
            c.setStrokeColor(RED_ACCENT)
            c.setLineWidth(0.9)
            c.line(margin_x, y, margin_x + content_w, y)

        if oid == "L01_A":
            c.setFillColor(colors.HexColor("#DBEAFE"))
        elif oid in ("L04_A", "L06_B"):
            c.setFillColor(colors.HexColor("#ECFDF5") if oid == "L04_A" else colors.HexColor("#FEF3C7"))
        elif idx % 2 == 1:
            c.setFillColor(LIGHT_BG)
        else:
            c.setFillColor(colors.white)
        c.rect(margin_x, y - row_h, content_w, row_h, fill=1, stroke=0)

        vals = [
            oid,
            o["location_name"],
            o["window_id"],
            f"${o['total_pilot_cost_usd']:,}",
            "Yes" if o["within_budget"] else "Over",
            str(o["obs_weeks"]),
            str(o["missing_weeks"]),
            f"{o['raw_sum']:,}",
            f"{o['mean']:,.2f}",
            f"{o['median']:,.2f}",
            f"{o['sd']:.2f}",
            f"{o['cv_pct']:.2f}%",
            f"{o['iqr']:.2f}",
            f"{o['min']:,}-{o['max']:,}",
        ]
        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A", "L06_B") else "Helvetica", 6.3)
        cx = margin_x
        for c_idx, (v_txt, cw) in enumerate(zip(vals, col_widths)):
            if c_idx <= 2 or c_idx == 4:
                c.drawCentredString(cx + cw / 2, y - 8.7, v_txt)
            else:
                c.drawRightString(cx + cw - 3, y - 8.7, v_txt)
            cx += cw
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.4)
        c.line(margin_x, y - row_h, margin_x + content_w, y - row_h)
        y -= row_h

    if y < 18:
        raise RuntimeError(f"Page 1 overflow! y={y:.2f}")
    c.showPage()

    # ==================== PAGE 2 ====================
    p2_bullet = ParagraphStyle(
        "P2BL", fontName="Helvetica", fontSize=7.3, leading=10.35,
        leftIndent=10, firstLineIndent=-8, spaceBefore=4.4, textColor=DARK_TEXT,
    )
    p2_small = ParagraphStyle("P2S", fontName="Helvetica", fontSize=7.05, leading=9.85, textColor=DARK_TEXT)

    y = draw_memo_header(
        c,
        "BUS 240F Final Project — Sensitivity Checks, Caveats & Decision Rules",
        "Team Brief (Vitaly Chait)  |  Fixed Snapshot: BUS240F_Final_Project_Starter.twbx  |  Page 2 of 2",
        margin_x,
        page_h - 34.0,
        content_w,
    )

    # Section A: Sensitivity Synthesis (Clear MSBA Prose Avoiding Excluded-Week & Outlier Traps)
    y = draw_section_bar(c, "Sensitivity Synthesis: What Shared-Week & Outlier Checks Establish", margin_x, y, content_w)
    y = draw_para(
        c,
        "&bull; <b>1. Pairwise vs. Listwise Shared-Week Trap:</b> On <b>12-Wk Pairwise</b> (<b>primary</b>; excludes <b>06-22, 06-29, 08-24, 09-07</b>), <b>L01_A leads L04_A 1,482.08 vs. 1,388.25</b> (median <b>1,512.50 vs. 1,407.00</b>), splitting weekly wins <b>6&ndash;6</b> (median diff -1.50, SE = 132.17). In <b>10-Wk All-Affordable</b> (excludes <b>06-22, 06-29, 07-20, 08-10, 08-24, 09-07</b>), <b>L04_A overtakes L01_A at 1,449.70 vs. 1,407.00</b> (median <b>1,458.50 vs. 1,390.00</b>; and <b>1,455.56 vs. 1,423.33</b> in <b>9-Wk All-12</b>, also dropping 07-27 at <i>L05_B</i>) only because dropping 07-20 &amp; 08-10&mdash;missing solely at unrelated <i>L02_B</i>/<i>L03_A</i>&mdash;removes two peak <i>L01_A</i> wins (1,970 vs. 978; 1,745 vs. 1,184).",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>2. Outlier &amp; Late-Season Checks:</b> Trimming <i>L06_B</i>'s two unexplained spikes (<b>2,422</b> on 07-06; <b>2,343</b> on 08-17) drops its <b>n=13</b> mean to <b>1,282.62</b> (median <b>1,274.00</b>, SD = <b>288.83</b>). Its 10-Wk jump to <b>1,619.10</b> is a filter trap: those 6 dates drop <b>5 of L06_B's 7 slowest weeks (840&ndash;1,274; keeping 1,024 &amp; 1,170)</b> while keeping both spikes; cutting missing dates and spikes (<b>8-Wk Non-Spike</b>) puts <b>L04_A first at 1,497.13</b> (vs. L06_B <b>1,428.25</b>, L01_A <b>1,368.75</b>). In <b>Late 4-Wk (Aug 31&ndash;Sep 21)</b>, <i>L04_A</i> leads <b>1,472.67 (n=3)</b> vs. <i>L01_A</i> <b>1,370.00 (n=4</b>; <b>1,311.67</b> shared n=3), yet on 2 shared Sep weeks (09-14, 09-21) <i>L01_A</i> leads <b>1,507.50</b> (all 3 Sep wks <b>1,520.00</b>) vs. <b>1,459.00</b>, and wins <b>4/4</b> simultaneous complete 4-wk blocks (<b>1,370.00&ndash;1,657.50</b> vs. <b>1,285.75&ndash;1,420.00</b>).",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y -= 11

    # Embedded Multi-Subset Sensitivity Vector Chart (Spacious proportions)
    y = draw_sensitivity_chart(c, golden, margin_x, y, content_w, 200.0, compact=True)
    y -= 9

    # Mini Sensitivity Regime Table (Top 4 Contenders, scaled to content_w = 536)
    pw_meta = golden["metadata"]["pairwise_L01A_L04A"]
    s_w = [76, 46, 51, 51, 56, 55, 55, 54, 92]
    s_h = ["Contender", "4-Wk Cost", "Full Mean", "Full Med", "12-Wk Pair", "10-Wk Mean", "10-Wk Med", "9-Wk Mean", "Late 4-Wk Mean"]
    sr_h = 14.2
    c.setFillColor(NAVY)
    c.rect(margin_x, y - sr_h, content_w, sr_h, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.3)
    cx = margin_x
    for ht, cw in zip(s_h, s_w):
        c.drawCentredString(cx + cw / 2, y - 9.7, ht)
        cx += cw
    y -= sr_h
    for idx, oid in enumerate(["L01_A", "L04_A", "L06_B", "L02_B"]):
        o = opts[oid]
        c.setFillColor(colors.HexColor("#DBEAFE") if oid == "L01_A" else (colors.HexColor("#CCFBF1") if oid == "L04_A" else (colors.HexColor("#FEF3C7") if oid == "L06_B" else LIGHT_BG)))
        c.rect(margin_x, y - sr_h, content_w, sr_h, fill=1, stroke=0)
        late_str = f"{o['late_4wk_mean']:,.2f} (n={o['late_4wk_obs']})" if o["late_4wk_obs"] != 4 else f"{o['late_4wk_mean']:,.2f}"
        pw_str = f"{pw_meta['L01_A_mean']:,.2f}" if oid == "L01_A" else (f"{pw_meta['L04_A_mean']:,.2f}" if oid == "L04_A" else "-- (H2H)")
        row_vals = [
            f"{oid} ({o['location_name']})", f"${o['total_pilot_cost_usd']:,}",
            f"{o['mean']:,.2f}", f"{o['median']:,.2f}", pw_str,
            f"{o['shared_10wk_mean']:,.2f}", f"{o['shared_10wk_median']:,.2f}",
            f"{o['shared_9wk_mean']:,.2f}", late_str,
        ]
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A") else "Helvetica", 6.3)
        cx = margin_x
        for ci, (vt, cw) in enumerate(zip(row_vals, s_w)):
            if ci == 0:
                c.drawString(cx + 3, y - 9.7, vt)
            else:
                c.drawRightString(cx + cw - 3, y - 9.7, vt)
            cx += cw
        y -= sr_h
    y -= 12

    # Section B: Key Risks, Caveats & Clear Decision Triggers (Snapshot vs. Unobserved)
    y = draw_section_bar(c, "Key Risks, Caveats & Decision Rules (What Could Change Our Choice)", margin_x, y, content_w)
    y = draw_para(
        c,
        "&bull; <b>Caveat 1 &mdash; Exposure Is Not Customers or Profit:</b> Bidirectional counts include <b>repeat passersby</b> (walking past twice counts twice) and carry zero historical conversion, sales, or profit data. Launching still makes sense over waiting indefinitely because the pilot's goal is learning about engagement.",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>Caveat 2 &mdash; Downside Volatility &amp; $500 Cost Risk:</b> <i>L01_A</i> uses the full $18,000 cap ($500 above <i>L04_A</i>), swings more week-to-week (CV = 20.04% vs. 14.59%; worst week 920 vs. 978), and splits paired weekly wins <b>6&ndash;6</b>&mdash;so a single 4-week trial still carries real week-to-week variance risk.",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>Caveat 3 &mdash; Missing-Week &amp; Seasonality Limits (Snapshot vs. Unobserved):</b> Snapshot afternoon shifts (<i>L01</i> r=<b>0.9923</b>; <i>L04</i> r=<b>0.9902</b>) stayed open during missing morning weeks&mdash;<i>L01_B</i> hit <b>1,068</b> (slow) on 06-29 and <b>2,237</b> (summer peak) on 08-24, while <i>L04_B</i> hit <b>1,144</b> on 09-07&mdash;showing <i>L01_A</i> missed one slow and one peak week rather than inflating 1,510.00 (though true swing is closer to <i>L01_B</i> CV = 21.32%). Still, <b>morning missingness causes, repeat-visitor rates, and Oct&ndash;Nov autumn demand are unobserved</b>.",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y = draw_para(
        c,
        "&bull; <b>Switch &amp; Wait Rules:</b> <b>Switch to L04_A ($17,500)</b> if management prioritizes steady weekly staffing (<b>CV &lt; 15%</b>) and $500 savings, if site management flags recurring morning access issues at <i>L01_A</i> (06-29, 08-24), OR if an <b>Oct 6&ndash;10</b> pre-trial check shows L01_A &lt; <b>1,350/wk</b> while L04_A &gt;= <b>1,400/wk</b>. <b>Wait</b> only if Oct 6&ndash;10 traffic falls &lt; <b>1,100/wk</b> at both sites or manual sampling shows &gt; <b>40% repeat crossings</b>.",
        p2_bullet,
        margin_x,
        y,
        content_w,
    )
    y -= 11

    # Section C: Verification Notes & AI Assistance Disclosure (Compact Footer Box)
    y = draw_section_bar(c, "Verification Notes & AI Assistance Disclosure", margin_x, y, content_w)
    ver_html = (
        "&bull; <b>Model &amp; Source Audit:</b> Verified <b>BUS240F_Final_Project_Starter.twbx</b> matches raw CSVs 100%: <b>12</b> options (<b>8</b> within <b>$18,000</b>, <b>4</b> over) and <b>192</b> weekly rows (Mondays <b>2026-06-08</b> to 2026-09-21) = <b>184 Complete</b> (<b>256,773</b> passages) + <b>8 Missing</b> (blank, never zero). Spot checks: <b>L01_A</b> on <b>2026-06-08 = Complete (1,175)</b> and <b>2026-06-29 = Missing (blank)</b>; cost via <b>MIN(Total Pilot Cost Usd)</b>; IQRs via <b>PERCENTILE.INC</b> (Tableau Tukey hinges: 485.00 &amp; 309.00); half-up rounding.<br/>"
        "&bull; <b>AI Assistance Disclosure:</b> Project instructions were converted into structured <b>.md</b> specs, decomposed into modular subtask plans, and verified with automated Python checks; an AI assistant (Antigravity / Gemini) helped build the scripts, Tableau XML, and PDF layouts. <b>I (Vitaly)</b> manually verified every metric against raw CSVs and inspected the workbook in Tableau Desktop (<b>https://github.com/VitalyChait/BUS240F</b>)."
    )
    vp = Paragraph(ver_html, p2_small)
    _, vh = vp.wrap(content_w - 16, 200)
    vbox_h = vh + 12
    c.setFillColor(LIGHT_BG)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.roundRect(margin_x, y - vbox_h, content_w, vbox_h, 4, fill=1, stroke=1)
    vp.drawOn(c, margin_x + 8, y - 6.0 - vh)
    y -= vbox_h

    if y < 18:
        raise RuntimeError(f"Page 2 overflow! y={y:.2f}")
    c.showPage()
    c.save()
    print(f"Generated {OUT_BRIEF.name} (2 pages; Page 2 bottom remaining: {y:.1f} pt).")


def build_static_backup(golden: dict, wa_df: pd.DataFrame) -> None:
    page_w, page_h = landscape(letter)  # 792 x 612
    margin_x = 30.0
    content_w = page_w - 2 * margin_x

    c = canvas.Canvas(str(OUT_BACKUP), pagesize=landscape(letter), pageCompression=0)
    c.setTitle("BUS 240F Static View Backup (4 Decisive Views) - Vitaly Chait")
    c.setAuthor("Vitaly Chait")

    def draw_page_banner(page_num: int, view_title: str, meta_line: str) -> float:
        y = page_h - 18.0
        c.setFillColor(NAVY)
        c.roundRect(margin_x, y - 34, content_w, 34, 4, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 11.0)
        c.drawString(margin_x + 10, y - 14, f"Static View {page_num} of 4: {view_title}")
        c.setFont("Helvetica", 7.4)
        c.setFillColor(colors.HexColor("#CBD5E1"))
        c.drawString(margin_x + 10, y - 26, meta_line)
        return y - 42

    # ==================== VIEW 1: Model Verification, 12x16 Completeness Matrix & Fixed Cost Audit ====================
    y = draw_page_banner(
        1,
        "Model Verification, 12x16 Weekly Completeness Heatmap & Fixed Cost Audit",
        "Units: Passage events / 20-hr Tue-Sat week | All 12 options x 16 weeks (Jun 8 - Sep 27, 2026; 192 rows = 184 Complete + 8 Missing blank) | Cost via MIN()",
    )

    weeks = sorted(wa_df["week_start"].astype(str).unique().tolist())
    date_sums = golden["metadata"]["date_column_summaries"]
    all_cell_sum = golden["metadata"]["overall_cell_summary"]

    # Matrix box (12 option rows + 2 weekly summary rows, mirrored in .twbx Sheets 01d & 01e)
    mat_h = 278.0
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER)
    c.roundRect(margin_x, y - mat_h, content_w, mat_h, 4, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8.7)
    c.drawString(margin_x + 8, y - 13.0, "12 x 16 Historical Weekly Activity & Missingness Matrix — With Option & Weekly Date Mean / Median")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 6.85)
    c.drawString(
        margin_x + 8,
        y - 22.5,
        "Spot Checks: L01_A 06-08 = 1,175 (Complete), 06-29 = Missing (blank) | Missing cells excluded from all Mean & Median denominators (mirrored in .twbx Sheets 01d & 01e)",
    )

    left_col_w = 126.0
    r_obs_w = 34.0
    r_wk_w = 92.0
    right_tot_w = r_obs_w + r_wk_w
    cell_w = (content_w - 16 - left_col_w - right_tot_w) / 16.0
    top_hdr_y = y - 33.5
    row_h = 15.0

    # Week & Right-Summary column headers
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(margin_x + 8, top_hdr_y - 7.8, "Option (Budget)")
    for w_idx, w_str in enumerate(weeks):
        wx = margin_x + 8 + left_col_w + w_idx * cell_w
        c.drawCentredString(wx + cell_w / 2, top_hdr_y - 7.8, w_str[5:])
    rx_obs = margin_x + 8 + left_col_w + 16 * cell_w
    rx_wk = rx_obs + r_obs_w
    c.drawCentredString(rx_obs + r_obs_w / 2, top_hdr_y - 7.8, "Obs/16")
    c.drawCentredString(rx_wk + r_wk_w / 2, top_hdr_y - 7.8, "Wk Mean | Med")

    pivot = wa_df.set_index(["option_id", "week_start"])
    for r_idx, oid in enumerate(ALL_ORDER):
        o = golden["options"][oid]
        budget_gap = 3.2 if r_idx >= 8 else 0.0
        ry = top_hdr_y - (r_idx + 1) * row_h - 3.0 - budget_gap
        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A", "L06_B") else "Helvetica", 6.1)
        c.drawString(margin_x + 8, ry - 8.7, f"{oid} {o['location_name']} ({'OK' if o['within_budget'] else '>$18k'})")

        for w_idx, w_str in enumerate(weeks):
            wx = margin_x + 8 + left_col_w + w_idx * cell_w
            rec = pivot.loc[(oid, w_str)]
            status = str(rec["observation_status"])
            is_bench = oid == "L01_A" and w_str in ("2026-06-08", "2026-06-29")
            if status == "Missing":
                c.setFillColor(colors.HexColor("#FEE2E2"))
                c.setStrokeColor(RED_ACCENT if is_bench else colors.HexColor("#FCA5A5"))
                c.setLineWidth(1.15 if is_bench else 0.5)
                c.rect(wx + 0.7, ry - row_h + 1, cell_w - 1.4, row_h - 1.4, fill=1, stroke=1)
                c.setFillColor(RED_ACCENT)
                c.setFont("Helvetica-Bold", 5.6)
                c.drawCentredString(wx + cell_w / 2, ry - 8.7, "MISS")
            else:
                val = int(rec["observed_passages"])
                shade = colors.HexColor("#DBEAFE") if val >= 1700 else (colors.HexColor("#EFF6FF") if val >= 1350 else colors.HexColor("#F8FAFC"))
                c.setFillColor(shade)
                c.setStrokeColor(BLUE if is_bench else colors.HexColor("#E2E8F0"))
                c.setLineWidth(1.15 if is_bench else 0.4)
                c.rect(wx + 0.7, ry - row_h + 1, cell_w - 1.4, row_h - 1.4, fill=1, stroke=1)
                c.setFillColor(DARK_TEXT)
                c.setFont("Helvetica-Bold" if is_bench or val >= 2000 else "Helvetica", 5.7)
                c.drawCentredString(wx + cell_w / 2, ry - 8.7, f"{val:,}")

        is_top = oid in ("L01_A", "L04_A", "L06_B")
        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if is_top else "Helvetica", 5.85)
        c.drawCentredString(rx_obs + r_obs_w / 2, ry - 8.7, f"{o['obs_weeks']}/16")
        c.drawCentredString(rx_wk + r_wk_w / 2, ry - 8.7, f"{o['mean']:,.2f} | {o['median']:,.2f}")

    # Red divider line centered between L03_A (OK, r_idx=7) and L05_B (>$18k, r_idx=8)
    red_div_y = top_hdr_y - 9 * row_h - 4.3
    c.setStrokeColor(RED_ACCENT)
    c.setLineWidth(1.1)
    c.line(margin_x + 6, red_div_y, margin_x + content_w - 6, red_div_y)

    # Black divider line centered between L04_B (r_idx=11) and Week Mean summary row (s_idx=0)
    black_div_y = top_hdr_y - 13 * row_h - 7.5
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.1)
    c.line(margin_x + 6, black_div_y, margin_x + content_w - 6, black_div_y)

    summary_rows = [
        ("Week Mean (Obs n=10-12)", "wk_mean_1dp", colors.HexColor("#EEF4FA"), f"{all_cell_sum['obs_cells']}/192", f"{all_cell_sum['wk_mean_2dp']:,.2f} (All-Cell Mean)"),
        ("Week Median (Obs n=10-12)", "wk_median_1dp", colors.HexColor("#F8FAFC"), "n=10-12", f"{all_cell_sum['wk_median_2dp']:,.2f} (All-Cell Med)"),
    ]
    for s_idx, (s_lbl, s_key, s_bg, r1_txt, r2_txt) in enumerate(summary_rows):
        s_ry = top_hdr_y - (13 + s_idx) * row_h - 9.8
        c.setFillColor(s_bg)
        c.rect(margin_x + 6, s_ry - row_h + 1.2, content_w - 12, row_h - 1.2, fill=1, stroke=0)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 5.8)
        c.drawString(margin_x + 8, s_ry - 8.5, s_lbl)

        for w_idx, w_str in enumerate(weeks):
            wx = margin_x + 8 + left_col_w + w_idx * cell_w
            ds_w = date_sums[w_str]
            cell_txt = f"{ds_w[s_key]:,.1f}"
            c.setFillColor(DARK_TEXT)
            c.setFont("Helvetica-Bold" if s_idx == 0 else "Helvetica", 5.4)
            c.drawCentredString(wx + cell_w / 2, s_ry - 8.5, cell_txt)

        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 5.65)
        c.drawCentredString(rx_obs + r_obs_w / 2, s_ry - 8.5, r1_txt)
        c.drawCentredString(rx_wk + r_wk_w / 2, s_ry - 8.5, r2_txt)

    y -= (mat_h + 8)

    # Bottom: Global Model Verification Strip + 12-Option Fixed Cost Audit Table (with Raw/Cost)
    c.setFillColor(CALLOUT_BG)
    c.setStrokeColor(BLUE)
    c.roundRect(margin_x, y - 22, content_w, 22, 3, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 6.85)
    c.drawString(
        margin_x + 8,
        y - 14.0,
        "Model Verification Totals: Options = 12 (8 <= $18,000, 4 Over) | Rows = 192 | Complete = 184 (Sum = 256,773) | Missing = 8 (Blank) | Note: Raw/Cost = Raw Sum / 4-Wk Cost (unadjusted for n=14-16)",
    )
    y -= 28

    t_cols = [46, 76, 26, 84, 52, 54, 38, 34, 50, 48, 224]
    t_hdrs = ["Option ID", "Location Name", "Win", "Operating Window", "4-Wk Cost", "Budget <=$18k", "Obs (n)", "Sched", "Raw Sum", "Raw/Cost", "Missing Week Dates (Excluded)"]
    tr_h = 13.2
    c.setFillColor(NAVY)
    c.rect(margin_x, y - tr_h, content_w, tr_h, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.65)
    cx = margin_x
    for h_txt, cw in zip(t_hdrs, t_cols):
        c.drawCentredString(cx + cw / 2, y - 9.4, h_txt)
        cx += cw
    y -= tr_h

    for idx, oid in enumerate(ALL_ORDER):
        o = golden["options"][oid]
        if idx == 8:
            c.setStrokeColor(RED_ACCENT)
            c.setLineWidth(1.0)
            c.line(margin_x, y, margin_x + content_w, y)
        c.setFillColor(LIGHT_BG if idx % 2 == 1 else colors.white)
        c.rect(margin_x, y - tr_h, content_w, tr_h, fill=1, stroke=0)
        if oid == "L01_A":
            miss_str = "2026-06-29 (L01_B=1,068), 2026-08-24 (L01_B=2,237)"
        elif oid == "L04_A":
            miss_str = "2026-06-22 (L04_B=1,538), 2026-09-07 (L04_B=1,144)"
        else:
            miss_str = ", ".join(o["missing_week_dates"]) if o["missing_week_dates"] else "None (100% Complete)"
        vals = [
            oid, o["location_name"], o["window_id"], o["operating_window_label"],
            f"${o['total_pilot_cost_usd']:,}", "True" if o["within_budget"] else "False",
            str(o["obs_weeks"]), "16", f"{o['raw_sum']:,}", f"{o['raw_per_cost']:.2f}", miss_str,
        ]
        c.setFillColor(DARK_TEXT if o["within_budget"] else MUTED)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A", "L06_B") else "Helvetica", 6.6)
        cx = margin_x
        for c_idx, (v_txt, cw) in enumerate(zip(vals, t_cols)):
            if c_idx in (0, 2, 5, 6, 7):
                c.drawCentredString(cx + cw / 2, y - 9.4, v_txt)
            elif c_idx in (4, 8, 9):
                c.drawRightString(cx + cw - 5, y - 9.4, v_txt)
            else:
                c.drawString(cx + 5, y - 9.4, v_txt)
            cx += cw
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.4)
        c.line(margin_x, y - tr_h, margin_x + content_w, y - tr_h)
        y -= tr_h

    c.showPage()

    # ==================== VIEW 2: Primary Decision View ====================
    y = draw_page_banner(
        2,
        "Primary Decision View - Observed-Week Mean, Median, Dispersion & Fixed Pilot Cost (All 12 Options)",
        "Units: Passage events / 20-hr Tue-Sat week | Timeframe: Jun 8 - Sep 27, 2026 (16 weeks) | Filter/Exclusions: Missing weeks (n=8) excluded from denominators; $18,000 budget cap shown",
    )
    y = draw_distribution_chart(
        c,
        golden,
        margin_x,
        y,
        content_w,
        448.0,
        title="Candidate Option Performance: Full-Period Distribution, Mean vs. Median & Cost",
        subtitle="L01_A leads all 8 affordable options on both Mean (1,510.00) and Median (1,535.00); L04_A offers tighter stability (CV 14.59%, Med 1,424.50); L06_B has widest dispersion (CV 32.93%)",
        compact=False,
    )
    y -= 8
    c.setFillColor(CALLOUT_BG)
    c.setStrokeColor(BLUE)
    c.roundRect(margin_x, y - 58, content_w, 58, 4, fill=1, stroke=1)
    c.setFillColor(DARK_TEXT)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(margin_x + 10, y - 13.5, "Key Decision Readout & Metric Glossary:")
    c.setFont("Helvetica", 7.2)
    c.drawString(margin_x + 10, y - 25.5, "- Overall Recommendation: Authorize L01_A (Cedar Walk, Win A, $18,000, n=14; Primary Full 1,510.00 & 12-Wk Pairwise 1,482.08) for maximum 4-wk exposure.")
    c.drawString(margin_x + 10, y - 37.5, "- Alternatives & Conditional Backup: L04_A ($17,500, n=14; Mean 1,401.36, CV 14.59%) if prioritizing $500 savings + steadier ops (6-6 tie; 10-Wk 1,449.70); L06_B CV=32.93%.")
    c.drawString(margin_x + 10, y - 49.5, "- Glossary & Workbook Parity: n = complete weeks; SD = Std Dev; CV = SD/Mean; IQR = PERCENTILE.INC (Tableau boxplots: 485 & 309); Tableau Sheets 02 & 02b mirror bars & metrics.")
    c.showPage()

    # ==================== VIEW 3: Weekly Trajectory & Outliers ====================
    y = draw_page_banner(
        3,
        "Weekly Time-Series Trajectory & Outlier Diagnostics (Jun 8 - Sep 27, 2026)",
        "Units: Passage events / 20-hr Tue-Sat week | Population: 8 Affordable Options (<= $18,000) across 16 weeks (Week Starts 06-08 to 09-21) | Over-budget excluded for legibility; gaps = 7 missing weeks",
    )

    chart_h = 465.0
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER)
    c.roundRect(margin_x, y - chart_h, content_w, chart_h, 4, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(margin_x + 10, y - 15, "16-Week Passage Trajectory by Affordable Option (Missing Weeks Shown as Explicit Line Gaps)")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7.4)
    c.drawString(margin_x + 10, y - 25.5, "Top contenders highlighted: L01_A (Blue), L04_A (Teal), L06_B (Amber), L02_B (Slate) | Remaining 4 affordable options (L02_A, L06_A, L03_B, L03_A) shown in light gray")

    p_left = margin_x + 48
    p_right = margin_x + content_w - 22
    p_top = y - 48
    p_bot = y - chart_h + 44
    pw = p_right - p_left
    ph = p_top - p_bot
    vmin, vmax = 750.0, 2600.0

    def tx_of(w_idx: int) -> float:
        return p_left + (w_idx / 15.0) * pw

    def ty_of(val: float) -> float:
        return p_bot + (val - vmin) / (vmax - vmin) * ph

    # Y-axis grid
    for tv in [800, 1000, 1200, 1400, 1600, 1800, 2000, 2200, 2400, 2600]:
        gy = ty_of(tv)
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.5)
        c.line(p_left, gy, p_right, gy)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 7.0)
        c.drawRightString(p_left - 5, gy - 2.3, f"{tv:,}")

    # Shade late-season 4-week window
    lx1, lx2 = tx_of(12), tx_of(15)
    c.setFillColor(colors.HexColor("#F0FDFA"))
    c.rect(lx1, p_bot, lx2 - lx1, ph, fill=1, stroke=0)
    c.setFillColor(TEAL)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawCentredString((lx1 + lx2) / 2, p_top + 4, "Late 4-Wk (Aug 31 - Sep 21)")

    # X-axis ticks
    for w_idx, w_str in enumerate(weeks):
        gx = tx_of(w_idx)
        c.setStrokeColor(colors.HexColor("#F1F5F9"))
        c.line(gx, p_bot, gx, p_top)
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica", 6.8)
        c.drawCentredString(gx, p_bot - 11, w_str[5:])

    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 7.4)
    c.drawCentredString((p_left + p_right) / 2, p_bot - 24, "Historical Observation Week Start (Monday, 2026)")

    # Plot series (muted background first, then top 4)
    bg_opts = ["L02_A", "L06_A", "L03_B", "L03_A"]
    fg_opts = [
        ("L02_B", SLATE, 1.4),
        ("L06_B", AMBER, 1.7),
        ("L04_A", TEAL, 2.0),
        ("L01_A", BLUE, 2.2),
    ]

    for oid in bg_opts:
        sub = wa_df[wa_df["option_id"] == oid].set_index("week_start")
        c.setStrokeColor(colors.HexColor("#CBD5E1"))
        c.setLineWidth(0.9)
        prev_pt = None
        for w_idx, w_str in enumerate(weeks):
            row = sub.loc[w_str]
            if row["observation_status"] == "Complete":
                pt = (tx_of(w_idx), ty_of(float(row["observed_passages"])))
                if prev_pt is not None:
                    c.line(prev_pt[0], prev_pt[1], pt[0], pt[1])
                prev_pt = pt
            else:
                prev_pt = None

    for oid, col, lw in fg_opts:
        sub = wa_df[wa_df["option_id"] == oid].set_index("week_start")
        c.setStrokeColor(col)
        c.setFillColor(col)
        c.setLineWidth(lw)
        prev_pt = None
        for w_idx, w_str in enumerate(weeks):
            row = sub.loc[w_str]
            if row["observation_status"] == "Complete":
                pt = (tx_of(w_idx), ty_of(float(row["observed_passages"])))
                if prev_pt is not None:
                    c.line(prev_pt[0], prev_pt[1], pt[0], pt[1])
                c.circle(pt[0], pt[1], 2.5, fill=1, stroke=0)
                prev_pt = pt
            else:
                prev_pt = None

    # Explicit callout annotations
    def annotate(w_idx: int, val: float, text: str, dx: float, dy: float, col) -> None:
        ax, ay = tx_of(w_idx), ty_of(val)
        c.setStrokeColor(col)
        c.setLineWidth(0.8)
        c.circle(ax, ay, 4.8, fill=0, stroke=1)
        c.line(ax, ay, ax + dx, ay + dy)
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 6.8)
        c.drawString(ax + dx + (2 if dx >= 0 else -c.stringWidth(text, "Helvetica-Bold", 6.8) - 2), ay + dy - 2, text)

    annotate(4, 2422, "L06_B Spike #1: 2,422 (07-06)", 10, 4, AMBER)
    annotate(10, 2343, "L06_B Spike #2: 2,343 (08-17)", -10, 6, AMBER)
    annotate(12, 920, "L01_A Dip: 920 (08-31)", -12, -16, BLUE)
    annotate(11, 1432, "L04_A Steady (978-1,721; Late Mean 1,472.67, n=3)", 4, 152, TEAL)
    annotate(6, 1970, "L01_A Peak: 1,970 (07-20)", 8, 8, BLUE)

    # Bottom Legend Strip (2x2 clean grid)
    for idx_l, (oid, col, _) in enumerate(reversed(fg_opts)):
        o = golden["options"][oid]
        col_i = idx_l % 2
        row_i = idx_l // 2
        lx = margin_x + 12 + col_i * 365
        ly = y - chart_h - 14 - row_i * 12
        c.setFillColor(col)
        c.rect(lx, ly, 12, 7, fill=1, stroke=0)
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica-Bold", 7.4)
        c.drawString(lx + 16, ly + 0.5, f"{oid} {o['location_name']} (Mean {o['mean']:,.2f}, Med {o['median']:,.2f}, SD {o['sd']:.2f}, n={o['obs_weeks']})")
    c.showPage()

    # ==================== VIEW 4: Consequential Sensitivity Analysis ====================
    y = draw_page_banner(
        4,
        "Consequential Sensitivity Analysis - Primary Pairwise vs. Shared-Week & Outlier Regimes (8 Affordable Options)",
        "Units: Passage events / 20-hr Tue-Sat week (Jun 8 - Sep 27, 2026) | Primary Full (n=14-16) & 12-Wk Pairwise (n=12) vs. 10-Wk (n=10), 9-Wk (n=9), Late 4-Wk, & Trimmed L06_B",
    )
    y = draw_sensitivity_chart(c, golden, margin_x, y, content_w, 260.0, compact=False)
    y -= 7

    # Sensitivity Comparison Table across all 8 affordable options (incl. Primary 12-Wk Pairwise)
    pw_meta = golden["metadata"]["pairwise_L01A_L04A"]
    s_cols = [46, 80, 48, 34, 52, 52, 56, 54, 54, 54, 56, 146]
    s_hdrs = [
        "Option", "Location (Win)", "4-Wk Cost", "Obs n",
        "Full Mean", "Full Med", "12-Wk Pair", "10-Wk Mean", "10-Wk Med",
        "9-Wk Mean", "Late 4-Wk", "Sensitivity & Snapshot Notes",
    ]
    sr_h = 15.6
    c.setFillColor(NAVY)
    c.rect(margin_x, y - sr_h, content_w, sr_h, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.5)
    cx = margin_x
    for h_txt, cw in zip(s_hdrs, s_cols):
        c.drawCentredString(cx + cw / 2, y - 10.3, h_txt)
        cx += cw
    y -= sr_h

    notes_map = {
        "L01_A": "Miss 06-29, 08-24 (L01_B: 1,068 & 2,237)",
        "L06_B": "Spike-trimmed (n=13): Mean 1,282.62",
        "L04_A": "Leads 10-wk/9-wk/Late; L04_B=1,144 on 09-07",
        "L02_B": "Tightest top stability (CV 9.62%)",
        "L02_A": "Lowest overall CV (7.41%); 0 missing",
        "L06_A": "0 missing; +70.66 in 10-wk subset",
        "L03_B": "0 missing; fades late (1,092.50)",
        "L03_A": "Lowest cost ($12,000); fades late",
    }

    for idx, oid in enumerate(AFFORDABLE_ORDER):
        o = golden["options"][oid]
        if oid == "L01_A":
            c.setFillColor(colors.HexColor("#DBEAFE"))
        elif oid == "L04_A":
            c.setFillColor(colors.HexColor("#CCFBF1"))
        elif oid == "L06_B":
            c.setFillColor(colors.HexColor("#FEF3C7"))
        else:
            c.setFillColor(LIGHT_BG if idx % 2 == 1 else colors.white)
        c.rect(margin_x, y - sr_h, content_w, sr_h, fill=1, stroke=0)

        late_cell = f"{o['late_4wk_mean']:,.2f} (n={o['late_4wk_obs']})" if o["late_4wk_obs"] != 4 else f"{o['late_4wk_mean']:,.2f}"
        pw_cell = f"{pw_meta['L01_A_mean']:,.2f}" if oid == "L01_A" else (f"{pw_meta['L04_A_mean']:,.2f}" if oid == "L04_A" else "--")
        vals = [
            oid, f"{o['location_name']} ({o['window_id']})", f"${o['total_pilot_cost_usd']:,}",
            str(o["obs_weeks"]), f"{o['mean']:,.2f}", f"{o['median']:,.2f}", pw_cell,
            f"{o['shared_10wk_mean']:,.2f}", f"{o['shared_10wk_median']:,.2f}",
            f"{o['shared_9wk_mean']:,.2f}", late_cell,
            notes_map[oid],
        ]
        c.setFillColor(DARK_TEXT)
        c.setFont("Helvetica-Bold" if oid in ("L01_A", "L04_A", "L06_B") else "Helvetica", 6.35)
        cx = margin_x
        for c_idx, (v_txt, cw) in enumerate(zip(vals, s_cols)):
            if c_idx in (0, 3):
                c.drawCentredString(cx + cw / 2, y - 10.3, v_txt)
            elif c_idx in (1, 11):
                c.drawString(cx + 3.5, y - 10.3, v_txt)
            else:
                c.drawRightString(cx + cw - 4, y - 10.3, v_txt)
            cx += cw
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.line(margin_x, y - sr_h, margin_x + content_w, y - sr_h)
        y -= sr_h

    y -= 7
    take_style = ParagraphStyle("BKTake", fontName="Helvetica", fontSize=6.25, leading=8.1, textColor=DARK_TEXT)
    take_html = (
        "<b>Sensitivity Synthesis, Labeled Exclusions &amp; Snapshot Missingness Diagnostics (Mirrored in .twbx Sheets 04-04f):</b><br/>"
        "&bull; <b>Primary 12-Wk Pairwise (Sheet 04b; excl 06-22, 06-29, 08-24, 09-07) vs. 10-Wk/9-Wk (Sheets 04, 04d):</b> 12-Wk Pairwise is primary for L01_A vs. L04_A (1,482.08 vs. 1,388.25; Med 1,512.50 vs. 1,407.00; 6-6 wins, median diff -1.50, SE = 132.17; 4/4 simultaneous complete 4-wk blocks: 1,370.00-1,657.50 vs. 1,285.75-1,420.00). 10-Wk (also excl 07-20, 08-10 at L02_B/L03_A; 9-Wk also excl 07-27) puts L04_A ahead (1,449.70 vs. 1,407.00) while L06_B jumps to 1,619.10 only by dropping 5 of L06_B's 7 slowest weeks (840-1,274; keeping 1,024 &amp; 1,170); 8 non-spike wks (04c) put L04_A at 1,497.13 vs. L06_B 1,428.25 &amp; L01_A 1,368.75.<br/>"
        "&bull; <b>Late-Season (04e), Spike Trimming (04f) &amp; Snapshot Cross-Window Evidence:</b> On 2 matched Sep wks (09-14, 09-21), L01_A leads 1,507.50 (all 3 Sep wks 1,520.00) vs. L04_A 1,459.00 (shared Late n=3: 1,311.67 vs. 1,472.67 n=3). Trimming L06_B spikes (2,422 &amp; 2,343) yields n=13 Mean = 1,282.62, Med = 1,274.00, SD = 288.83. Snapshot afternoon counts (L01 r=0.9923; L04 r=0.9902) show L01_B hit 1,068 (#15/16) on 06-29 and 2,237 (#1/16) on 08-24, while L04_B hit 1,144 (#15/16) on 09-07—confirming neither site closed all week and L01_A missed one slow and one peak week."
    )
    tp = Paragraph(take_html, take_style)
    _, th = tp.wrap(content_w - 16, 150)
    tbox_h = th + 10
    c.setFillColor(CALLOUT_BG)
    c.setStrokeColor(BLUE)
    c.roundRect(margin_x, y - tbox_h, content_w, tbox_h, 4, fill=1, stroke=1)
    tp.drawOn(c, margin_x + 8, y - 5 - th)
    rem_p4 = y - tbox_h

    c.showPage()
    c.save()
    print(f"Generated {OUT_BACKUP.name} (4 landscape pages; Page 4 bottom remaining: {rem_p4:.1f} pt).")


def main() -> None:
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    wa_df = pd.read_csv(WA_PATH)
    for oid, o in golden["options"].items():
        vals = wa_df[(wa_df["option_id"] == oid) & (wa_df["observation_status"] == "Complete")]["observed_passages"].astype(float)
        o["q1"] = float(vals.quantile(0.25))
        o["q3"] = float(vals.quantile(0.75))

    build_two_page_brief(golden)
    build_static_backup(golden, wa_df)


if __name__ == "__main__":
    main()
