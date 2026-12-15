"""One local web server for the whole E-MIT study (standard library only).

    python -B -m emit_site.server --open     # serves http://127.0.0.1:8770/ and opens the story at the Huang replication act
    python -B -m emit_site.server --check    # self-test, then exit

Routes (single origin, binds to 127.0.0.1 only):
    /                 the E-MIT story (screens driven by the Beijing solver)
    /s06              S06 Huang experiment suite, story style (runs the Beijing solver)
    /story, /lab      Beijing technical pages (replication of Huang et al. 2019)
    /tsn/             Tan Son Nhat ARR application
    /api/oracle       read-only summary of the stored exhaustive-search files
    /api/sensitivity  read-only view of the stored capacity sweep (SENSITIVITY_CAPACITY_E1_E2.csv)
    /api/inputs       read-only ledger: where each TSN input comes from (paper / assumed / derived), read from the input files
    /api/...          the existing JSON APIs of the two apps, unchanged

This module adds no model code. It only dispatches requests to the two
existing handlers (beijing_emit.server.Handler, tsn_live.server.Handler) and
injects a small navigation bar into the two Beijing technical pages.
"""
from __future__ import annotations

import argparse
import json
import socket
import sys
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from beijing_emit import server as bj          # noqa: E402
from tsn_live import engine, server as tsn     # noqa: E402

WEB = (Path(__file__).parent / "web").resolve()
TSN_WEB = tsn.WEB
BJ_WEB = bj.WEB

# Beijing entry pages that get the small navigation bar: public path -> file on disk.
# (/tsn/ has its own header in the shared style and is served unchanged.)
PAGES = {
    "/lab": BJ_WEB / "index.html",
    "/index.html": BJ_WEB / "index.html",
    "/story": BJ_WEB / "story.html",
    "/story.html": BJ_WEB / "story.html",
}
# The TSN JSON API keeps its original names; they do not collide with Beijing's.
TSN_API = ("/api/meta", "/api/solve")

NAV_CSS = '<link rel="stylesheet" href="/portal/nav.css">'
NAV_JS = '<script src="/portal/nav.js" defer></script>'


OUT = (ROOT / "tsn_live" / "outputs").resolve()


def oracle_summary():
    """Read-only view of the stored exhaustive-search files for the proof screen. No recomputation."""
    rows = []
    for f in sorted(OUT.glob("ORACLE_E*_cap*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        rows.append({
            "scenario": d["scenario"], "capacity": d["capacity"], "alpha": d["alpha"], "beta": d["beta"],
            "emit_J": d["emit_J"], "global_min_J": d["global_min_J"], "emit_gap_pct": d["emit_gap_pct"],
            "rate_J": d["rate_J"], "need_star_J": d["need_star_J"],
            "plans_enumerated": d["plans_enumerated"], "plans_complete": d["plans_complete"],
            "stored_code_sha256": d["code_sha256"][:12],
        })
    rows.sort(key=lambda r: (r["scenario"], r["capacity"]))
    recheck = {}
    rf = OUT / "ORACLE_RECHECK_20261028.json"
    if rf.is_file():
        rc = json.loads(rf.read_text(encoding="utf-8"))
        recheck = {"all_match": rc.get("all_match"), "note": rc.get("note")}
    return {"rows": rows, "current_code_sha256": engine.code_sha256()[:12], "recheck": recheck}


def sensitivity_summary():
    """Read-only view of the stored capacity sweep. One row per (scenario, capacity, method). No recomputation."""
    import csv
    rows = []
    with (OUT / "SENSITIVITY_CAPACITY_E1_E2.csv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({"scenario": r["scenario"], "capacity": int(r["reduced_capacity"]), "beta": float(r["beta"]),
                         "method": r["method"], "status": r["status"],
                         "cost": float(r["Cost_ctl"]) if r["Cost_ctl"] else None,
                         "L": int(r["L"]) if r["L"] else None, "J": float(r["J"]) if r["J"] else None})
    prov = json.loads((OUT / "SENSITIVITY_PROVENANCE.json").read_text(encoding="utf-8"))
    return {"rows": rows, "stored_code_sha256": prov["code_sha256"][:12], "current_code_sha256": engine.code_sha256()[:12],
            "metrics_note": prov.get("metrics_note")}


