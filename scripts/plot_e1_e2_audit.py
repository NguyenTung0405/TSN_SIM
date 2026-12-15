"""Render four reproducible exploratory E1/E2 audit figures; no engine imports.

Run with the bundled Python runtime, which already supplies ReportLab:
  <bundled dependencies>/python/python.exe scripts/plot_e1_e2_audit.py

ReportLab's scientific chart classes generate editable SVG. Bundled PDFium
rasterizes the SAME drawing through an in-memory PDF to PNG without GUI,
timestamps, temporary PDFs, or an installation. The
local venv's matplotlib 3.11.2 cannot load _c_internal_utils on this host even
with its Python/DLLs/numpy.libs directories added safely to the DLL search path.
Plotly, bokeh, altair and seaborn are absent. ReportLab's own PNG renderer lacks
rlPyCairo/_rl_renderPM. Native sharp/fontconfig substitutes fonts and mishandles
this project's Unicode cache paths; pypdfium2 renders the embedded fonts directly.

All input and output paths must resolve within --root. Outputs are confined to
results/e1_e2_audit/figures. This script reads only the audit JSON and scenario
configuration; it neither runs nor modifies any simulation or research engine.
"""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pypdfium2 as pdfium
import reportlab
from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


STATUS = "EXPLORATORY_NOT_FINAL"
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
RATE = "RATE_HUANG_INTEGERIZED"
NEED = "NEED_SECTOR_SHARE_TSN_STAR"
LITERAL = "NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC"
METHODS = (EMIT, RATE, NEED, LITERAL)
LABELS = {
    EMIT: "E-MIT (restricted three-stage)",
    RATE: "Rate (integerized)",
    NEED: "Need* TSN (sector-share adaptation)",
    LITERAL: "Literal Need (rounding diagnostic)",
}
SHORT = {EMIT: "E-MIT", RATE: "Rate", NEED: "Need* TSN", LITERAL: "Literal diag."}
COLORS = {EMIT: "#0072B2", RATE: "#009E73", NEED: "#CC79A7", LITERAL: "#D55E00"}
DASHES = {EMIT: None, RATE: [8, 3], NEED: [3, 3], LITERAL: [10, 3, 2, 3]}
MARKERS = {EMIT: "FilledCircle", RATE: "FilledSquare", NEED: "FilledDiamond", LITERAL: "FilledTriangle"}
INK = colors.HexColor("#172B3A")
GREY = colors.HexColor("#51616E")
GRID = colors.HexColor("#DCE2E6")
SHADE = colors.HexColor("#F4EBDC")
W, H = 1600, 1040
FONT = "AuditSans"
BOLD = "AuditSans-Bold"
FONT_DIR = Path(reportlab.__file__).resolve().parent / "fonts"
pdfmetrics.registerFont(TTFont(FONT, str(FONT_DIR / "Vera.ttf")))
pdfmetrics.registerFont(TTFont(BOLD, str(FONT_DIR / "VeraBd.ttf")))


def confined(root: Path, path: Path) -> Path:
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"Path escapes --root: {path}")
    return path


def num(value) -> float:
    """Accept exact fraction strings emitted by research code, never missing data."""
    if value is None or isinstance(value, bool):
        raise ValueError(f"Expected a finite metric, got {value!r}")
    result = float(Fraction(str(value)))
    if not math.isfinite(result):
        raise ValueError(f"Non-finite metric: {value!r}")
    return result


def colour(method):
    return colors.HexColor(COLORS[method])


def text(d, x, y, value, size=18, anchor="start", bold=False, fill=INK):
    d.add(String(x, y, str(value), fontName=BOLD if bold else FONT,
                 fontSize=size, textAnchor=anchor, fillColor=fill))


def base(title, subtitle):
    d = Drawing(W, H)
    d.add(Rect(0, 0, W, H, strokeColor=None, fillColor=colors.white))
    text(d, 55, 990, title, 30, bold=True)
    text(d, 55, 955, subtitle, 18, fill=GREY)
    text(d, W - 55, 1014, STATUS, 14, anchor="end", bold=True,
         fill=colors.HexColor("#A34416"))
    text(d, 55, 12, STATUS, 13, bold=True,
         fill=colors.HexColor("#A34416"))
    return d


def footer(d, *lines):
    for i, line in enumerate(lines):
        text(d, 55, 82 - 24 * i, line, 16, fill=GREY)


