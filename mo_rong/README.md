# mo_rong — phân tích mở rộng sau báo cáo v1

Gói này chỉ **đọc** engine đang dùng cho web (`tsn_live.engine`, `tsn_sim`), không sửa
tệp nào của bộ giải. `code_sha256` của engine vẫn là
`137d03e78f0e03cf43339385d0db778085f9f67b74539f6bec2bbe049e3cb31f` (có test kiểm).

## Hướng 3 — độ nhạy theo giờ yêu cầu (07/11/2026)

Câu hỏi: kết luận "E-MIT có Cost_ctl thấp hơn Rate-based và Need-based*" có phụ thuộc
vào đúng một bộ giờ yêu cầu tổng hợp không?

Chạy lại từ thư mục `TSN_SIM` (Python 3.10+, chỉ thư viện chuẩn; hình cần matplotlib):

```
python -B -m mo_rong.do_nhay_gio_yeu_cau --all        (khoảng 8 phút)
python -B -m mo_rong.ve_hinh_do_nhay
python -B -m unittest tests.test_mo_rong_do_nhay -v
```

Có thể chạy từng phần: `--scenario E1 --variant A_DEU_TRONG_KY`, rồi `--summarize`.

| Tệp trong `outputs/` | Nội dung |
|---|---|
| `RAW_<kịch bản>_<biến thể>.csv` | Mỗi dòng là một mẫu × một mức C: chi phí ba phương án, L, J, kế hoạch E-MIT, mức giảm. Mẫu 0 là bộ gốc. |
| `SUMMARY_DO_NHAY_GIO_YEU_CAU.csv` | Tỷ lệ E-MIT thắng, phân vị 5/25/50/75/95%, giá trị bộ gốc và hạng của nó. |
| `META_DO_NHAY_GIO_YEU_CAU.json` | Quy ước, hạt ngẫu nhiên, mã băm engine và dữ liệu đầu vào. |
| `Hinh_do_nhay_gio_yeu_cau.png` | Hình chính (biến thể A). |
| `Hinh_do_nhay_gio_yeu_cau_bien_the_B.png` | Cùng hình cho biến thể B. |
| `KET_QUA_HUONG_3.md` | Bảng kết quả và bản nháp phụ lục PL6. |

Bảo đảm khi chạy: mẫu 0 phải khớp đúng `engine.solve` ở mọi mức C (sai là dừng);
quy tắc tập chuyến tính chi phí phải tái tạo đúng 113/112 chuyến của bộ gốc; mọi mẫu
được ghi lại, không lọc mẫu E-MIT thua; không có dấu thời gian nên chạy lại ra cùng byte.

### Trên web (trang `/tsn/`, tab Độ nhạy)

Khối "Kết luận có phụ thuộc vào giờ chuyến đến không?" đọc tệp `tsn_live/web/do_nhay_lap.js`,
sinh từ CSV tổng hợp bằng:

```
python -B -m mo_rong.xuat_web_do_nhay
```

Khối này chỉ đọc kết quả đã lưu, không gọi bộ giải, nên chạy được cả khi mở `index.html` trực tiếp.
Các tệp giao diện được sửa: `tsn_live/web/index.html`, `app.js`, `styles.css` (chỉ thêm khối mới).
Bản trước khi sửa nằm ở `mo_rong/sao_luu_web_20261107/` (kèm SHA256.txt); chép ba tệp đó đè lại
vào `tsn_live/web/` và xoá `do_nhay_lap.js` là về đúng bản cũ.

## Chụp toàn bộ web (07/11/2026)

`mo_rong/kiem_tra_web/chup_web.mjs` điều khiển Microsoft Edge chạy ẩn để chụp 22 màn câu chuyện, `/s06`,
6 tab của `/tsn/`, nền tối và hai trang hồ sơ kỹ thuật ở 1366×768. Mở web trước rồi chạy (khoảng 12 phút):

```
node mo_rong\kiem_tra_web\chup_web.mjs
```

Ảnh nằm ở `mo_rong/kiem_tra_web/anh/`, nhật ký (tiêu đề từng màn, lỗi console) ở `nhat_ky.json`.
Có thể dùng các ảnh này cho slide.

## Sửa web theo rà soát (09/11/2026)

Bản trước khi sửa: `mo_rong/sao_luu_web_20261109/`. Engine không đổi (`code_sha256` 137d03e7…).