def inputs_summary():
    """Read-only ledger of where each TSN input comes from, read from the input files themselves.

    kind: "paper"   = taken from Huang et al. 2019 (Table 3, Eq. 11)
          "assumed" = numbers the team chose for the synthetic scenario (provenance column of the file says so)
          "derived" = computed from the two above by a stated rule
    Every value and every tag comes from the files; this function only groups and formats them. No recomputation.
    """
    import csv
    from collections import Counter

    def rows(rel):
        with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))

    contract = json.loads((ROOT / engine.CONTRACT_V2).read_text(encoding="utf-8"))
    cost_csv = contract["aircraft_proxy"]["cost_inputs_csv"]
    cap = rows("data/capacity_by_period.csv")
    grp = rows("data/groups.csv")
    fl = rows("data/flights_E1_timing_provisional_144.csv")
    cost = rows(cost_csv)
    coh = rows("data/control_cohort_TSNR3_FIXED113_REVIEW.csv")
    fl2 = rows("data/e2/flights_E2_EXPLORATORY.csv")
    coh2 = rows("data/e2/control_cohort_E2_EXPLORATORY.csv")

    one = lambda vals: sorted(set(vals))
    types = {}
    for r in cost:
        t = types.setdefault(r["physical_type_assumed"], {"n": 0, "ac": set(), "pax": set(), "paxc": set(), "per_min": set(), "ev": set(), "ok": set()})
        t["n"] += 1
        t["ac"].add(float(r["aircraft_cost_per_hour_paper_units"])); t["pax"].add(int(r["passenger_count_assumed"]))
        t["paxc"].add(float(r["passenger_cost_per_person_hour_paper_units"])); t["per_min"].add(float(r["cost_paper_units_per_delay_min"]))
        t["ev"].add(r["source_evidence"]); t["ok"].add(r["approval_status"])
    for name, t in types.items():
        if not all(len(t[k]) == 1 for k in ("ac", "pax", "paxc", "per_min")):
            raise ValueError("cost file is not constant within aircraft type " + name)
        t.update({k: next(iter(t[k])) for k in ("ac", "pax", "paxc", "per_min")})
        # chi phí mỗi phút = (chi phí tàu + số khách × chi phí khách) / 60; kiểm lại công thức trên chính file
        t["formula_ok"] = abs((t["ac"] + t["pax"] * t["paxc"]) / 60 - t["per_min"]) < 1e-9
    order = sorted(types, key=lambda k: -types[k]["n"])
    reduced = [int(r["period_display"]) for r in cap if r["phase"] == "REDUCED"]
    normal_caps = one(int(r["sector_cap_per_period"]) for r in cap if r["phase"] != "REDUCED")
    reduced_caps = one(int(r["sector_cap_per_period"]) for r in cap if r["phase"] == "REDUCED")
    lengths = one(int(r["end_min"]) - int(r["start_min"]) for r in cap)
    demand_periods = sum(1 for r in cap if int(r["demand_total"]) > 0)
    reasons = Counter(r["selection_reason"] for r in coh)
    reasons2 = Counter(r["selection_reason"] for r in coh2)
    e2_by_group = Counter(r["group_id"] for r in fl2)
    tag = lambda vals: " / ".join(one(vals))

    items = [
        {"kind": "paper", "what": "Chi phí tàu bay mỗi giờ chậm",
         "values": [{"label": k, "value": types[k]["ac"]} for k in order], "unit": "đơn vị/giờ",
         "basis": "Bảng 3, Huang 2019", "file": cost_csv, "tag": tag(e for k in order for e in types[k]["ev"])},
        {"kind": "paper", "what": "Chi phí hành khách mỗi giờ chậm",
         "values": [{"label": "mỗi khách", "value": v} for v in one(types[k]["paxc"] for k in order)], "unit": "đơn vị/người·giờ",
         "basis": "Công thức (11), Huang 2019", "file": cost_csv, "tag": tag(e for k in order for e in types[k]["ev"])},
        {"kind": "assumed", "what": "Kỳ điều tiết",
         "values": [{"label": "mỗi kỳ", "value": lengths[0], "note": "phút"}, {"label": "tổng", "value": len(cap), "note": "kỳ"},
                    {"label": "có cầu", "value": demand_periods, "note": "kỳ"}],
         "unit": "", "basis": "", "file": "data/capacity_by_period.csv", "tag": tag(r["provenance"] for r in cap)},
        {"kind": "assumed", "what": "Năng lực phân khu ARR",
         "values": [{"label": "bình thường", "value": normal_caps[0]}] + [{"label": "kỳ " + " và ".join(map(str, reduced)), "value": v} for v in reduced_caps],
         "unit": "chuyến/kỳ", "basis": "giả định của nhóm, không phải năng lực công bố", "file": "data/capacity_by_period.csv", "tag": tag(r["provenance"] for r in cap)},
        {"kind": "assumed", "what": "Hạn ngạch tối đa mỗi nhóm (K)",
         "values": [{"label": r["group_id"], "value": int(r["nominal_cap_per_period"])} for r in grp], "unit": "chuyến/kỳ",
         "basis": "5 nhóm luồng trừu tượng", "file": "data/groups.csv", "tag": tag(r["provenance"] for r in grp)},
        {"kind": "assumed", "what": "Cầu mỗi kỳ theo nhóm (E1)",
         "values": [{"label": r["group_id"], "value": int(r["new_demand_per_active_period"])} for r in grp] + [{"label": "tổng", "value": len(fl)}],
         "unit": "chuyến", "basis": "", "file": "data/groups.csv", "tag": tag(r["provenance"] for r in grp)},
        {"kind": "assumed", "what": "Cơ cấu tàu bay và số khách",
         "values": [{"label": k, "value": types[k]["n"], "note": str(types[k]["pax"]) + " khách"} for k in order], "unit": "chuyến",
         "basis": "loại tàu chỉ dùng để gán chi phí", "file": cost_csv, "tag": tag(o for k in order for o in types[k]["ok"])},
        {"kind": "assumed", "what": "Kịch bản E2: cầu lệch",
         "values": [{"label": g, "value": e2_by_group[g]} for g in sorted(e2_by_group)], "unit": "chuyến",
         "basis": "", "file": "data/e2/flights_E2_EXPLORATORY.csv", "tag": tag(r["research_status"] for r in fl2)},
        {"kind": "derived", "what": "Thời điểm xin vào phân khu của từng chuyến",
         "values": [{"label": "chuyến", "value": len(fl)}], "unit": "",
         "basis": "quy tắc: rải đều giữa kỳ, so le theo nhóm", "file": "data/flights_E1_timing_provisional_144.csv",
         "tag": tag(r["timing_rule_id"] + " · " + r["timing_approval_status"] for r in fl)},
        {"kind": "derived", "what": "Đơn giá chi phí chậm chuyến mỗi phút của từng chuyến",
         "values": [{"label": k, "value": types[k]["per_min"]} for k in order], "unit": "đơn vị/phút",
         "basis": "(chi phí tàu + số khách × chi phí khách) / 60", "file": cost_csv,
         "formula_ok": all(types[k]["formula_ok"] for k in order), "tag": "Huang2019_Table3 + Eq11"},
        {"kind": "derived", "what": "Nhóm chuyến dùng để tính chi phí",
         "values": [{"label": "E1", "value": len(coh)}, {"label": "E2", "value": len(coh2)}], "unit": "chuyến",
         "basis": "các chuyến xin vào từ lúc suy giảm, cộng các chuyến trước đó bị dồn sang",
         "file": "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
         "parts": {"E1": dict(reasons), "E2": dict(reasons2)}, "tag": tag(reasons) },
    ]
    return {"items": items, "counts": dict(Counter(i["kind"] for i in items))}