def method_legend(d, y=913, x=65, gap=385):
    for i, method in enumerate(METHODS):
        xx = x + i * gap
        d.add(Line(xx, y + 5, xx + 28, y + 5, strokeColor=colour(method),
                   strokeWidth=4, strokeDashArray=DASHES[method]))
        text(d, xx + 38, y, LABELS[method], 16)


def nice_limit(value, ticks=5):
    """A zero-origin, rounded numeric axis with about five intervals."""
    if value <= 0:
        return 1, 0.2
    raw = value * 1.12 / ticks
    magnitude = 10 ** math.floor(math.log10(raw))
    step = next(k * magnitude for k in (1, 2, 2.5, 5, 10) if k * magnitude >= raw)
    return math.ceil(value * 1.12 / step) * step, step


def axis_style(axis, max_value, step):
    axis.valueMin, axis.valueMax, axis.valueStep = 0, max_value, step
    axis.forceZero = 1
    axis.strokeColor = GREY
    axis.strokeWidth = 1
    axis.labels.fontName = FONT
    axis.labels.fontSize = 16
    axis.labels.fillColor = GREY
    axis.visibleGrid = 1
    axis.gridStrokeColor = GRID
    axis.gridStrokeWidth = 0.7
    axis.labelTextFormat = lambda x: f"{x:,.0f}" if step >= 1 else f"{x:g}"


def bar_chart(d, box, data, categories, ymax, step, methods=None):
    x, y, width, height = box
    c = VerticalBarChart()
    c.x, c.y, c.width, c.height = x, y, width, height
    c.data = data
    c.categoryAxis.categoryNames = categories
    c.categoryAxis.labels.fontName = FONT
    c.categoryAxis.labels.fontSize = 17
    c.categoryAxis.labels.fillColor = INK
    c.categoryAxis.labels.dy = -10
    c.categoryAxis.tickDown = 3
    c.categoryAxis.strokeColor = GREY
    c.barSpacing = 2
    c.groupSpacing = 8
    c.barWidth = 12
    axis_style(c.valueAxis, ymax, step)
    c.bars.strokeWidth = 0
    if methods:
        for i, method in enumerate(methods):
            c.bars[i].fillColor = colour(method)
    d.add(c)
    return c


def line_chart(d, box, data, ymax, step, methods=None, x_values=None, x_labels=None):
    x, y, width, height = box
    c = LinePlot()
    c.x, c.y, c.width, c.height = x, y, width, height
    c.data = data
    axis_style(c.yValueAxis, ymax, step)
    ax = c.xValueAxis
    ax.valueMin = min(x_values) if x_values is not None else 0
    ax.valueMax = max(x_values) if x_values is not None else 11
    ax.valueSteps = x_values if x_values is not None else list(range(12))
    ax.labels.fontName = FONT
    ax.labels.fontSize = 16
    ax.labels.fillColor = GREY
    ax.labels.dy = -6
    ax.strokeColor = GREY
    ax.tickDown = 4
    if x_labels is not None:
        ax.labelTextFormat = lambda value: x_labels[int(round(value))]
    else:
        ax.labelTextFormat = lambda value: str(int(value))
    c.lines.strokeWidth = 2.6
    c.lines.symbol = None
    if methods:
        for i, method in enumerate(methods):
            c.lines[i].strokeColor = colour(method)
            c.lines[i].strokeDashArray = DASHES[method]
            marker = makeMarker(MARKERS[method])
            marker.size = 9 - i * 0.7
            marker.fillColor = colour(method)
            marker.strokeColor = colors.white
            marker.strokeWidth = 0.6
            c.lines[i].symbol = marker
    d.add(c)
    return c


def shade_periods(d, box, periods):
    x, y, width, height = box
    # Integer period points lie at 0..11; half-period edges identify the interval.
    for period in periods:
        left, right = max(0, period - 0.5), min(11, period + 0.5)
        d.add(Rect(x + left * width / 11, y, (right - left) * width / 11,
                   height, strokeColor=None, fillColor=SHADE))


def indexed(cases):
    result = {}
    for c in cases:
        key = c["scenario"], c["method"], int(c["beta"])
        if key in result:
            raise ValueError(f"Duplicate case: {key}")
        result[key] = c
    return result


