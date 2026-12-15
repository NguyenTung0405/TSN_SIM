"""Four deterministic scientific-review chart pairs; EXPLORATORY_NOT_FINAL.

Run with bundled dependencies/python/python.exe -B scripts/plot_scientific_review.py.
Reads only the scientific JSON, protected font/style helpers and preservation
manifest. Executes no simulation engine. The only writes are eight PNG/SVG
files beneath results/scientific_review/figures. No GUI or dependency install.
"""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import importlib.util
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET


sys.dont_write_bytecode = True
STATUS = "EXPLORATORY_NOT_FINAL"
SCRIPT = Path(__file__).absolute()
ROOT = SCRIPT.parents[1]
SOURCE = Path("results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json")
OUT = Path("results/scientific_review/figures")
MANIFEST = Path("results/scientific_review/verification/PRE_SCIENTIFIC_MANIFEST.json")
GROUPS = ("G1", "G2", "G3", "G4", "G5")
GROUP_COLOURS = ("#0072B2", "#E69F00", "#009E73", "#CC79A7", "#666666")
CASE_IDS = (
    "REFERENCE_V2_OR_E2",
    "AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC",
    "UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC",
    "UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2",
)
CASE_LABELS = ("Ref", "Aircraft-only", "Uniform A320", "Uniform ATR", "Rotate +1", "Rotate +2")
NAMES = (
    "01_reference_aggregate_proxy_cost_curves",
    "02_e2_g5_unused_slot_timeline",
    "03_phase1_totals_by_cost_case",
    "04_all_flight_delay_by_cost_case",
)


def plain(path, *, output=False):
    """Reject links and Windows reparse points before reading or writing."""
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if os.path.lexists(part):
            info = part.lstat()
            if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0)
                    & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
                raise ValueError("linked/reparse path rejected: " + str(part))
    if output and os.path.lexists(path):
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("non-regular/hard-linked output rejected: " + str(path))
    return path


def confined(root, path, *, output=False):
    path = plain(path, output=output)
    if not path.is_relative_to(root):
        raise ValueError("path escapes root: " + str(path))
    if output and (path.parent != root / OUT or path.stem not in NAMES
                   or path.suffix not in (".png", ".svg")):
        raise ValueError("only the eight declared figure outputs are permitted")
    return path


def write_bytes(path, content):
    output = confined(ROOT, path, output=True)
    flags = os.O_WRONLY | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(output, flags, 0o600)
    try:
        opened = os.fstat(descriptor)
        current = plain(output, output=True).lstat()
        if (not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1
                or (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino)):
            raise ValueError("output identity/link check failed before write")
        os.ftruncate(descriptor, 0)
        with os.fdopen(descriptor, "wb", closefd=False) as handle:
            handle.write(content)
    finally:
        os.close(descriptor)


def preservation(root):
    manifest = json.loads(confined(root, root / MANIFEST).read_text(encoding="utf-8"))
    entries = manifest["protected_files_sha256"]
    if len(entries) != 185:
        raise ValueError("expected the 185-file pre-scientific manifest")
    changed = []
    for relative, expected in entries.items():
        if hashlib.sha256(confined(root, root / relative).read_bytes()).hexdigest() != expected:
            changed.append(relative)
    if changed:
        raise ValueError("protected files changed: " + ", ".join(changed))
    return {"protected_count": len(entries), "all_preserved": True}