- Độ chậm trung bình theo nhóm tính trên **mọi chuyến của nhóm**, như mục 4.3 và Bảng PL3 của báo cáo
  (E2: G4 47,75 phút so với 14,00 và 25,25). Trước đây web chỉ tính trên nhóm tính chi phí (ra 56 phút).
  Tệp: `emit_site/web/story/derive.js`, `story/tsn.js`, `tsn_live/web/app.js`.
- Tab Kiểm chứng: ngưỡng β đổi thành "β ≥ 100" (β = 100 đã đổi kế hoạch, L 57 → 37); thêm một dòng
  q < K (Bảng 4.6); dòng Giờ yêu cầu trỏ sang khối 200 bộ; bỏ "Chưa qua GVHD"; "bước khôi phục" →
  "bước trở về hạn mức bình thường".
- Chân trang `/tsn/`: chỉ còn một dòng; chế độ, trạng thái và mã băm chuyển vào mục thu gọn.
- Vét cạn thêm C = 10 và 14 cho E1, E2 (`tsn_live/outputs/ORACLE_E*_cap10/14.json`, đều lệch 0).
  Màn vét cạn tô nền dải C = 10–14 và đổi tiêu đề theo dải này.
- `/tsn/`: đơn vị "slot/giờ" → "lượt/kỳ"; cột "So với Rate" có dấu + cho số dương.
- Câu chuyện: ca Bắc Kinh ghi "Need-based*" thống nhất với `/s06`; nhãn "chi phí chờ cộng dồn" ở màn chạy theo giờ.
- Test cập nhật theo định nghĩa mới: `tests/test_emit_story.py`, `tests/test_tsn_sweep_browser.py`,
  `tests/test_emit_site.py` (số ca vét cạn đếm theo tệp).
- Không sửa hai trang hồ sơ Bắc Kinh cũ (`/story`, `/lab`): chữ CTOT/ETOT ở đó là thuật ngữ của Huang
  cho ca Bắc Kinh và được bộ test của ứng dụng đó kiểm tra.

## Mức 2: chuyển động (10/11/2026)

Bản trước khi sửa: `mo_rong/sao_luu_web_20261110/`. Engine không đổi.

- Màn mới ở chặng Tân Sơn Nhất (màn 17): **hai vòng sector chạy song song**, E-MIT bên trái, cách đối chứng
  tốt hơn bên phải; nút E1/E2, Chạy/Dừng, Xem lại, Mở radar đầy đủ. Tệp `emit_site/web/story/race.js`.
  Phát lại đúng giờ yêu cầu và giờ tiếp nhận từng chuyến từ `/api/solve`; đồng hồ chi phí cuối ngày bằng đúng
  Cost_ctl (kiểm bằng `tests/test_story_race.py` + `tests/race_harness.mjs`).
- Bỏ liên kết "Hồ sơ kỹ thuật" ở câu chuyện (hai trang cũ vẫn mở được bằng địa chỉ `/story`, `/lab`).
- Trang `/tsn/` tự chạy radar từ phút 0 ở lần mở đầu; màn kết quả có nút "Xem chuyển động trên radar".
- Chụp màn mới: `node mo_rong\kiem_tra_web\chup_web.mjs http://127.0.0.1:8770 race`.

## Sau buổi duyệt toàn web (tối 10/11/2026)

Bản trước khi sửa: `mo_rong/sao_luu_web_20261110b/`. Engine và bộ giải Bắc Kinh không đổi.

- Màn chạy song song: mở sẵn E2; trong hai kỳ suy giảm, cạnh tên nhóm hiện hạn ngạch của kỳ (đỏ = 0 lượt),
  lấy từ `quota_plan` của bộ giải; vòng sector to hơn một chút (R 88 → 96).
- Dấu \* của Need-based\*: kiểm trong code thì ca Huang (`beijing_emit/solver.py`, `baselines`) cũng chia
  C_w × tỷ lệ nhu cầu mới, không phải công thức in β·K của bài — cùng cách hiểu với `need_based_tsn_star`.
  Vì vậy giữ dấu \* ở cả hai phần; thêm định nghĩa vào "Chi tiết" màn so sánh (màn 7), sửa chú thích màn 11,
  màn 13 ghi "Need-based\* (cùng cách chia theo nhu cầu như ở ca Huang)".