def group_delay(primary):
    d = base("All-flight mean admission delay by group", "Primary convention: alpha = beta = 1 | same group / method colours in every figure")
    method_legend(d)
    values = {}
    for scenario in ("E1", "E2"):
        for method in METHODS:
            case = primary[scenario, method, 1]
            rows = {r["group_id"]: r for r in case["group_metrics"] if r["scope"] == "all"}
            if set(rows) != {"G1", "G2", "G3", "G4", "G5"}:
                raise ValueError(f"Missing all-flight group metrics: {scenario}, {method}")
            values[scenario, method] = [num(rows[f"G{i}"]["mean_delay_min"]) for i in range(1, 6)]
    ymax, step = nice_limit(max(v for row in values.values() for v in row))
    for i, scenario in enumerate(("E1", "E2")):
        x = 115 + i * 785
        text(d, x, 855, scenario, 24, bold=True)
        text(d, x, 820, "Mean delay (minutes / flight)", 18, fill=GREY)
        bar_chart(d, (x, 220, 645, 565), [values[scenario, m] for m in METHODS],
                  [f"G{i}" for i in range(1, 6)], ymax, step, METHODS)
        text(d, x + 322, 160, "Group | all flights (controlled + outside controlled cohort)", 17, anchor="middle")
    footer(d, "Abstract research-gate admission delay; this is not measured CTOT ground delay.",
           "Need* is the TSN sector-share adaptation. Literal Need remains a rounding / underallocation diagnostic.")
    return d


def e2_group_periods(primary, reduced):
    d = base("E2: quota, actual admissions and backlog in G4 / G5", "Primary convention: alpha = beta = 1 | shaded periods are degraded | period IDs are zero-based")
    traces = []
    for group in ("G4", "G5"):
        for method in METHODS[:3]:
            rows = sorted((r for r in primary["E2", method, 1]["group_periods"] if r["group_id"] == group), key=lambda r: r["period_id"])
            if [r["period_id"] for r in rows] != list(range(12)):
                raise ValueError(f"Expected periods 0..11 for {group} / {method}")
            traces.append((group, method, rows))
    ymax, step = nice_limit(max(num(r[k]) for _, _, rows in traces for r in rows for k in ("quota", "admitted", "backlog_end")))
    for index, (group, method, rows) in enumerate(traces):
        row, col = divmod(index, 3)
        x, y, width, height = 100 + col * 520, 600 - row * 375, 410, 235
        text(d, x, y + height + 48, f"{group} | {SHORT[method]}", 22, bold=True, fill=colour(method))
        text(d, x, y + height + 18, "Flights (backlog at end of period)", 16, fill=GREY)
        box = x, y, width, height
        shade_periods(d, box, reduced)
        series = [[(r["period_id"], num(r[k])) for r in rows] for k in ("quota", "admitted", "backlog_end")]
        c = line_chart(d, box, series, ymax, step)
        for j in (0, 1):
            c.lines[j].strokeColor = colour(method)
        c.lines[0].strokeDashArray = [8, 4]
        c.lines[0].strokeWidth = 2
        marker = makeMarker("FilledCircle")
        marker.size, marker.fillColor, marker.strokeColor = 7, colour(method), colors.white
        c.lines[1].symbol = marker
        c.lines[2].strokeColor = GREY
        c.lines[2].strokeDashArray = [2, 4]
        marker = makeMarker("FilledSquare")
        marker.size, marker.fillColor, marker.strokeColor = 5, GREY, GREY
        c.lines[2].symbol = marker
        text(d, x + width / 2, y - 57, "Period ID (zero-based; 60 min / period)", 15, anchor="middle")
    # Trace encodings are independent of the consistent method colours.
    for xx, label, dash, col in ((115, "Quota (allocated flights / period)", [8, 4], INK),
                                 (625, "Admitted (actual flights / period)", None, INK),
                                 (1130, "Backlog end (flights)", [2, 4], GREY)):
        d.add(Line(xx, 153, xx + 37, 153, strokeColor=col, strokeWidth=3, strokeDashArray=dash))
        text(d, xx + 48, 147, label, 16)
    footer(d, "E-MIT = restricted three-stage; Rate = integerized; Need* = TSN sector-share adaptation.",
           "Backlog is pending demand at period end; quota can exceed demand ready to use it. Shading: periods 2 and 3.")
    return d