def inject_nav(html: bytes) -> bytes:
    text = html.decode("utf-8")
    if "</head>" not in text or "</body>" not in text:
        raise ValueError("entry page has no </head> or </body>")
    text = text.replace("</head>", NAV_CSS + "\n</head>", 1)
    text = text.replace("</body>", NAV_JS + "\n</body>", 1)
    return text.encode("utf-8")


class Handler(tsn.Handler, bj.Handler):
    """Dispatcher. tsn.Handler supplies _send/_json/log_message, bj.Handler supplies respond/do_POST."""

    server_version = "EMITSite/1"

    def log_message(self, fmt, *args):
        sys.stderr.write("[emit_site] " + fmt % args + "\n")

    def _page(self, path_on_disk: Path, inject: bool):
        body = path_on_disk.read_bytes()
        if inject:
            body = inject_nav(body)
        return self._send(200, body, "text/html; charset=utf-8")

    def _static(self, root: Path, rel: str):
        target = (root / rel).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            return self._json(404, {"error": "not found"})
        import mimetypes
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        return self._send(200, target.read_bytes(), ctype)

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path in ("/", ""):
                return self._page(WEB / "index.html", inject=False)
            if path.startswith("/portal/"):
                return self._static(WEB, path[len("/portal/"):])
            if path == "/s06":
                return self._page(WEB / "s06.html", inject=False)
            if path in PAGES:
                return self._page(PAGES[path], inject=True)
            if path == "/tsn/":
                return self._page(TSN_WEB / "index.html", inject=False)
            if path == "/tsn":
                self.send_response(301)
                self.send_header("Location", "/tsn/")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            if path.startswith("/tsn/"):
                return self._static(TSN_WEB, path[len("/tsn/"):])
            if path == "/api/oracle":
                return self._json(200, oracle_summary())
            if path == "/api/sensitivity":
                return self._json(200, sensitivity_summary())
            if path == "/api/inputs":
                return self._json(200, inputs_summary())
            if path in TSN_API:
                return tsn.Handler.do_GET(self)
            return bj.Handler.do_GET(self)
        except Exception as exc:  # never leak a traceback to the page
            sys.stderr.write("[emit_site] internal error: %r\n" % (exc,))
            return self._json(500, {"error": "internal error"})

    do_HEAD = do_GET

    def do_POST(self):
        return bj.Handler.do_POST(self)