def load_helpers(root):
    helper = confined(root, root / "scripts/plot_e1_e2_audit.py")
    spec = importlib.util.spec_from_file_location("read_only_audit_plot_style", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def finite(value):
    if value is None or isinstance(value, bool):
        raise ValueError("metric must be an explicit finite value")
    result = float(Fraction(str(value)))
    if not math.isfinite(result):
        raise ValueError("non-finite metric")
    return result


def group_legend(h, d, y=909):
    for index, group in enumerate(GROUPS):
        x = 115 + index * 290
        colour = h.colors.HexColor(GROUP_COLOURS[index])
        d.add(h.Line(x, y + 5, x + 34, y + 5, strokeColor=colour, strokeWidth=4))
        h.text(d, x + 45, y, group, 18, bold=True)


def base(h, title, subtitle):
    return h.base(title, subtitle)


def reference_curves(h, data):
    from reportlab.graphics.shapes import Circle
    rows = data["stage1_costs"]
    d = base(h, "Phase 1 reference aggregate proxy cost curves",
             "E1 balanced V2 / E2 frozen cohort | uniform slots over [120,240) | normal prefix and recovery retained")
    group_legend(h, d)
    ymax, step = h.nice_limit(max(finite(row["Cost_ctl_proxy"]) for row in rows))
    for index, scenario in enumerate(("E1", "E2")):
        x, y, width, height = 115 + 785 * index, 220, 645, 560
        h.text(d, x, 855, scenario, 24, bold=True)
        h.text(d, x, 820, "Controlled-cohort proxy cost (paper units)", 18, fill=h.GREY)
        series = []
        selected = []
        for group in GROUPS:
            group_rows = sorted((row for row in rows if row["scenario"] == scenario
                                 and row["group_id"] == group), key=lambda row: row["aggregate_quota"])
            cap = 10 if group in GROUPS[:3] else 8
            if [row["aggregate_quota"] for row in group_rows] != list(range(cap + 1)):
                raise ValueError("incomplete reference aggregate table")
            series.append([(row["aggregate_quota"], finite(row["Cost_ctl_proxy"])) for row in group_rows])
            chosen = [row for row in group_rows if row["selected"]]
            if len(chosen) != 1:
                raise ValueError("expected one frozen selected aggregate per group")
            selected.append(chosen[0])
        chart = h.line_chart(d, (x, y, width, height), series, ymax, step, x_values=list(range(11)))
        for line_index, colour in enumerate(GROUP_COLOURS):
            chart.lines[line_index].strokeColor = h.colors.HexColor(colour)
        for group_index, row in enumerate(selected):
            xx = x + row["aggregate_quota"] * width / 10
            yy = y + finite(row["Cost_ctl_proxy"]) * height / ymax
            d.add(Circle(xx, yy, 6, fillColor=h.colors.HexColor(GROUP_COLOURS[group_index]),
                         strokeColor=h.colors.white, strokeWidth=1.5))
        h.text(d, x + width / 2, 160, "Aggregate resource A (two degraded periods combined)", 17, anchor="middle")
    h.footer(d, "Dots mark the frozen phase 1 selected totals. All flights are scheduled before the fixed cost cohort is filtered.",
             "The aggregate proxy is a phase 1 objective; it differs from the later per-period schedule cost and is not global J.")
    return d


def used(value):
    if type(value) is not bool:
        raise ValueError("slot trace used flag must be boolean")
    return value


def unused_timeline(h, data):
    from reportlab.graphics.shapes import Circle, Polygon
    d = base(h, "E2 G5: slot timing explains unused baseline quota",
             "Rate versus Need* TSN | two degraded windows [120,180), [180,240) | recovery starts at minute 240")
    x, width = 145, 1300
    xmin, xmax = 115, 245
    coord = lambda value: x + (value - xmin) * width / (xmax - xmin)
    traces = {}
    requests = set()
    for method in (h.RATE, h.NEED):
        rows = sorted((row for row in data["slot_traces"] if row["scenario"] == "E2"
                       and row["method"] == method and row["group_id"] == "G5"
                       and 120 <= finite(row["slot_min"]) <= 240), key=lambda row: finite(row["slot_min"]))
        if not rows or len({finite(row["slot_min"]) for row in rows}) != len(rows):
            raise ValueError("missing or duplicate G5 baseline timeline starts")
        for row in rows:
            used(row["used"])
            for key in ("assigned_request_min", "next_request_min_before"):
                value = row.get(key)
                if value is not None and 120 <= finite(value) < 240:
                    requests.add(finite(value))
        traces[method] = rows
    if not requests:
        raise ValueError("timeline requires explicit request evidence")
    for period_start, period_end, caption in ((120, 180, "Degraded period 2"), (180, 240, "Degraded period 3")):
        d.add(h.Rect(coord(period_start), 255, coord(period_end) - coord(period_start), 530,
                     strokeColor=None, fillColor=h.SHADE))
        h.text(d, (coord(period_start) + coord(period_end)) / 2, 810, caption, 19, anchor="middle", bold=True)
    for request in sorted(requests):
        xx = coord(request)
        d.add(h.Line(xx, 260, xx, 765, strokeColor=h.GREY, strokeWidth=1, strokeDashArray=[3, 4]))
        d.add(Polygon([xx - 7, 768, xx + 7, 768, xx, 754], fillColor=h.INK, strokeColor=None))
        h.text(d, xx, 850, f"Request a = {request:g}", 18, anchor="middle", bold=True)
    for method, yy in ((h.RATE, 625), (h.NEED, 385)):
        h.text(d, 90, yy + 68, h.SHORT[method], 23, bold=True, fill=h.colour(method))
        d.add(h.Line(coord(120), yy, coord(240), yy, strokeColor=h.GREY, strokeWidth=1.2))
        for row in traces[method]:
            slot, is_used = finite(row["slot_min"]), used(row["used"])
            xx = coord(slot)
            d.add(Circle(xx, yy, 9, fillColor=h.colour(method) if is_used else h.colors.white,
                         strokeColor=h.colour(method), strokeWidth=2.5))
            h.text(d, xx, yy - 33, f"{slot:g}", 18, anchor="middle", bold=True)
            if is_used:
                request = finite(row["assigned_request_min"])
                h.text(d, xx, yy + 31, f"used: a = {request:g}", 17, anchor="middle", fill=h.colour(method))
            else:
                next_request = row.get("next_request_min_before")
                label = "unused"
                if next_request is not None:
                    label += f" (next a = {finite(next_request):g})"
                h.text(d, xx, yy - 61, label, 15, anchor="middle", fill=h.GREY)
        first_period_used = sum(used(row["used"]) and finite(row["slot_min"]) < 180 for row in traces[method])
        h.text(d, 1450, yy + 68, f"Admissions in [120,180): {first_period_used}", 16, anchor="end", fill=h.GREY)
    for xx, caption, filled in ((180, "Allocated slot unused / expired", False), (690, "Allocated slot used", True)):
        d.add(Circle(xx, 913, 8, fillColor=h.INK if filled else h.colors.white, strokeColor=h.INK, strokeWidth=2))
        h.text(d, xx + 22, 907, caption, 18)
    h.text(d, 1180, 907, "Dashed vertical: request time", 18)
    h.text(d, 800, 190, "Abstract admission time (minutes); the slot at 240 belongs to recovery", 18, anchor="middle")
    h.footer(d, "Markers and request labels are read from the recorded slot trace; unused slots do not carry forward or move between groups.",
             "Positive quota need not produce an admission: an allocated start before the next request expires.")
    return d


def cost_index(data, h):
    cases = {}
    for case in data["cost_cases"]:
        key = case["scenario"], case["case_id"], case["method"]
        if key in cases or case["case_id"] not in CASE_IDS or case["method"] not in h.METHODS:
            raise ValueError("invalid or duplicate scientific cost case")
        if finite(case["beta"]) != 1:
            raise ValueError("cost diagnostics require beta 1")
        cases[key] = case
    expected = {(scenario, case, method) for scenario in ("E1", "E2")
                for case in CASE_IDS for method in h.METHODS}
    if set(cases) != expected:
        raise ValueError("all 48 predeclared cost cases are required")
    return cases


def numeric_axis(h, d, box, maximum, step):
    x, y, width, height = box
    tick = 0
    while tick <= maximum:
        yy = y + tick * height / maximum
        d.add(h.Line(x, yy, x + width, yy, strokeColor=h.GRID, strokeWidth=0.8))
        h.text(d, x - 12, yy - 5, f"{tick:g}", 16, anchor="end", fill=h.GREY)
        tick += step
    d.add(h.Line(x, y, x, y + height, strokeColor=h.GREY, strokeWidth=1))
    d.add(h.Line(x, y, x + width, y, strokeColor=h.GREY, strokeWidth=1))


def phase1_by_case(h, data, cases):
    d = base(h, "Phase 1 resource totals under six economic assumptions",
             "E-MIT restricted three-stage | reference plus five predeclared hypothetical economic diagnostics | beta = 1")
    group_legend(h, d)
    for index, scenario in enumerate(("E1", "E2")):
        x, y, width, height = 115 + 785 * index, 250, 645, 530
        h.text(d, x, 855, scenario, 24, bold=True)
        h.text(d, x, 820, "Aggregate quota (two degraded periods)", 18, fill=h.GREY)
        numeric_axis(h, d, (x, y, width, height), 28, 4)
        for case_index, case_id in enumerate(CASE_IDS):
            totals = cases[scenario, case_id, h.EMIT]["stage1_totals"]
            if set(totals) != set(GROUPS) or sum(totals.values()) != 24:
                raise ValueError("expected complete phase 1 totals summing to 24")
            centre = x + (case_index + 0.5) * width / 6
            bottom = y
            for group_index, group in enumerate(GROUPS):
                value = finite(totals[group])
                segment = value * height / 28
                colour = h.colors.HexColor(GROUP_COLOURS[group_index])
                d.add(h.Rect(centre - 33, bottom, 66, segment, strokeColor=h.colors.white,
                             strokeWidth=1, fillColor=colour))
                if value >= 1:
                    h.text(d, centre, bottom + segment / 2 - 5, f"{value:g}", 16, anchor="middle", bold=True,
                           fill=h.INK if group_index == 1 else h.colors.white)
                bottom += segment
            h.text(d, centre, bottom + 12, "24", 16, anchor="middle", bold=True)
            label = CASE_LABELS[case_index]
            lines = label.split(" ") if label.startswith("Uniform ") else [label]
            for line_index, line in enumerate(lines):
                h.text(d, centre, y - 34 - 23 * line_index, line, 16, anchor="middle")
        h.text(d, x + width / 2, 145, "Cost assumption (economic attributes only)", 17, anchor="middle")
    h.footer(d, "Ref = unchanged full economic reference; Aircraft-only = passenger component omitted; Uniform A320 / ATR = hypothetical proxies.",
             "Rotate +1 / +2 move ATR economic positions within original group-period buckets. Requests and capacity remain fixed; no wake inference.")
    return d


def delay_by_case(h, data, cases):
    d = base(h, "All-flight scheduling response to economic assumptions",
             "Total admission delay (TD_all) | same requests, capacity and cohort | reference plus hypothetical economic diagnostics")
    h.method_legend(d)
    values = {(scenario, method): [finite(cases[scenario, case_id, method]["metrics"]["TD_all_min"])
                                   for case_id in CASE_IDS]
              for scenario in ("E1", "E2") for method in h.METHODS}
    ymax, step = h.nice_limit(max(value for row in values.values() for value in row))
    for index, scenario in enumerate(("E1", "E2")):
        x, y, width, height = 115 + 785 * index, 250, 645, 530
        h.text(d, x, 855, scenario, 24, bold=True)
        h.text(d, x, 820, "TD_all (minutes; all 144 flights)", 18, fill=h.GREY)
        h.line_chart(d, (x, y, width, height),
                     [list(enumerate(values[scenario, method])) for method in h.METHODS],
                     ymax, step, h.METHODS, list(range(6)), CASE_LABELS)
        # The literal diagnostic sets a large vertical range. Exact E-MIT point
        # labels keep its small response visible without truncating that axis.
        for point_index, value in enumerate(values[scenario, h.EMIT]):
            xx = x + point_index * width / 5
            xx += 10 if point_index == 0 else -10 if point_index == 5 else 0
            h.text(d, xx, y + value * height / ymax - 27, f"{value:g}", 15,
                   anchor="middle", bold=True, fill=h.colour(h.EMIT))
        h.text(d, x + width / 2, 170, "Cost assumption (categorical order; equal spacing)", 17, anchor="middle")
    h.footer(d, "Numeric labels are E-MIT TD_all. Baseline plans stay fixed; flat traces are expected. E1 Rate / Need* curves overlap.",
             "Economic assumptions can change E-MIT scheduling. These price diagnostics do not establish a performance ranking or research robustness.",
             "Uniform A320 / ATR are hypothetical economic proxies; rotations change economic positions within original group-period buckets.")
    return d


def save(h, root, name, drawing, source_sha256):
    svg = h.renderSVG.drawToString(drawing, fontHacks={
        h.FONT: {"family": "Bitstream Vera Sans"},
        h.BOLD: {"family": "Bitstream Vera Sans", "weight": "bold"},
    })
    svg = svg.replace("<svg ", '<svg fill="none" ', 1)
    svg = re.sub(r"<!DOCTYPE.*?>", "", svg, flags=re.S)
    svg = svg.replace("<title>...</title>", f"<title>{STATUS}: {name}</title>")
    svg = svg.replace("<desc>...</desc>", "<desc>Generated from SCIENTIFIC_RESULTS_EXPLORATORY.json; "
                      f"source SHA256 {source_sha256}; {STATUS}; ReportLab with embedded fonts.</desc>")
    rules = []
    for filename, weight in (("Vera.ttf", "normal"), ("VeraBd.ttf", "bold")):
        encoded = base64.b64encode((h.FONT_DIR / filename).read_bytes()).decode("ascii")
        rules.append("@font-face{font-family:'Bitstream Vera Sans';font-weight:" + weight
                     + ";src:url(data:font/ttf;base64," + encoded + ") format('truetype');}")
    svg = re.sub(r"(<svg\b[^>]*>)", r"\1" + '<defs><style type="text/css"><![CDATA['
                 + "".join(rules) + "]]></style></defs>", svg, count=1)
    ET.fromstring(svg)
    if svg.count(STATUS) < 4 or "AUDIT_RESULTS_EXPLORATORY" in svg:
        raise ValueError("scientific SVG must have current source metadata and exploratory labels")
    png_buffer = BytesIO()
    pdf = h.pdfium.PdfDocument(h.renderPDF.drawToString(drawing))
    page = pdf[0]
    bitmap = page.render(scale=1.5)
    pil = bitmap.to_pil()
    if pil.size != (2400, 1560):
        raise ValueError("unexpected raster dimensions")
    pil.save(png_buffer, format="PNG", compress_level=9)
    pil.close()
    bitmap.close()
    page.close()
    pdf.close()
    outputs = {}
    for extension, content in (("svg", svg.encode("utf-8")), ("png", png_buffer.getvalue())):
        path = root / OUT / (name + "." + extension)
        write_bytes(path, content)
        outputs[extension] = str(path.relative_to(root)).replace("\\", "/")
        outputs[extension + "_sha256"] = hashlib.sha256(content).hexdigest()
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    plain(SCRIPT)
    root = plain(args.root)
    if root != plain(ROOT):
        raise ValueError("--root must be this script's project root")
    before = preservation(root)
    source = confined(root, root / SOURCE)
    source_bytes = source.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    data = json.loads(source_bytes)
    if data["research_status"] != STATUS:
        raise ValueError("expected EXPLORATORY_NOT_FINAL scientific JSON")
    h = load_helpers(root)
    cases = cost_index(data, h)
    figures = [reference_curves(h, data), unused_timeline(h, data),
               phase1_by_case(h, data, cases), delay_by_case(h, data, cases)]
    output_dir = confined(root, root / OUT)
    output_dir.mkdir(parents=True, exist_ok=True)
    plain(output_dir)
    # Validate every prospective target before the first figure is written.
    for name in NAMES:
        for extension in ("png", "svg"):
            confined(root, output_dir / (name + "." + extension), output=True)
    outputs = [save(h, root, name, drawing, source_sha256) for name, drawing in zip(NAMES, figures)]
    after = preservation(root)
    print(json.dumps({"research_status": STATUS, "renderer": "ReportLab embedded-font SVG + PDFium PNG",
                      "source": str(SOURCE).replace("\\", "/"), "source_sha256": source_sha256,
                      "preservation_before": before, "preservation_after": after,
                      "figure_count": len(outputs), "figures": outputs}, indent=2))


if __name__ == "__main__":
    main()