def reduced_capacity(primary, reduced):
    if len(reduced) != 2:
        raise ValueError("This figure requires exactly two configured degraded periods")
    d = base("Reduced-period sector capacity: quota allocated versus used", "Primary convention: alpha = beta = 1 | outlined bar = quota; solid inner bar = actual admissions")
    method_legend(d)
    for i, scenario in enumerate(("E1", "E2")):
        for j, period in enumerate(reduced):
            x, y, width, height = 115 + j * 785, 565 - i * 355, 640, 230
            text(d, x, y + height + 48, f"{scenario} | degraded period {period} (zero-based)", 23, bold=True)
            text(d, x, y + height + 18, "Flights / period", 16, fill=GREY)
            d.add(Rect(x, y, width, height, strokeColor=None, fillColor=SHADE))
            # ReportLab provides the zero-based numeric axis and categorical layout.
            c = bar_chart(d, (x, y, width, height), [(0, 0, 0, 0)],
                          [SHORT[m] for m in METHODS], 14, 2)
            c.bars.fillColor = None
            for k, method in enumerate(METHODS):
                rows = [r for r in primary[scenario, method, 1]["sector_periods"] if r["period_id"] == period]
                if len(rows) != 1:
                    raise ValueError(f"Missing sector-period row: {scenario} / {method} / {period}")
                r = rows[0]
                allocated, actual, cap = (num(r[key]) for key in ("quota_total", "admitted", "sector_capacity"))
                if actual > allocated or allocated > cap:
                    raise ValueError("Admission/quota/capacity ordering is invalid")
                centre = x + (k + 0.5) * width / 4
                d.add(Rect(centre - 43, y, 86, height * allocated / 14,
                           fillColor=colors.white, strokeColor=colour(method), strokeWidth=2.6))
                d.add(Rect(centre - 29, y, 58, height * actual / 14,
                           fillColor=colour(method), strokeColor=None))
                text(d, centre, y + height * allocated / 14 + 12,
                     f"{allocated:g} / {actual:g}", 17, anchor="middle", bold=True)
                if k == 0:
                    yy = y + height * cap / 14
                    d.add(Line(x, yy, x + width, yy, strokeColor=GREY, strokeWidth=1.3, strokeDashArray=[6, 4]))
                    text(d, x + width - 4, y + height + 18, f"Sector capacity = {cap:g}", 15, anchor="end", fill=GREY)
    footer(d, "Numbers above bars: allocated / admitted. Beige panels show configured degraded periods only (60 min / period).",
           "Literal Need is a diagnostic of the printed formula with rounding; its spare capacity is part of the diagnostic.")
    return d


def beta_sensitivity(sensitivity):
    d = base("Beta sensitivity: controlled-cohort cost and quota-load L", "alpha = 1 | exploratory beta values are TSN sensitivity settings, not Huang-calibrated parameters")
    method_legend(d)
    betas = sorted({key[2] for key in sensitivity})
    if len(betas) < 2:
        raise ValueError("Need at least two beta settings")
    invariant = {}
    for method in METHODS[1:]:
        invariant[method] = all(len({num(sensitivity[s, method, b]["metrics"][k]) for b in betas}) == 1
                                for s in ("E1", "E2") for k in ("Cost_ctl", "L"))
    for i, scenario in enumerate(("E1", "E2")):
        for j, key in enumerate(("Cost_ctl", "L")):
            x, y, width, height = 130 + j * 785, 600 - i * 390, 620, 230
            values = [[num(sensitivity[scenario, method, b]["metrics"][key]) for b in betas] for method in METHODS]
            ymax, step = nice_limit(max(v for row in values for v in row))
            text(d, x, y + height + 48, f"{scenario} | {key}", 23, bold=True)
            text(d, x, y + height + 18,
                 "Controlled-cohort cost (paper-cost units)" if key == "Cost_ctl" else "Quota-load L (squared quota differences)", 16, fill=GREY)
            line_chart(d, (x, y, width, height),
                       [list(enumerate(row)) for row in values], ymax, step, METHODS,
                       list(range(len(betas))), [str(b) for b in betas])
            text(d, x + width / 2, y - 57, "beta (sampled values; equal horizontal spacing)", 16, anchor="middle")
    note = ("Rate, Need* TSN and Literal Need Cost_ctl / L are invariant across sampled beta values."
            if all(invariant.values()) else "Baseline Cost_ctl / L vary in the input JSON; inspect the audit before interpretation.")
    footer(d, note,
           "Coincident curves overlap; marker shapes and line styles distinguish methods where values differ.",
           "J = Cost_ctl + beta * L is scoring only for an unchanged schedule; a changed J alone is not allocation sensitivity.")
    return d


