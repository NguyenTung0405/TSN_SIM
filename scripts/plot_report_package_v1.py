"""Render nine report figures from frozen, exploratory reporting data only.

Run with the bundled Python runtime and PYTHONDONTWRITEBYTECODE=1. No engine,
optimizer, simulator, GUI, package install, or legacy output is invoked. The
protected plot_e1_e2_audit module is imported read-only for its established
palette, fonts, exact-number parser, chart axes, and scientific chart helpers.

Only the eighteen named PNG/SVG outputs in results/report_package_v1/figures
can be written. Symbolic links and Windows reparse points on write paths are
rejected. Protected input hashes are checked against PRE_REPORT_MANIFEST.json.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True
import pypdfium2 as pdfium
from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics

import plot_e1_e2_audit as style


STATUS = "EXPLORATORY_NOT_FINAL"
METHODS = (style.EMIT, style.RATE, style.NEED)
BETAS = (0, 1, 100, 1000)
SCENARIOS = ("E1", "E2")
W, H, SCALE = 1600, 1200, 1.5
OUT = Path("results/report_package_v1/figures")
INPUT = Path("results/report_package_v1/REPORT_DATA_EXPLORATORY.json")
MANIFEST = Path("results/report_package_v1/verification/PRE_REPORT_MANIFEST.json")
NAMES = (
    "F01_COST_TD_COMPARISON", "F02_E1_EMIT_GROUP_DYNAMICS",
    "F03_E1_RATE_GROUP_DYNAMICS", "F04_E1_NEEDSTAR_GROUP_DYNAMICS",
    "F05_E2_EMIT_GROUP_DYNAMICS", "F06_E2_RATE_GROUP_DYNAMICS",
    "F07_E2_NEEDSTAR_GROUP_DYNAMICS", "F08_COST_L_BETA_POINTS",
    "F09_BETA_RESPONSE",
)
UNITS = {
    "Cost_ctl": "Economic proxy units | controlled cohort",
    "Cost_all": "Economic proxy units | all 144 flights",
    "TD_all_min": "Total admission delay (min) | all 144 flights",
    "L": "Squared quota-flight differences | Eq. 12",
    "J": "Mixed objective units | same scenario and beta only",
}
FORMULAS = {
    "delay": "d_f = s_f - a_f [minutes]; TD = sum_f d_f; abstract research admission gate",
    "slots": "Exact Huang Eq.8 spacing = tau/q (q>0); period tau=60 min; q=0 has no slots",
    "cost": "Huang Eqs.9-11 economic proxy; hourly rates converted to minutes; no currency conversion",
    "load": "Huang Eq.12: L=sum_g[(q[g,3]-q[g,2])^2+(K_g-q[g,3])^2]; first recovery included, no onset term",
    "objective": "J=alpha*Cost_ctl+beta*L; alpha=1; compare only same scenario, cohort, alpha and beta",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def confined_read(root, path):
    return style.confined(root, path if path.is_absolute() else root / path)


def safe_write_path(root, relative):
    """Reject links before resolution; limit writes to the named figure files."""
    relative = Path(relative)
    if relative.parent != OUT or relative.stem not in NAMES or relative.suffix not in (".png", ".svg"):
        raise ValueError(f"Unapproved figure output: {relative}")
    current = root
    for part in relative.parts:
        current = current / part
        if current.exists() or current.is_symlink():
            st = current.lstat()
            if current.is_symlink() or getattr(st, "st_file_attributes", 0) & 0x400:
                raise ValueError(f"Link/reparse point on write path: {current}")
            if current.is_file() and st.st_nlink > 1:
                raise ValueError(f"Hard link on write path: {current}")
    return style.confined(root, current)


def text(d, x, y, value, size=17, anchor="start", bold=False, fill=style.INK):
    value = str(value)
    width = pdfmetrics.stringWidth(value, style.BOLD if bold else style.FONT, size)
    left = x - (width if anchor == "end" else width / 2 if anchor == "middle" else 0)
    if left < 8 or left + width > W - 8 or y < 7 or y + size > H - 7:
        raise ValueError(f"Text outside drawing: {value!r}")
    style.text(d, x, y, value, size, anchor, bold, fill)


def wrapped(d, x, y, value, max_width, size=14, leading=20, fill=style.GREY, bold=False):
    words, line = str(value).split(), ""
    font = style.BOLD if bold else style.FONT
    for word in words:
        proposed = f"{line} {word}".strip()
        if line and pdfmetrics.stringWidth(proposed, font, size) > max_width:
            text(d, x, y, line, size, bold=bold, fill=fill)
            y -= leading
            line = word
        else:
            line = proposed
    if line:
        text(d, x, y, line, size, bold=bold, fill=fill)
        y -= leading
    return y


def base(title, subtitle):
    d = Drawing(W, H)
    d.add(Rect(0, 0, W, H, strokeColor=None, fillColor=colors.white))
    text(d, W - 50, 1173, STATUS, 14, anchor="end", bold=True, fill=colors.HexColor("#A34416"))
    text(d, 55, 1129, title, 28, bold=True)
    text(d, 55, 1094, subtitle, 17, fill=style.GREY)
    text(d, 55, 12, STATUS, 13, bold=True, fill=colors.HexColor("#A34416"))
    return d


def method_legend(d, y=1058):
    for i, method in enumerate(METHODS):
        x = 65 + i * 490
        d.add(Line(x, y + 5, x + 30, y + 5, strokeColor=style.colour(method),
                   strokeWidth=3.2, strokeDashArray=style.DASHES[method]))
        text(d, x + 40, y, style.LABELS[method], 16)


def sources_for_caption(data, primary):
    sources = data["sources"]
    wanted = (data.get("source_results_path", "results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json"),
              data.get("source_audit_path", "results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json")) if primary else (
              data.get("source_audit_path", "results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json"),
              data.get("source_results_path", "results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json"))
    result = []
    for path in wanted:
        if path not in sources:
            raise ValueError(f"Missing required provenance source: {path}")
        value = sources[path]
        digest = value if isinstance(value, str) else value["sha256"]
        role = ("Values" if len(result) == 0 else "Cross-audit")
        result.append(f"{role} source: {path} [SHA256 {digest[:12]}]")
    return result


def caption(d, data, report_sha, notes, primary=True):
    d.add(Line(55, 322, W - 55, 322, strokeColor=style.GRID, strokeWidth=1))
    lines = [
        *notes,
        "Scopes: Cost_ctl uses fixed E1 cohort 113 / frozen E2 cohort 112; Cost_all and TD_all use all 144 flights.",
        "Delay d_f = s_f - a_f [min]; TD = sum d_f. Exact Eq.8 slot spacing = tau/q; tau = 60 min. Abstract gate, not CTOT.",
        "Cost: Huang Eqs.9-11 proxy units. Eq.12 L = sum_g[(q3-q2)^2 + (K_g-q3)^2] [quota flights squared].",
        *sources_for_caption(data, primary),
        f"Reporting input: {INPUT.as_posix()} [SHA256 {report_sha[:12]}]",
        "Scientific reference: references/Huang_et_al_2019.pdf, Eqs.8-12; source audit: docs/HUANG_STEP02_DISCREPANCIES.md.",
    ]
    y = 300
    for line in lines:
        y = wrapped(d, 55, y, line, W - 110, 14, 20)
    if y < 38:
        raise ValueError("Figure caption exceeds reserved footer")


def index_cases(cases):
    selected = [c for c in cases if c["method"] in METHODS]
    result = style.indexed(selected)
    for key, case in result.items():
        if key[0] not in SCENARIOS or int(case["alpha"]) != 1:
            raise ValueError(f"Unexpected scope or alpha: {key}")
        if case.get("research_status", STATUS) != STATUS:
            raise ValueError(f"Unmarked exploratory case: {key}")
    return result


def case_refs(cases):
    return [{k: c[k] for k in ("scenario", "method", "alpha", "beta", "case_id", "objective_scope_id", "objective_signature") if k in c}
            for c in cases]


def metadata(data, name, cases, extra):
    return {
        "figure_id": name, "research_status": STATUS, "png_dimensions": [2400, 1800],
        "renderer": "ReportLab scientific charts; embedded Bitstream Vera fonts; in-memory PDFium rasterization at scale 1.5",
        "source_input": INPUT.as_posix(), "source_input_sha256": data["_report_sha"],
        "source_audit": "results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json",
        "source_results": data.get("source_results_path", "results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json"),
        "sources_sha256": data["sources"], "case_refs": case_refs(cases),
        "formulas": FORMULAS, "scopes": {"Cost_ctl": {"E1": 113, "E2": 112}, "all": 144},
        "method_labels": {m: style.LABELS[m] for m in METHODS},
        "scientific_reference": "references/Huang_et_al_2019.pdf; DOI 10.1155/2019/6059608; Eqs.8-12",
        "limitations": ["exploratory only", "no global optimum, Pareto or global-frontier claim", "no J comparison across scenarios or beta", "abstract admission delay, not CTOT ground delay"],
        **extra,
    }


def f01(primary, data):
    name = NAMES[0]
    d = base("Cost and admission delay | frozen primary cases", "alpha = beta = 1 | three methods within each scenario | identical vertical scale within each metric column")
    method_legend(d)
    keys = ("Cost_ctl", "Cost_all", "TD_all_min")
    used = [primary[s, m, 1] for s in SCENARIOS for m in METHODS]
    for col, key in enumerate(keys):
        ymax, step = style.nice_limit(max(style.num(c["metrics"][key]) for c in used))
        for row, scenario in enumerate(SCENARIOS):
            x, y, width, height = 120 + col * 520, 735 - row * 335, 350, 225
            text(d, x, y + height + 48, f"{scenario} | {key.replace('_min', '')}", 22, bold=True)
            unit = "Proxy units (controlled)" if key == "Cost_ctl" else "Proxy units (all flights)" if key == "Cost_all" else "Admission delay (min)"
            text(d, x, y + height + 20, unit, 15, fill=style.GREY)
            values = [style.num(primary[scenario, m, 1]["metrics"][key]) for m in METHODS]
            c = style.bar_chart(d, (x, y, width, height), [values], [style.SHORT[m] for m in METHODS], ymax, step)
            for i, method in enumerate(METHODS):
                c.bars[0, i].fillColor = style.colour(method)
                xx = x + (i + .5) * width / 3
                text(d, xx, y + height * values[i] / ymax + 11,
                     f"{values[i]:,.1f}" if key == "TD_all_min" else f"{values[i]:,.0f}", 13, anchor="middle", bold=True)
    caption(d, data, data["_report_sha"], [
        "E-MIT: restricted three-stage. Rate: integerized. Need*: TSN sector-share adaptation; primary beta = 1.",
        "Panels describe frozen cases; E1/E2 also differ in timing, type placement and cohort. No single-factor or superiority claim.",
    ])
    return name, d, metadata(data, name, used, {"source_dataset_section": "scientific.primary Ref", "plotted_metrics": keys, "metric_units": {k: UNITS[k] for k in keys}, "values": [{"scenario": c["scenario"], "method": c["method"], "alpha": c["alpha"], "beta": c["beta"], "metrics": {k: c["metrics"][k] for k in keys}} for c in used], "display_rounding": "Cost 0 decimals; TD 1 decimal; exact input retained in report JSON"})


def trace_marker(d, x, y, kind, fill, size=7, hollow=False):
    stroke = fill
    actual_fill = colors.white if hollow else fill
    if kind == "circle":
        d.add(Circle(x, y, size / 2, fillColor=actual_fill, strokeColor=stroke, strokeWidth=1.4))
    elif kind == "square":
        d.add(Rect(x - size / 2, y - size / 2, size, size, fillColor=actual_fill, strokeColor=stroke, strokeWidth=1.4))
    else:
        d.add(Polygon([x, y + size / 2, x + size / 2, y, x, y - size / 2, x - size / 2, y], fillColor=actual_fill, strokeColor=stroke, strokeWidth=1.5))


def dynamics(primary, scenario, method, data, name):
    case = primary[scenario, method, 1]
    d = base(f"{scenario} | {style.LABELS[method]} | group dynamics", "alpha = beta = 1 | G1-G5 | periods 0-11 | shaded j = 2, 3 are degraded | one period = 60 minutes")
    series_info = (("Quota q: allocated flights / period", [8, 4], style.colour(method), "diamond"),
                   ("Actual n: admissions / period", None, style.colour(method), "circle"),
                   ("Backlog end: pending flights", [2, 4], style.GREY, "square"))
    for i, (label, dash, col, shape) in enumerate(series_info):
        x = 65 + i * 510
        d.add(Line(x, 1063, x + 35, 1063, strokeColor=col, strokeWidth=3, strokeDashArray=dash))
        trace_marker(d, x + 18, 1063, shape, col, 8, hollow=(i == 0))
        text(d, x + 45, 1058, label, 16)
    grouped = {}
    for group in [f"G{i}" for i in range(1, 6)]:
        rows = sorted([r for r in case["group_periods"] if r["group_id"] == group], key=lambda r: r["period_id"])
        if [r["period_id"] for r in rows] != list(range(12)):
            raise ValueError(f"Expected twelve distinct group periods: {scenario}/{method}/{group}")
        grouped[group] = rows
    ymax, step = style.nice_limit(max(style.num(r[k]) for rows in grouped.values() for r in rows for k in ("quota", "admitted", "backlog_end")))
    for i, (group, rows) in enumerate(grouped.items()):
        row, col = divmod(i, 3)
        x, y, width, height = 120 + col * 520, 735 - row * 355, 350, 225
        text(d, x, y + height + 48, f"{group} | {style.SHORT[method]}", 22, bold=True, fill=style.colour(method))
        text(d, x, y + height + 20, "Flights | common scale across G1-G5", 15, fill=style.GREY)
        box = (x, y, width, height)
        style.shade_periods(d, box, (2, 3))
        traces = [[(r["period_id"], style.num(r[k])) for r in rows] for k in ("quota", "admitted", "backlog_end")]
        c = style.line_chart(d, box, traces, ymax, step)
        for j, (_, dash, color, shape) in enumerate(series_info):
            c.lines[j].strokeColor = color
            c.lines[j].strokeDashArray = dash
            c.lines[j].strokeWidth = 3.4 if j == 0 else 2.2
            marker = style.makeMarker({"circle": "FilledCircle", "square": "FilledSquare", "diamond": "FilledDiamond"}[shape])
            marker.size = 7.5 if j == 0 else 5.5
            marker.fillColor = colors.white if j == 0 else color
            marker.strokeColor = color
            marker.strokeWidth = 1.2
            c.lines[j].symbol = marker
        text(d, x + width / 2, y - 53, "Period ID j (zero-based)", 15, anchor="middle")
    yy = 668
    for statement in ("Read the three traces separately", "q: quota offered to each group", "n: flights actually admitted", "Backlog: pending at period end", "q may exceed ready demand.", "Coincident q/n points can overlap.", "Beige = degraded periods 2 and 3.", "All observations use frozen data."):
        text(d, 1160, yy, statement, 16, bold=(yy == 668), fill=style.INK if yy == 668 else style.GREY)
        yy -= 29
    caption(d, data, data["_report_sha"], [
        "Quota is an allocation, actual n is its use, backlog_end is the queue after each period; these are distinct quantities.",
        "Method colours are fixed across figures. Solid circles = n; dashed hollow diamonds = q; dotted grey squares = backlog_end.",
    ])
    return name, d, metadata(data, name, [case], {"group_periods_plotted": case["group_periods"], "degraded_periods_zero_based": [2, 3], "trace_fields": {"q": "quota", "actual_n": "admitted", "backlog_end": "backlog_end"}, "units": "flights; q/n are per 60-minute period; backlog is at period end"})


def xy_axes(d, box, xs, ys):
    x, y, width, height = box
    raw_range = max(xs) - min(xs)
    pad = max(raw_range * .18, max(xs) * .015, 1)
    xmin, xmax = min(xs) - pad, max(xs) + pad
    ymax, step = style.nice_limit(max(ys))
    ytop = ymax
    for i in range(6):
        value = xmin + i * (xmax - xmin) / 5
        xx = x + width * i / 5
        d.add(Line(xx, y, xx, y + height, strokeColor=style.GRID, strokeWidth=.7))
        text(d, xx, y - 27, f"{value / 1000:,.0f}", 16, anchor="middle", fill=style.GREY)
    value = 0
    while value <= ytop + 1e-9:
        yy = y + height * value / ytop
        d.add(Line(x, yy, x + width, yy, strokeColor=style.GRID, strokeWidth=.7))
        text(d, x - 17, yy - 5, f"{value:g}", 16, anchor="end", fill=style.GREY)
        value += step
    d.add(Line(x, y, x + width, y, strokeColor=style.GREY, strokeWidth=1))
    d.add(Line(x, y, x, y + height, strokeColor=style.GREY, strokeWidth=1))
    return lambda a, b: (x + width * (a - xmin) / (xmax - xmin), y + height * b / ytop)


def f08(sensitivity, data):
    name = NAMES[7]
    d = base("Sampled beta cases in Cost_ctl-L space", "alpha = 1 | beta = 0, 1, 100, 1000 | points only; sampled allocations are not a Pareto or global frontier")
    method_legend(d)
    used = [sensitivity[s, m, b] for s in SCENARIOS for m in METHODS for b in BETAS]
    overlap = []
    for i, scenario in enumerate(SCENARIOS):
        x, y, width, height = 145 + i * 785, 500, 585, 440
        text(d, x, 1003, f"{scenario} | Cost_ctl versus quota-load L", 23, bold=True)
        text(d, x, 971, "L [squared quota-flight differences]", 17, fill=style.GREY)
        points = [(style.num(sensitivity[scenario, m, b]["metrics"]["Cost_ctl"]), style.num(sensitivity[scenario, m, b]["metrics"]["L"])) for m in METHODS for b in BETAS]
        project = xy_axes(d, (x, y, width, height), [v[0] for v in points], [v[1] for v in points])
        text(d, x + width / 2, y - 65, "Cost_ctl [thousand economic proxy units]", 17, anchor="middle")
        clusters = {}
        for beta in BETAS:
            c = sensitivity[scenario, style.EMIT, beta]
            point = tuple(style.num(c["metrics"][k]) for k in ("Cost_ctl", "L"))
            clusters.setdefault(point, []).append(beta)
        for point, betas in clusters.items():
            xx, yy = project(*point)
            trace_marker(d, xx, yy, "circle", style.colour(style.EMIT), 12)
            text(d, xx + 18, yy + 10, "E-MIT beta " + "/".join(str(b) for b in betas), 15, fill=style.colour(style.EMIT))
            if len(betas) > 1:
                overlap.append({"scenario": scenario, "method": style.EMIT, "betas": betas, "point": point})
        baseline_points = {}
        for method in METHODS[1:]:
            values = {tuple(style.num(sensitivity[scenario, method, b]["metrics"][k]) for k in ("Cost_ctl", "L")) for b in BETAS}
            if len(values) != 1:
                raise ValueError(f"Baseline Cost_ctl/L is not constant: {scenario}/{method}")
            point = next(iter(values))
            baseline_points.setdefault(point, []).append(method)
        for point, methods in baseline_points.items():
            xx, yy = project(*point)
            for method in methods:
                trace_marker(d, xx, yy, "square" if method == style.RATE else "diamond", style.colour(method), 17 if method == style.RATE else 12, hollow=len(methods) > 1)
            labels = " + ".join(style.SHORT[m] for m in methods)
            anchor = "end" if xx > x + width * .65 else "start"
            label_x = xx - 18 if anchor == "end" else xx + 18
            label_y = yy + 34 if scenario == "E2" and methods == [style.NEED] else yy - 29
            text(d, label_x, label_y, labels, 15, anchor=anchor, bold=True)
            text(d, label_x, label_y - 22, "one constant point; all beta", 14, anchor=anchor, fill=style.GREY)
            if len(methods) > 1:
                overlap.append({"scenario": scenario, "methods": methods, "betas": list(BETAS), "point": point})
        text(d, x, 386, "E-MIT: sampled restricted reoptimization; baseline schedules fixed.", 16, fill=style.GREY)
    caption(d, data, data["_report_sha"], [
        "E1 Rate and Need* coincide exactly; their shared point carries a square and diamond. Coincident E-MIT beta values are grouped.",
        "Rate/Need* Cost_ctl and L are constant across beta; each has one point. No line implies a continuous trade-off or frontier.",
    ], primary=False)
    return name, d, metadata(data, name, used, {"plotted_metrics": ["Cost_ctl", "L"], "x_display_scale": 1000, "units": {"x": UNITS["Cost_ctl"], "y": UNITS["L"]}, "coincident_points": overlap, "points": [{"scenario": c["scenario"], "method": c["method"], "beta": c["beta"], "Cost_ctl": c["metrics"]["Cost_ctl"], "L": c["metrics"]["L"]} for c in used], "baseline_rule": "One constant Cost_ctl/L point per baseline; beta rescoring does not move it", "frontier_claim": False})


def f09(sensitivity, data):
    name = NAMES[8]
    d = base("Beta response | same-beta method comparisons", "alpha = 1 | equally spaced sampled beta values | Cost_ctl and L are baseline constants; baseline J is rescoring only")
    method_legend(d)
    used = [sensitivity[s, m, b] for s in SCENARIOS for m in METHODS for b in BETAS]
    keys = ("Cost_ctl", "L", "J")
    for row, scenario in enumerate(SCENARIOS):
        for col, key in enumerate(keys):
            x, y, width, height = 120 + col * 520, 735 - row * 355, 350, 225
            values = [[style.num(sensitivity[scenario, method, beta]["metrics"][key]) for beta in BETAS] for method in METHODS]
            if key != "J" and any(len(set(v)) != 1 for v in values[1:]):
                raise ValueError("Expected fixed baseline Cost_ctl and L")
            ymax, step = style.nice_limit(max(v for series in values for v in series))
            text(d, x, y + height + 48, f"{scenario} | {key}", 22, bold=True)
            label = "Proxy units (controlled)" if key == "Cost_ctl" else "Squared quota-flight differences" if key == "L" else "Mixed units; compare within beta"
            text(d, x, y + height + 20, label, 15, fill=style.GREY)
            c = style.line_chart(d, (x, y, width, height), [list(enumerate(v)) for v in values], ymax, step, METHODS, list(range(4)), [str(b) for b in BETAS])
            # Larger Rate square remains visible around a smaller Need* diamond
            # when frozen baselines are coincident, especially throughout E1.
            c.lines[1].strokeWidth = 4.2
            c.lines[1].symbol.size = 11
            c.lines[2].strokeWidth = 2.2
            c.lines[2].symbol.size = 6.5
            text(d, x + width / 2, y - 53, "beta (sampled; equal spacing)", 15, anchor="middle")
            if scenario == "E1":
                text(d, x + width / 2, y + height - 21, "Rate = Need* at every beta", 13, anchor="middle", fill=style.GREY)
    caption(d, data, data["_report_sha"], [
        "J = Cost_ctl + beta*L (mixed units): compare methods only at the same beta within the same scenario and cohort.",
        "E-MIT reoptimizes within fixed Stage-1 totals. Baseline Cost/L do not move; changes in baseline J are rescoring only.",
    ], primary=False)
    return name, d, metadata(data, name, used, {"plotted_metrics": keys, "metric_units": {k: UNITS[k] for k in keys}, "betas": list(BETAS), "beta_spacing": "categorical, equal spacing; not log or linear numeric distance", "baseline_cost_and_load_constant": True, "baseline_J": "fixed schedule rescored at each beta", "comparison_constraint": "same scenario, cohort, alpha and beta", "values": [{"scenario": c["scenario"], "method": c["method"], "beta": c["beta"], "metrics": {k: c["metrics"][k] for k in keys}} for c in used]})


def save_figure(root, name, d, meta):
    svg_path = safe_write_path(root, OUT / f"{name}.svg")
    png_path = safe_write_path(root, OUT / f"{name}.png")
    svg = renderSVG.drawToString(d, fontHacks={style.FONT: {"family": "Bitstream Vera Sans"}, style.BOLD: {"family": "Bitstream Vera Sans", "weight": "bold"}})
    svg = svg.replace("<svg ", '<svg fill="none" ', 1)
    svg = re.sub(r"<!DOCTYPE.*?>", "", svg, flags=re.S)
    svg = svg.replace("<title>...</title>", f"<title>{STATUS}: {name}</title>")
    svg = svg.replace("<desc>...</desc>", "<desc>Frozen source values only; exploratory report figure; all periods are zero-based. Full scientific scope, units, exact values and provenance are in metadata.</desc>")
    rules = []
    for filename, weight in (("Vera.ttf", "normal"), ("VeraBd.ttf", "bold")):
        encoded = base64.b64encode((style.FONT_DIR / filename).read_bytes()).decode("ascii")
        rules.append("@font-face{font-family:'Bitstream Vera Sans';font-weight:" + weight + ";src:url(data:font/ttf;base64," + encoded + ") format('truetype');}")
    payload = '<metadata id="report-package-v1">' + escape(json.dumps(meta, ensure_ascii=False, sort_keys=True, separators=(",", ":"))) + '</metadata>'
    svg = re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + '<defs><style type="text/css"><![CDATA[' + "".join(rules) + ']]></style></defs>' + payload, svg, count=1)
    ET.fromstring(svg)
    safe_write_path(root, OUT / f"{name}.svg")
    svg_path.write_text(svg, encoding="utf-8", newline="\n")
    pdf = pdfium.PdfDocument(renderPDF.drawToString(d))
    page = pdf[0]
    bitmap = page.render(scale=SCALE)
    pil = bitmap.to_pil()
    if pil.size != (2400, 1800):
        raise ValueError(f"Unexpected native PNG size: {pil.size}")
    safe_write_path(root, OUT / f"{name}.png")
    pil.save(png_path, format="PNG", compress_level=9)
    pil.close()
    bitmap.close()
    page.close()
    pdf.close()
    return {"figure_id": name, "png": png_path.relative_to(root).as_posix(), "svg": svg_path.relative_to(root).as_posix(), "png_sha256": sha(png_path), "svg_sha256": sha(svg_path), "png_dimensions": [2400, 1800], "metadata": meta}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    report_path = confined_read(root, INPUT)
    manifest = json.loads(confined_read(root, MANIFEST).read_text(encoding="utf-8"))
    protected = manifest["protected_files_sha256"]
    data = json.loads(report_path.read_text(encoding="utf-8"))
    if data["research_status"] != STATUS:
        raise ValueError("Reporting data lacks the required exploratory status")
    data["_report_sha"] = sha(report_path)
    for relative, expected in protected.items():
        if sha(confined_read(root, Path(relative))) != expected:
            raise ValueError(f"Protected source changed: {relative}")
    for relative, value in data["sources"].items():
        expected = value if isinstance(value, str) else value["sha256"]
        if sha(confined_read(root, Path(relative))) != expected:
            raise ValueError(f"Reporting source hash mismatch: {relative}")
    primary = index_cases(data["primary"])
    sensitivity = index_cases(data["sensitivity"])
    if set(primary) != {(s, m, 1) for s in SCENARIOS for m in METHODS}:
        raise ValueError("Expected exactly the six frozen primary cases")
    if set(sensitivity) != {(s, m, b) for s in SCENARIOS for m in METHODS for b in BETAS}:
        raise ValueError("Expected exactly the twenty-four frozen sensitivity cases")
    figures = [f01(primary, data)]
    for i, scenario in enumerate(SCENARIOS):
        for j, method in enumerate(METHODS):
            figures.append(dynamics(primary, scenario, method, data, NAMES[1 + i * 3 + j]))
    figures.extend((f08(sensitivity, data), f09(sensitivity, data)))
    # Check all eighteen final paths before making the output directory.
    for name, _, _ in figures:
        for suffix in (".png", ".svg"):
            safe_write_path(root, OUT / f"{name}{suffix}")
    (root / OUT).mkdir(parents=True, exist_ok=True)
    output = [save_figure(root, *figure) for figure in figures]
    for relative, expected in protected.items():
        if sha(confined_read(root, Path(relative))) != expected:
            raise ValueError(f"Protected source changed during rendering: {relative}")
    print(json.dumps({"research_status": STATUS, "renderer": "ReportLab SVG / PDFium PNG; embedded Vera fonts", "source_sha256": data["_report_sha"], "protected_source_count": len(protected), "figures": output}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
