"""Xuất kết quả hướng 3 thành tệp dữ liệu tĩnh cho trang /tsn/.

    python -B -m mo_rong.xuat_web_do_nhay

Đọc mo_rong/outputs/SUMMARY_DO_NHAY_GIO_YEU_CAU.csv (không tính lại) và ghi
tsn_live/web/do_nhay_lap.js. Tệp JS chạy được cả khi mở trang bằng file:// lẫn qua
máy chủ. Không có dấu thời gian, nên xuất lại trên dữ liệu không đổi ra cùng byte.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "mo_rong" / "outputs" / "SUMMARY_DO_NHAY_GIO_YEU_CAU.csv"
META = ROOT / "mo_rong" / "outputs" / "META_DO_NHAY_GIO_YEU_CAU.json"
DST = ROOT / "tsn_live" / "web" / "do_nhay_lap.js"
SHORT = {"A_DEU_TRONG_KY": "A", "B_DICH_PHA_NHOM": "B", "AT_DEU_TRONG_KY_XAO_TAU": "AT"}
LABEL = {"A": "Giờ ngẫu nhiên trong kỳ", "B": "Giữ kiểu so le, dịch pha theo nhóm",
         "AT": "Như A, đổi chỗ cả loại tàu bay"}
STATS = ("p05", "p25", "p50", "p75", "p95", "min", "max", "goc", "goc_hang_phan_tram")


def build():
    with SRC.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    meta = json.loads(META.read_text(encoding="utf-8"))
    out = []
    for r in rows:
        item = {"scn": r["scenario"], "var": SHORT[r["variant"]], "cap": int(r["capacity"]),
                "n": int(r["n_complete"]), "wins": int(r["n_emit_beats_both"])}
        for key, tag in (("gain_vs_rate", "rate"), ("gain_vs_need_star", "need")):
            item[tag] = {s.replace("goc_hang_phan_tram", "rank"): round(100 * float(r[f"{key}_{s}"]), 2) for s in STATS}
        out.append(item)
    data = {"label": "Đọc kết quả đã lưu (mo_rong, hướng 3), không tính lại",
            "variants": LABEL, "engine_code_sha256": meta["engine_code_sha256"], "rows": out}
    text = ("// Sinh bởi: python -B -m mo_rong.xuat_web_do_nhay (từ mo_rong/outputs/SUMMARY_DO_NHAY_GIO_YEU_CAU.csv). Không sửa tay.\n"
            "window.TSN_DO_NHAY_LAP = " + json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + ";\n")
    DST.write_text(text, encoding="utf-8", newline="\n")
    return DST


if __name__ == "__main__":
    print(build())