def save_figure(root, out, name, d):
    svg_path = confined(root, out / f"{name}.svg")
    png_path = confined(root, out / f"{name}.png")
    svg = renderSVG.drawToString(d, fontHacks={
        FONT: {"family": "Bitstream Vera Sans"},
        BOLD: {"family": "Bitstream Vera Sans", "weight": "bold"},
    })
    # SVG defaults to black fill. ReportLab emits open chart paths without a
    # fill declaration, so set their inherited fill explicitly to none.
    svg = svg.replace("<svg ", '<svg fill="none" ', 1)
    svg = re.sub(r"<!DOCTYPE.*?>", "", svg, flags=re.S)
    svg = svg.replace("<title>...</title>", f"<title>{STATUS}: {name}</title>")
    svg = svg.replace("<desc>...</desc>", "<desc>Generated from AUDIT_RESULTS_EXPLORATORY.json; ReportLab charts; all periods zero-based.</desc>")
    # Embed existing ReportLab fonts for portable browser rendering. PDFium
    # uses the identical fonts embedded in the in-memory PDF drawing.
    font_rules = []
    for filename, weight in (("Vera.ttf", "normal"), ("VeraBd.ttf", "bold")):
        encoded = base64.b64encode((FONT_DIR / filename).read_bytes()).decode("ascii")
        font_rules.append("@font-face{font-family:'Bitstream Vera Sans';font-weight:" + weight +
                          ";src:url(data:font/ttf;base64," + encoded + ") format('truetype');}")
    svg = re.sub(r"(<svg\b[^>]*>)", r"\1" + "<defs><style type=\"text/css\"><![CDATA[" +
                 "".join(font_rules) + "]]></style></defs>", svg, count=1)
    # The renderer uses stable IDs 'clip' and 'group'; no dates or random IDs.
    ET.fromstring(svg)
    svg_path.write_text(svg, encoding="utf-8", newline="\n")
    pdf = pdfium.PdfDocument(renderPDF.drawToString(d))
    page = pdf[0]
    bitmap = page.render(scale=1.5)
    pil = bitmap.to_pil()
    pil.save(png_path, format="PNG", compress_level=9)
    pil.close()
    bitmap.close()
    page.close()
    pdf.close()
    return {"svg": str(svg_path.relative_to(root)).replace("\\", "/"),
            "png": str(png_path.relative_to(root)).replace("\\", "/"),
            "svg_sha256": hashlib.sha256(svg_path.read_bytes()).hexdigest(),
            "png_sha256": hashlib.sha256(png_path.read_bytes()).hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--input", type=Path, default=Path("results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json"))
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    source = confined(root, args.input if args.input.is_absolute() else root / args.input)
    out = confined(root, root / "results/e1_e2_audit/figures")
    # No matplotlib import is attempted, but a future backend cannot write a
    # configuration/font cache outside this project through this script.
    cache = confined(root, root / "tmp/e1_e2_audit_plot_cache")
    os.environ["MPLCONFIGDIR"] = str(cache)
    with source.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if data["research_status"] != STATUS:
        raise ValueError("Expected the exploratory audit status")
    primary, sensitivity = indexed(data["primary"]), indexed(data["sensitivity"])
    with confined(root, root / "config/scenario.json").open(encoding="utf-8") as handle:
        reduced = json.load(handle)["reduced_periods_zero_based"]
    figures = [
        ("01_group_mean_delay_all", group_delay(primary)),
        ("02_e2_g4_g5_quota_admitted_backlog", e2_group_periods(primary, reduced)),
        ("03_reduced_sector_allocated_used", reduced_capacity(primary, reduced)),
        ("04_beta_sensitivity_cost_ctl_L", beta_sensitivity(sensitivity)),
    ]
    out.mkdir(parents=True, exist_ok=True)
    outputs = [save_figure(root, out, name, d) for name, d in figures]
    print(json.dumps({"research_status": STATUS, "renderer": "ReportLab SVG + embedded-font PDFium PNG",
                      "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                      "figures": outputs}, indent=2))


if __name__ == "__main__":
    main()
