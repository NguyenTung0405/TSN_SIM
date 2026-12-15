"""Quét độ nhạy trên trang /tsn/ phải giữ nguyên cấu hình lúc bắt đầu quét.

Lỗi cũ (tái hiện ngày 29/10): bấm "Quét năng lực" rồi đổi kịch bản E1 → E2 giữa chừng thì bảng ghi "kịch bản E2"
nhưng các mức năng lực đầu là số của E1. Test này chạy trình duyệt thật (Playwright + Chromium), làm chậm từng lần
giải để thao tác rơi đúng vào giữa lượt quét, rồi so từng con số với bảng độ nhạy đã lưu.
Bỏ qua nếu máy không có Playwright hoặc Chromium.
"""
import csv
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from emit_site import server as site

ROOT = Path(__file__).resolve().parents[1]
try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover
    sync_playwright = None

KEYS = {"EMIT": "EMIT_HUANG_THREE_STAGE_RESTRICTED", "RATE": "RATE_HUANG_INTEGERIZED", "NEED_STAR": "NEED_SECTOR_SHARE_TSN_STAR"}


class Quiet(site.Handler):
    def log_message(self, *a):
        pass


def stored():
    out = {}
    with (ROOT / "tsn_live" / "outputs" / "SENSITIVITY_CAPACITY_E1_E2.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["method"] in KEYS and r["J"]:
                out[(r["scenario"], int(r["reduced_capacity"]), float(r["beta"]), KEYS[r["method"]])] = float(r["J"])
    return out


@unittest.skipUnless(sync_playwright, "cần playwright")
class SweepKeepsItsConfiguration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.srv.server_port
        cls.pw = sync_playwright().start()
        try:
            cls.browser = cls.pw.chromium.launch()
        except Exception as exc:  # pragma: no cover
            cls.pw.stop(); cls.srv.shutdown(); cls.srv.server_close()
            raise unittest.SkipTest("không mở được Chromium: %s" % exc)
        cls.ref = stored()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop(); cls.srv.shutdown(); cls.srv.server_close()

    def page(self):
        pg = self.browser.new_page(viewport={"width": 1400, "height": 900})
        pg.goto(self.base + "/tsn/")
        pg.wait_for_function("st.data !== null", timeout=60000)

        def slow(route):
            time.sleep(0.2)
            route.continue_()
        pg.route("**/api/solve*", slow)
        return pg

    def test_switching_scenario_mid_sweep_cancels_instead_of_mixing(self):
        pg = self.page()
        pg.evaluate("document.querySelector('#run-cap').click()")   # nút nằm trong tab Độ nhạy
        pg.wait_for_timeout(1200)
        pg.click('#seg-scn button[data-v="E2"]')
        pg.wait_for_function("!document.querySelector('#run-cap').disabled", timeout=60000)
        self.assertIsNone(pg.evaluate("st.sweepCap"))
        self.assertIn("huỷ", pg.text_content("#sens-msg"))
        pg.close()

    def test_changing_beta_mid_sweep_keeps_the_frozen_beta(self):
        pg = self.page()
        pg.evaluate("document.querySelector('#run-cap').click()")   # nút nằm trong tab Độ nhạy
        pg.wait_for_timeout(1200)
        self.assertTrue(pg.evaluate("document.querySelector('#run-beta').disabled"))   # chỉ một lượt quét tại một thời điểm
        pg.select_option("#beta", "10")
        pg.wait_for_function("st.sweepCap !== null", timeout=60000)
        r = pg.evaluate("({scn: st.sweepCap.scn, beta: st.sweepCap.beta, rows: st.sweepCap.rows.map(x => [x.cap, x.%s.J, x.%s.J, x.%s.J])})"
                        % tuple(KEYS.values()))
        self.assertEqual((r["scn"], r["beta"]), ("E1", 1))
        self.assertEqual(len(r["rows"]), 19)
        for cap, *js in r["rows"]:
            for key, j in zip(KEYS.values(), js):
                self.assertAlmostEqual(j, self.ref[("E1", cap, 1.0, key)], places=6, msg=(cap, key))
        self.assertIn("β = 1", pg.text_content("#sens-table summary"))
        pg.close()

    def test_moving_capacity_mid_beta_sweep_keeps_the_frozen_capacity(self):
        pg = self.page()
        pg.evaluate("document.querySelector('#run-beta').click()")
        pg.wait_for_timeout(500)
        pg.evaluate("const c = document.querySelector('#cap'); c.value = 7; c.dispatchEvent(new Event('input'))")
        pg.wait_for_function("st.sweepBeta !== null", timeout=60000)
        r = pg.evaluate("({cap: st.sweepBeta.cap, j1: st.sweepBeta.pts[0].J})")
        self.assertEqual(r["cap"], 12)
        self.assertAlmostEqual(r["j1"], self.ref[("E1", 12, 1.0, KEYS["EMIT"])], places=6)
        pg.close()

    def test_opening_the_sensitivity_tab_runs_both_sweeps_for_the_current_scenario(self):
        pg = self.page()
        pg.click('#seg-scn button[data-v="E2"]')
        pg.wait_for_function("st.data && st.data.request.scenario === 'E2'", timeout=60000)
        pg.click("#tab-sens")
        pg.wait_for_function("st.sweepCap && st.sweepBeta", timeout=90000)
        r = pg.evaluate("({c: st.sweepCap.scn, b: st.sweepBeta.scn, n: st.sweepCap.rows.length, j: st.sweepCap.rows.find(x => x.cap === 12).%s.J})" % KEYS["EMIT"])
        self.assertEqual((r["c"], r["b"], r["n"]), ("E2", "E2", 19))
        self.assertAlmostEqual(r["j"], self.ref[("E2", 12, 1.0, KEYS["EMIT"])], places=6)
        pg.close()

    def test_group_block_reads_the_engine_flights(self):
        from tsn_live import engine
        sol = engine.solve("E2", 12, 1, 1)
        em = sol["methods"][KEYS["EMIT"]]
        g4 = [f["delay"] for f in em["flights"] if f["group"] == "G4"]
        pg = self.page()
        pg.click('#seg-scn button[data-v="E2"]')
        pg.wait_for_function("st.data && st.data.request.scenario === 'E2' && document.querySelector('#grp')", timeout=60000)
        head = pg.text_content("#benefit-table .groups h3")
        self.assertIn("G4 có độ chậm trung bình %d phút" % round(sum(g4) / len(g4)), head)
        zeros = pg.evaluate("[...document.querySelectorAll('#grp .q-zero')].map(t => t.textContent)")
        red = sol["scenario_info"]["reduced_periods"]
        want = [" · ".join(str(em["quota_plan"][j][g]) for j in red) for g in ("G1", "G2", "G3", "G4", "G5")
                if all(em["quota_plan"][j][g] == 0 for j in red)]
        self.assertEqual(zeros, want)
        self.assertTrue(want)                                   # E2: có nhóm hạn ngạch 0 ở kỳ suy giảm
        pg.close()

    def test_sweep_progress_bar_stays_inside_the_panel(self):
        pg = self.page()
        pg.evaluate("document.querySelector('#run-cap').click()")
        pg.wait_for_function("st.sweepCap !== null", timeout=60000)
        pos = pg.evaluate("getComputedStyle(document.querySelector('#prog').parentElement).position")
        self.assertNotEqual(pos, "absolute")                    # lỗi cũ: vạch xanh vắt ngang đáy trang
        pg.close()


if __name__ == "__main__":
    unittest.main()