- Quy ước dấu thống nhất toàn web: **âm = E-MIT rẻ hơn**. Ở `/tsn/` tab Độ nhạy, biểu đồ so với Rate-based
  và hộp 200 bộ giờ đổi sang số âm; biểu đồ J tuyệt đối thu vào mục gấp.
- `/tsn/` lần mở đầu tự chạy rồi dừng ở phút cuối kỳ 4 (hàng chờ dài nhất), không chạy tới 12:00.
- Màn 12: tiêu đề "Như Bảng 5, E-MIT rẻ nhất; nhưng số tuyệt đối lệch tới 19%" (chỉ khi E-MIT rẻ nhất ở cả hai bên).
- Màn vét cạn: nhãn kịch bản và năng lực dưới trục to hơn.
- Chụp các chỗ sửa: `node mo_rong\kiem_tra_web\chup_web.mjs http://127.0.0.1:8770 sua`.

## Radar kiểu Minute-in-Trail (tối 10/11/2026)

Bản trước khi sửa: `mo_rong/sao_luu_web_20261110c/`. Engine không đổi; `raceData`/`costAt` giữ nguyên.

- Màn 17 và radar `/tsn/` vẽ lại: màn radar tối có vòng cự ly và tia quét; tàu bay là biểu tượng máy bay,
  mũi hướng vào sector. Tàu bị giữ ở điểm định nhịp đầu luồng từ giờ yêu cầu tới giờ được nhận (chấm cam = số tàu
  bị giữ), rồi bay vào sector với tốc độ cố định, nên khoảng cách giữa hai tàu trên một luồng chính là khoảng
  cách giữa hai slot. Kỳ suy giảm: mây dông trên sector, số cạnh tên luồng là hạn ngạch (đỏ, nét đứt = 0).
- Màn 17: tên phương pháp, đồng hồ chi phí và số tàu bị giữ đặt trong màn radar để hai màn to hơn;
  kết quả cuối ngày hiện thành nhãn lớn giữa hai màn.
- Quay video kiểm tra: `chup_web.mjs <url> quay` (màn 17), `chup_web.mjs <url> tsnquay` (`/tsn/`);
  video ở `mo_rong/kiem_tra_web/video/`.

## Màn 17 kể bằng ba nhịp (tối 10/11/2026, muộn)

Bản trước: `mo_rong/sao_luu_web_20261110d/`. Radar giữ vai trò cho thấy cơ chế (luồng nào bị cắt slot);
hệ quả đọc ở biểu đồ nhỏ phía dưới.

- Thanh thời gian thay bằng biểu đồ "Tàu bị giữ" của hai phương pháp, vẽ dần theo đồng hồ (trung bình trượt
  ±10 phút); vùng tô xanh giữa hai đường là phần hàng chờ E-MIT ngắn hơn.
- Hoạt cảnh tự dừng 2,4 giây ở 4 mốc; dòng chú thích dưới hình đổi theo mốc (1/4…4/4) và phần hình liên quan
  được nhấn. Câu chữ sinh từ kết quả bộ giải (`raceBeats` trong `race.js`), kiểm bằng
  `tests/test_story_race.py::test_beats_quote_solver_numbers`. Mốc 3 chỉ nói "tan nhanh hơn" khi chênh ≥ 3 tàu.

## Soát giao diện và thuật ngữ theo báo cáo đã chốt (16/11/2026)

Bản trước khi sửa: `mo_rong/sao_luu_web_20261116/`. Engine không đổi (chỉ sửa chữ hiển thị, CSS và hai nhãn trong `emit_site/server.py`).

- Thuật ngữ hiển thị khớp báo cáo: sector → phân khu; phương pháp / cách đối chứng → phương án (đối chứng);
  quota → hạn ngạch; paper → bài báo; "nhóm đối chứng" (tập chuyến tính chi phí) → "nhóm tính chi phí";
  "Ta tính" → "Nhóm tính"; "Cách còn lại" → "Đối chứng tốt hơn". Script một lần: `mo_rong/doi_thuat_ngu.py`.
- Bìa có tên chuyên đề. Tiêu đề màn rộng hơn (28ch → 42ch) nên chỉ còn 1–2 dòng, hình có thêm chỗ.
- Màn 2 và 13 nói rõ cấu hình là giả định của nhóm; màn tổng kết hỏi "Mô phỏng cho thấy gì?".
- Màn 12: nhãn Need-based*; màn 11 và 16: nhãn "chi phí cộng dồn" không còn đè lên cột.
- `/tsn/`: câu mô tả dùng "lượt mỗi kỳ" thay "slot mỗi giờ".
- `chup_web.mjs` chạy Edge với `--disable-extensions` để tiện ích trình duyệt không che ảnh.