class ExclusiveServer(ThreadingHTTPServer):
    """Refuse a port that is already in use. On Windows Python's default (SO_REUSEADDR) lets a second
    server bind the same port silently, so an old window keeps answering and the new one is never reached."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):       # Windows only
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def make_server(port=8770, tries=1):
    last = None
    for p in range(port, port + tries):
        try:
            return ExclusiveServer(("127.0.0.1", p), Handler)
        except OSError as exc:
            last = exc
    raise last


def self_check():
    """Start on a free port, hit every public route once, return a dict. Raises on failure."""
    import urllib.request
    srv = make_server(0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    out = {}
    try:
        for route in ("/", "/s06", "/story", "/lab", "/tsn/", "/tsn/app.js", "/tsn/snapshot.js",
                      "/portal/nav.js", "/portal/theme.css", "/portal/story/app.js", "/portal/story/proof.js", "/api/oracle", "/api/sensitivity", "/api/inputs", "/api/meta", "/api/health", "/api/scenarios", "/references/huang.pdf"):
            with opener.open(base + route, timeout=20) as r:
                out[route] = r.status
                r.read()
        with opener.open(base + "/api/solve?scenario=E1&capacity=12&alpha=1&beta=1", timeout=60) as r:
            res = json.load(r)
        out["tsn_EMIT_J"] = res["methods"][engine.EMIT]["metrics"]["J"]
    finally:
        srv.shutdown()
        srv.server_close()
    return out


def landing_url(base):
    """Dia chi mo san khi chay --open: cau chuyen bat dau o chang Tai lap Huang (#act-4), bo qua cac man giai thich E-MIT.
    Cac man truoc van o nut "Lai" va thanh cac chang tren cung."""
    return base + "#act-4"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8770)
    p.add_argument("--open", action="store_true", help="open the story at the Huang replication act (#act-4) in the default browser")
    p.add_argument("--check", action="store_true")
    args = p.parse_args(argv)
    if args.check:
        print(json.dumps({"ok": True, **self_check()}, ensure_ascii=False))
        return 0
    engine._static("E1"); engine._static("E2")   # fail fast on hash drift
    srv = make_server(args.port, tries=10)
    url = "http://127.0.0.1:%d/" % srv.server_address[1]
    print("E-MIT web: " + url + "   (mo san o chang Tai lap: " + landing_url(url) + ")   (Ctrl+C de dung)", flush=True)
    if srv.server_address[1] != args.port:
        # cong mac dinh dang bi chuong trinh khac giu, thuong la cua so lenh cu: khong de nguoi dung mo nham ban cu
        print("LUU Y: cong %d dang bi chuong trinh khac dung (co the la cua so lenh cu cua web nay)." % args.port, flush=True)
        print("       Web nay dang chay o cong %d. Hay mo dung dia chi tren, va dong cua so lenh cu neu khong can." % srv.server_address[1], flush=True)
    if args.open:
        webbrowser.open(landing_url(url))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
