"""The unified server only dispatches; these tests check routing, isolation and that
both apps still return exactly what they return on their own."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from beijing_emit.scenarios import get_scenarios
from emit_site import server as site
from tsn_live import engine


class Quiet(site.Handler):
    def log_message(self, *a):
        pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class LandingTests(unittest.TestCase):
    def test_open_starts_at_the_replication_act(self):
        self.assertEqual(site.landing_url("http://127.0.0.1:8770/"), "http://127.0.0.1:8770/#act-4")


class EmitSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()
        cls.base = "http://127.0.0.1:%d" % cls.srv.server_port
        cls.op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); cls.t.join()

    def get(self, path, opener=None):
        with (opener or self.op).open(self.base + path, timeout=60) as r:
            return r.status, r.headers, r.read()

    def code(self, path, data=None, headers=None):
        req = urllib.request.Request(self.base + path, data=data, headers=headers or {})
        try:
            with self.op.open(req, timeout=60) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_landing_page_is_the_story(self):
        s, _, body = self.get("/")
        text = body.decode("utf-8")
        self.assertEqual(s, 200)
        self.assertIn("/portal/story/app.js", text)
        self.assertIn("/portal/theme.css", text)
        self.assertIn('id="theme"', text)                 # nút đổi nền sáng/tối
        self.assertNotIn('href="/lab"', text)             # bỏ liên kết hồ sơ kỹ thuật (09/11: gây rối khi trình bày)
        self.assertNotIn("/portal/nav.js", text)          # câu chuyện có thanh riêng
        self.assertNotIn("Khám phá & học", text)          # không phải bản lab Bắc Kinh
        for asset in ("story/app.js", "story/scenes.js", "story/proof.js", "story/derive.js", "story/draw.js", "story/story.css", "theme.css"):
            self.assertEqual(self.get("/portal/" + asset)[0], 200, asset)
        self.assertIn("javascript", self.get("/portal/story/app.js")[1]["Content-Type"])

    def test_s06_page_is_story_styled_and_served_unchanged(self):
        served = self.get("/s06")[2]
        self.assertEqual(served, (site.WEB / "s06.html").read_bytes())
        text = served.decode("utf-8")
        for needle in ("/portal/theme.css", "/portal/story/s06.css", "/portal/story/s06.js", 'id="theme"', 'href="/"'):
            self.assertIn(needle, text)
        self.assertNotIn("/portal/nav.js", text)
        for asset in ("story/s06.js", "story/s06.css"):
            self.assertEqual(self.get("/portal/" + asset)[0], 200, asset)
        css = (site.WEB / "story" / "s06.css").read_text(encoding="utf-8")
        import re
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", css), ["#fff"])   # màu chỉ lấy từ theme.css (trừ chữ trắng trên nút xanh)
        self.assertEqual(self.get("/api/huang/catalog")[0], 200)                     # S06 chạy qua API Bắc Kinh sẵn có

    def test_every_page_shares_one_top_bar(self):
        import re
        app = (site.WEB / "story" / "app.js").read_text(encoding="utf-8")
        names = re.findall(r"\{ name: '([^']+)', first:", app)
        self.assertEqual(len(names), 6)
        for label, path in (("s06", site.WEB / "s06.html"), ("tsn", site.TSN_WEB / "index.html")):
            text = path.read_text(encoding="utf-8")
            links = re.findall(r'<a class="act[^"]*" href="/#act-(\d)"[^>]*><b>(\d)</b><span>([^<]+)</span></a>', text)
            self.assertEqual([n for _, _, n in links], names, label)         # cùng tên 6 chặng, cùng thứ tự
            self.assertEqual([k for k, _, _ in links], [str(i) for i in range(6)], label)
            self.assertEqual(text.count('aria-current="step"'), 1, label)      # đúng một chặng đang đứng
        nav = (site.WEB / "nav.js").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'"([^"]+)"', re.search(r"var ACTS = \[(.*?)\];", nav).group(1)), names)
        self.assertIn("#act-", app)                                            # câu chuyện hiểu liên kết #act-k
        # khối thanh trên của trang Tân Sơn Nhất (chạy được khi mở file) phải giống hệt topbar.css
        def block(s):
            return s[s.index("/* topbar:begin */"):s.index("/* topbar:end */")]
        self.assertEqual(block((site.WEB / "topbar.css").read_text(encoding="utf-8")),
                         block((site.TSN_WEB / "styles.css").read_text(encoding="utf-8")))
        self.assertEqual(self.get("/portal/topbar.css")[0], 200)

    def test_tsn_tabs_point_at_real_panels(self):
        import re
        text = (site.TSN_WEB / "index.html").read_text(encoding="utf-8")
        tabs = re.findall(r'role="tab" id="(tab-\w+)" aria-controls="(p-\w+)"', text)
        self.assertEqual(len(tabs), 6)
        for _, panel in tabs:
            self.assertEqual(text.count('id="%s"' % panel), 1, panel)
        self.assertEqual(text.count('role="tabpanel"'), 6)
        self.assertEqual(text.count('aria-selected="true"'), 1)                # mở ra: đúng một tab đang chọn
        self.assertEqual(len(re.findall(r'role="tabpanel"[^>]*hidden', text)), 5)
        for needle in ('id="dial"', 'id="cum"', 'id="board"', 'id="verdict"', 'id="benefit-table"', 'id="solve"', 'id="sc1"', 'id="paper-body"'):
            self.assertEqual(text.count(needle), 1, needle)

    def test_entry_pages_get_nav_exactly_once(self):
        for path in ("/story", "/lab"):
            text = self.get(path)[2].decode("utf-8")
            self.assertEqual(text.count("/portal/nav.js"), 1, path)
            self.assertEqual(text.count("/portal/nav.css"), 1, path)

    def test_tsn_page_has_its_own_header_and_is_served_unchanged(self):
        served = self.get("/tsn/")[2]
        self.assertEqual(served, (site.TSN_WEB / "index.html").read_bytes())
        text = served.decode("utf-8")
        self.assertNotIn("/portal/nav.js", text)
        for needle in ('id="theme"', 'id="notes"', 'src="shell.js"', 'href="/"'):
            self.assertIn(needle, text)
        self.assertEqual(self.get("/tsn/shell.js")[0], 200)

    def test_tsn_scope_statements_stay_visible_when_notes_are_off(self):
        import re
        html_text = (site.TSN_WEB / "index.html").read_text(encoding="utf-8")
        css = (site.TSN_WEB / "styles.css").read_text(encoding="utf-8")
        for needle in ("không phải dữ liệu vận hành thực tế", "không phải bản đồ hay quỹ đạo thật", "q ≤ K", 'id="scope-benefit"'):
            self.assertIn(needle, html_text)
        hidden = " ".join(re.findall(r'body\[data-notes="off"\][^{]*\{[^}]*display:\s*none', css))
        for keep in (".sub", ".scope", ".verdict", ".legend-mini", "#scope-benefit"):
            self.assertNotIn(keep, hidden, keep)
        app = (site.TSN_WEB / "app.js").read_text(encoding="utf-8")
        self.assertIn("scope-benefit", app)

    def test_story_and_tsn_share_the_same_palette(self):
        import re
        def tokens(css, selector_re):
            block = re.search(selector_re, css, re.S).group(1)
            return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", block))
        theme = (site.WEB / "theme.css").read_text(encoding="utf-8")
        tsn = (site.TSN_WEB / "styles.css").read_text(encoding="utf-8")
        for sel in (r':root, :root\[data-theme="light"\] \{(.*?)\n\}', r':root\[data-theme="dark"\] \{(.*?)\n\}'):
            a, b = tokens(theme, sel), tokens(tsn, sel)
            self.assertEqual(a, b, sel)
            self.assertGreaterEqual(len(a), 15)

    def test_injection_only_adds_the_two_tags(self):
        for path, src in site.PAGES.items():
            if path == "/index.html":
                continue
            served = self.get(path)[2].decode("utf-8")
            original = src.read_bytes().decode("utf-8")
            stripped = served.replace(site.NAV_CSS + "\n", "").replace(site.NAV_JS + "\n", "")
            self.assertEqual(stripped, original, path)

    def test_tsn_static_and_redirect(self):
        self.assertEqual(self.get("/tsn/app.js")[0], 200)
        self.assertEqual(self.get("/tsn/snapshot.js")[0], 200)
        self.assertEqual(self.get("/tsn/styles.css")[0], 200)
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            op.open(self.base + "/tsn", timeout=10)
        self.assertEqual(cm.exception.code, 301)
        self.assertEqual(cm.exception.headers["Location"], "/tsn/")

    def test_path_traversal_and_unknown(self):
        for p in ("/tsn/../emit_site/server.py", "/tsn/%2e%2e/emit_site/server.py",
                  "/portal/../server.py", "/portal/%2e%2e/server.py", "/nope", "/tsn/nope"):
            self.assertEqual(self.code(p), 404, p)

    def test_tsn_api_equals_engine(self):
        meta = json.loads(self.get("/api/meta")[2])
        self.assertEqual(meta["code_sha256"], engine.code_sha256())
        got = json.loads(self.get("/api/solve?scenario=E2&capacity=12&alpha=1&beta=1")[2])
        want = engine.solve("E2", 12, 1, 1)
        for m in engine.METHOD_ORDER:
            self.assertEqual(got["methods"][m]["metrics"], want["methods"][m]["metrics"], m)
        self.assertEqual(self.code("/api/solve?scenario=E1&capacity=12&bogus=1"), 400)

    def test_beijing_api_unchanged(self):
        s = get_scenarios()[1]
        post = lambda: json.load(self.op.open(urllib.request.Request(
            self.base + "/api/run", data=json.dumps(s).encode(),
            headers={"Content-Type": "application/json"}), timeout=60))
        r = post()
        self.assertEqual(r["app_version"], "0.1.3-GVHD")
        # same scenario through Beijing's own handler gives the same schedule
        from beijing_emit.solver import run
        self.assertEqual(r["results"][0]["metrics"], run(s)["results"][0]["metrics"])
        self.assertEqual(json.loads(self.get("/api/health")[2])["status"], "ok")
        self.assertEqual(self.get("/references/huang.pdf")[0], 200)

    def test_beijing_post_origin_guard_still_works(self):
        body = json.dumps(get_scenarios()[1]).encode()
        self.assertEqual(self.code("/api/run", body, {"Origin": "https://unrelated.example"}), 403)
        self.assertEqual(self.code("/api/run", body, {"Origin": self.base}), 200)

    def test_oracle_endpoint_is_a_read_only_view_of_the_stored_files(self):
        got = json.loads(self.get("/api/oracle")[2])
        self.assertEqual(got, site.oracle_summary())
        self.assertEqual(len(got["rows"]), len(list(site.OUT.glob("ORACLE_E*_cap*.json"))))   # mọi tệp vét cạn đã lưu
        self.assertGreaterEqual(len(got["rows"]), 12)
        self.assertEqual(got["current_code_sha256"], engine.code_sha256()[:12])
        self.assertEqual(self.code("/api/oracle", b"{}", {"Content-Type": "application/json"}), 404)   # chỉ GET

    def test_sensitivity_endpoint_is_a_read_only_view_of_the_stored_sweep(self):
        got = json.loads(self.get("/api/sensitivity")[2])
        self.assertEqual(got, site.sensitivity_summary())
        self.assertEqual(len(got["rows"]), 152)                       # 19 mức năng lực × 2 kịch bản × 4 phương pháp
        self.assertEqual(got["stored_code_sha256"], got["current_code_sha256"])
        self.assertEqual(self.code("/api/sensitivity", b"{}", {"Content-Type": "application/json"}), 404)

    def test_inputs_endpoint_is_a_read_only_view_of_the_input_files(self):
        got = json.loads(self.get("/api/inputs")[2])
        self.assertEqual(got, json.loads(json.dumps(site.inputs_summary())))
        self.assertEqual(set(got["counts"]), {"paper", "assumed", "derived"})
        self.assertTrue(all(i["file"] and i["tag"] for i in got["items"]))     # mỗi ô có file và nhãn nguồn gốc
        self.assertEqual(self.code("/api/inputs", b"{}", {"Content-Type": "application/json"}), 404)

    def test_a_busy_port_is_refused_not_shared(self):
        # Trên Windows, bind mặc định của Python cho hai server dùng chung một cổng: cửa sổ cũ vẫn trả lời, bản mới không ai thấy.
        from tsn_live import server as tsn_server
        for mod in (site, tsn_server):
            first = mod.make_server(0)
            try:
                port = first.server_address[1]
                with self.assertRaises(OSError):
                    mod.make_server(port)
                if hasattr(__import__("socket"), "SO_EXCLUSIVEADDRUSE"):
                    self.assertTrue(first.socket.getsockopt(__import__("socket").SOL_SOCKET, __import__("socket").SO_EXCLUSIVEADDRUSE))
            finally:
                first.server_close()

    def test_beijing_links_to_lab_not_root(self):
        story = self.get("/story")[2].decode("utf-8")
        self.assertIn('href="/lab"', story)
        self.assertNotIn('class="lab-link" href="/"', story)


if __name__ == "__main__":
    unittest.main()