## Mở web ở chặng Tái lập (01/12/2026)

Sau khi báo cáo và slide đã xong, phần giải thích E-MIT (chặng 1–4) không cần chạy lại từ đầu mỗi lần mở web. Mạch câu chuyện giữ nguyên: Tái lập thí nghiệm của Huang, rồi áp dụng cho Tân Sơn Nhất.

- `MO_WEB_E_MIT.cmd` (tức `emit_site.server --open`) giờ mở **`/#act-4`**, màn đầu của chặng Tái lập ("Ca của Huang").
- Các màn trước vẫn còn: nút "← Lại" và thanh chặng trên cùng; địa chỉ `http://127.0.0.1:8770/` vẫn bắt đầu từ bìa.
- Chỉ đổi `emit_site/server.py` (thêm `landing_url`) và một test; bộ giải và số liệu không đổi.
- Bản trước khi sửa: `mo_rong/sao_luu_web_20261201/server.py`.

## Thống nhất theo báo cáo final (02/12/2026)

Nguồn chuẩn duy nhất: `01_BAN_FINAL/Bao_cao_E-MIT_final.docx` (bản 30/11). Engine và bộ giải không đổi; chỉ sửa chữ hiển thị, chú thích, tên nhãn trong `emit_site/server.py` và hai chỗ vẽ biểu đồ (xem dưới).
Bản trước khi sửa: `mo_rong/sao_luu_web_20261202/`. Script một lần: `mo_rong/unify_terms.py` (có kiểm đếm từng quy tắc).

- Thuật ngữ: chi phí chờ → **chi phí điều tiết**; phút chờ / chờ trung bình → **độ chậm**; slot (đơn vị hạn ngạch) → **lượt**;
  slot (thời điểm) → **mốc tiếp nhận**; Bước / Giai đoạn → **Pha 1, 2, 3**; "đường ngắn nhất" → **tìm kiếm theo lớp có quay lui**;
  điểm định nhịp → **cổng tiếp nhận giả định**; nhóm tính chi phí → **tập tính chi phí**; hàng chờ / tàu bị giữ → **chuyến còn chờ / đang chờ**;
  ngày không có sự cố → **lịch tham chiếu**. Nhãn đầu vào "Chi phí mỗi phút chờ của từng chuyến" → "Đơn giá chi phí chậm chuyến mỗi phút của từng chuyến".
- Tham chiếu báo cáo: "mục 4.3" → **mục 4.2.1** (phân bố độ chậm giữa các nhóm); "Bảng 4.6" → **Bảng 4.8** (q < K so với q ≤ K); "mục 4.5" → **mục 4.3.1** (trọng số β).
- **Màn 17, nhịp thứ 3**: trước đây nêu số tàu bị giữ tại một thời điểm (5:45, 9 so với 13). Nay nêu số chuyến còn chờ **cuối kỳ**,
  cùng cách đếm với Bảng 4.4 (cuối kỳ 6, E2: E-MIT 10, Need-based* 14). Bộ giải cho đúng số của báo cáo: E2 cuối kỳ 4 là 16 / 17 / 19 (E-MIT / Need-based* / Rate-based),
  kỳ 5 đến 8 là 10–12 / 14 / 18; E1 kỳ 7 là 5 / 6. Kiểm bằng `mo_rong/kiem_tra_web/doi_chieu_bao_cao.mjs` và test `test_period_end_backlog_matches_report_table_4_4`.
- `race.js`: biểu đồ chặn chỉ số cột âm (trước đây khung đầu sinh `path` rỗng/NaN, chỉ là cảnh báo console).
- Trang Bắc Kinh (`beijing_emit/web`): slot → lượt, phút chờ → phút chậm, chi phí chờ ước lượng → chi phí ước lượng.
- Kiểm thử: 62 bài đạt (61 cũ + 1 mới), 6 bài bỏ qua (cần Playwright). Chụp lại toàn bộ màn, console không lỗi.
- Video trong `kiem_tra_web/video/` quay trước ngày này còn nhãn cũ ("tàu bị giữ"); quay lại bằng chế độ `quay` và `tsnquay` của `chup_web.mjs` nếu cần dùng.
