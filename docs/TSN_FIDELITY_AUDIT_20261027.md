# Kiểm tra độ trung thực của mô phỏng TSN so với paper Huang (2019)

Ngày 27/10/2026. Người yêu cầu kiểm tra: Tung. Người kiểm tra: Claude, trong phiên làm việc với Tung.
Phạm vi: `TSN_SIM` (lõi `tsn_sim`), `tsn_live` (web tính trực tiếp), `beijing_emit` (phần Bắc Kinh).
Không sửa mã đóng băng, dữ liệu hay kết quả. Văn bản này chỉ bổ sung hồ sơ.

## 1. Kết luận ngắn

**Chưa thể gọi là "hoàn thành" theo nghĩa nghiên cứu chính thức. Phần kỹ thuật thì đã xong và kiểm chứng được.**

| Câu hỏi | Trả lời | Bằng chứng |
|---|---|---|
| Web có tính thật không, có bịa số không? | Tính thật. Mọi số trên web do bộ giải `tsn_sim` tính lại. Không có số nào gõ tay vào kết quả. | Ca gốc khớp 8/8 ô với kết quả đóng băng; 11 test đạt; tính lại độc lập Cost, L, TD ở năng lực 4–22. |
| Các phương trình có đúng paper không? | Đúng về cấu trúc: Eq.(6)–(14), ba giai đoạn, Rate-based, Need-based. Có 6 chỗ TSN chọn khác hoặc diễn giải (mục 3). | Đọc lại PDF, kể cả ảnh trang 4. |
| Có tái lập được số của paper (Bảng 5, 6, 7) không? | **Không.** Paper chỉ công bố số đếm chuyến theo luồng (Bảng 4), không công bố loại tàu bay, số khách, giờ dự kiến từng chuyến. | `beijing_emit/docs/DOI_CHIEU_HUANG_2026-10-21.md`: Cost 930.942 so với 1.069.118 của paper. Tung đã gửi thư xin dữ liệu tác giả và không nhận được phản hồi (cập nhật 28/10/2026), nên phần nào giả định được thì dùng giả định có ghi rõ. |
| Số liệu đầu vào TSN lấy từ đâu? | Do bạn đặt (tổng hợp), không phải số liệu khai thác thật. | `config/provenance.csv`, P01–P07, "USER_APPROVED_SYNTHETIC". |
| Đã được GVHD duyệt chưa? | Chưa. GVHD chưa xem gì (cập nhật 28/10/2026); Tung sẽ báo cáo một lần khi làm xong. C02–C11 là chấp nhận có điều kiện của người nghiên cứu. C12 chỉ cho phép bản nháp trao đổi với GVHD. | `RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md`. |

## 2. Những gì đã kiểm tra lại hôm nay

1. Đọc lại PDF Huang: Eq.(5)–(8), (12), Thuật toán 1, Bảng 2–7, §6.2. Hai chỗ xem ảnh render trang 4 thay vì văn bản trích xuất.
2. Đọc hồ sơ đối chiếu `HUANG_VS_TSN_SIM_METHOD_MAPPING.md`, `HUANG_STEP02_DISCREPANCIES.md`, bản ghi chấp nhận C01–C12, `provenance.csv`, tài liệu Bắc Kinh.
3. Chạy lại 11 test của `tsn_live` (đạt; sau đó thêm 1 test snapshot, nay là 12) và kiểm hash đóng băng trên máy bạn (346/346 file đúng).
4. Thử mọi kế hoạch hạn ngạch khả thi ở ca gốc để so E-MIT với nghiệm tốt nhất toàn cục (mục 5).

## 3. Các chỗ TSN khác paper (hoặc paper không quy định)

Mã loại: **H** = lấy trực tiếp từ paper, **T** = cách hiện thực kỹ thuật (paper không nói), **A** = chuyển thể cho TSN, **B** = giả định/số do người nghiên cứu đặt.
Cột "Ảnh hưởng kết quả" cho biết thay đổi đó có làm kết quả khác đi hay không.

| # | Nội dung | Paper | TSN | Loại | Ảnh hưởng kết quả |
|---|---|---|---|---|---|
| 1 | **Dấu của q và K** | Eq.(7) in `q < K`. Thuật toán 1 chỉ loại khi tổng `> T·K`. Bảng 5 cột ILP có quota 16 = K. | TSN dùng `q ≤ K`. Bắc Kinh giữ `q < K`. Bạn đã chốt (D2). | A | **Có.** E-MIT E1 cho G1 hạn ngạch 5 = K ở kỳ 4. E-MIT E2 cho G1 mức 5 = K ở kỳ 3 và G2 mức 5 = K ở kỳ 4. Nếu dùng `<` nghiêm ngặt, các kế hoạch này không hợp lệ. |
| 2 | **Giá trị quota 0** | Bảng 5, 6 không có quota 0 (nhỏ nhất là 2). | E-MIT E2 cho G4 và G5 quota 0 suốt hai kỳ giảm (120 phút). | T (hệ quả của #1 và dữ liệu E2) | **Có.** Là kết quả thật của bộ giải, nhưng khác hẳn dạng kế hoạch trong paper. Phải nêu trong báo cáo. |
| 3 | **Ràng buộc G4 + G5 ≤ 8, không vay mượn** | Paper không có ràng buộc dùng chung giữa hai luồng. | TSN thêm ràng buộc này. | A, B | Không đổi kết quả ở ca gốc vì cả hai nhóm có cap 4 + 4 = 8. Chỉ là thiết kế bài toán. |
| 4 | **Tập chuyến tính chi phí F_ctl** | Eq.(10): tập chuyến bị ảnh hưởng, xác định theo thời gian điều tiết T_fc (động). | TSN cố định trước 113 chuyến (E1) và 112 chuyến (E2): chuyến có giờ yêu cầu từ phút 120 trở đi, hoặc trong lịch "mọi kỳ bình thường" được xếp từ phút 120 trở đi. | A, B | **Có.** Chi phí và J chỉ tính trên nhóm này. Chưa chứng minh tương đương F_ctl động. |
| 5 | **Điểm cuối của L** | Eq.(12) in tổng `j = 1..T_imb` của `(K(j+1) − K(j))²`. Bảng 7 cho L = 0 với DP (kế hoạch giống nhau mọi kỳ). | TSN cộng bước từ kỳ giảm cuối về mức bình thường (L "gồm hồi phục"), không cộng bước từ bình thường vào kỳ giảm đầu. | A | **Có.** Với kế hoạch giống nhau mọi kỳ, L vẫn khác 0 vì bước khôi phục. Hồ sơ cũ tính ra 93 bằng đại số từ số liệu Bảng 6, khác Load 0 ở Bảng 7; ý định tác giả chưa rõ. |
| 6 | **Trọng số α, β** | Eq.(6) có α, β; Eq.(14) viết Cost + L. | α = β = 1, thêm bảng β (D1). | B | **Có, ở β lớn.** Ở β ≥ 300, E1 đổi sang kế hoạch ổn định hơn (L 57 xuống 27) và chi phí tăng 1,18%. |
| 7 | **Đơn vị chi phí** | Bảng 3: H = 4167, M = 2916, L = 208 mỗi giờ; khách thường 50, quan trọng 100 mỗi giờ. | Dùng M cho A320, L cho ATR72 (loại do TSN gán); 150 khách A320, 30 khách ATR72 (do người nghiên cứu đặt); 128 chuyến A320, 16 chuyến ATR72. | B | **Có.** Chi phí là "đơn vị của paper", không đổi được thành tiền thật. "Economic L" không phải loại tàu bay Light. |
| 8 | **Baseline Need-based** | §6.2(ii): `q = β(i,j) · K_n` (tỷ lệ luồng nhân hạn ngạch bình thường). | Baseline chính dùng `q = tỷ lệ luồng mới × năng lực kỳ` (gọi Need-based\*). Bản đúng chữ paper giữ làm chẩn đoán: nó chỉ cấp 10/24 slot (E1) và 6/24 slot (E2) trong hai kỳ giảm, và không hợp lệ ở một số mức năng lực thấp. | A | **Có.** Đây là chuyển thể của TSN, mạnh hơn bản literal. Ở E1, Rate-based và Need-based\* cho cùng một kế hoạch. |
| 9 | **Làm tròn hạn ngạch** | Paper không nói cách làm tròn số nguyên. | Rate và Need\*: phần dư lớn nhất (Hamilton), hòa thì theo tên nhóm. Literal: làm tròn half-up. | T | Có thể: chọn quy tắc khác cho kế hoạch khác. Độ nhạy đã có ở C07. |
| 10 | **Thông tin E-MIT dùng** | Paper cũng tối ưu biết trước lưu lượng. | E-MIT biết giờ yêu cầu, loại tàu, số khách của cả 144 chuyến. Rate và Need\* chỉ dùng số đếm, cap và năng lực. | A | Có. So sánh không cùng mức thông tin. Phải nói rõ khi diễn giải mức giảm 4,6%. |
| 11 | **Sự kiện đo chậm** | Giờ cất cánh tính theo CTOT. | Chậm tại cổng nghiên cứu trừu tượng; không có CTOT, đường bay, hay phân cách theo cặp tàu bay. | A | Không có quan hệ tới quy trình thực tế. |
| 12 | **Giờ yêu cầu của 144 chuyến** | Có trong dữ liệu của paper nhưng không được công bố. | Tạo bằng công thức cố định: giữa mỗi khoảng chia đều trong kỳ, lệch theo nhóm (−2, −1, 0, 1, 2 phút). Không ngẫu nhiên. | B | **Có.** Kết quả nhạy với vị trí chuyến so với slot (ví dụ E2/G5 lỡ slot 150 vì chuyến đến lúc 152). |
| 13 | **Hồi phục** | Eq.(4): thời gian hồi phục theo luồng. | Hai định nghĩa riêng của TSN (đầu tiên hết tồn; hết tồn bền vững so với lịch bình thường). | A | Không ảnh hưởng J. Chỉ là chỉ tiêu báo cáo. |
| 14 | **Chỉ tiêu AF** | AF = số chuyến bị ảnh hưởng (Bảng 5). | AF luôn bằng toàn bộ nhóm đối chứng nên bỏ; thay bằng "chậm vượt so với bình thường" (D3). | A | Không đổi kế hoạch. Đổi cách báo cáo. |
| 15 | **Phạm vi độ nhạy** | Paper chạy C từ 15 đến 35 mỗi kỳ, hai kỳ bằng nhau. | TSN quét năng lực 4–22 (hai kỳ giảm cùng mức) và β. Không đổi thời lượng thời tiết (D4). | A | Giới hạn kết luận. |

## 4. Những chỗ paper tự mâu thuẫn (cần nêu khi báo cáo)

| Chỗ | Mâu thuẫn | Cách TSN xử lý |
|---|---|---|
| **Eq.(5), làm tròn của τ/(2K)** | Ảnh trang 4 cho thấy dấu làm tròn **lên** (⌈ ⌉). Hình 2 (8 chuyến/giờ cho 3 phút, 12 chuyến/giờ cho 2 phút) khớp làm tròn **xuống**. Bảng 5 in 8 chuyến/giờ là 4 phút, 12 chuyến/giờ là 3 phút, 16 chuyến/giờ là 2 phút: khớp làm tròn gần nhất (48 giá trị in cùng dòng, 11 cặp khác nhau, 0 sai lệch). Bảng 6 lại in 8 chuyến/giờ cả 3 phút lẫn 4 phút và 9 chuyến/giờ là 4 phút, trong khi Bảng 5 in 9 chuyến/giờ là 3 phút. Vậy không một quy tắc nào khớp cả ba nguồn (Hình 2, Bảng 5, Bảng 6). | Bộ lập lịch không dùng Eq.(5) nên kết quả không đổi (xem mục 6, lỗi 1). |
| **Eq.(7), `<` hay `≤`** | In `K < K_n`, nhưng cột ILP Bảng 5 dùng 16 = K_n. | TSN dùng `≤`. |
| **Eq.(8)** | Công thức τ/n cho 7,5 phút khi n = 8, nhưng văn bản và Hình 4 ghi 7 phút. | TSN theo công thức (7,5 phút, phân số chính xác). |
| **Eq.(12) và Bảng 7** | Tổng đến T_imb dùng K(T_imb + 1), nhưng Bảng 7 cho L = 0 với DP kế hoạch lặp lại. | Chọn L gồm hồi phục, ghi rõ là diễn giải. |
| **Ràng buộc "không cất cánh sớm"** | Ràng buộc (1) in `t_c > t_e` (nghiêm ngặt), §3.1 nói "tại hoặc sau", và chuyến đầu trong Hình 4 không chậm. | TSN theo `≥`. |
| **Thuật toán 2** | Mã giả có lỗi chỉ số (cùng một ô vừa nằm trong điều kiện vừa được gán), theo hồ sơ `HUANG_STEP02_DISCREPANCIES.md` mục 6. Hình 6 mô tả 6 trường hợp cho N = 3, T = 3, trong khi có 10 phép chia số nguyên không âm. | TSN dùng khoảng cách phân biệt (bản của văn bản); T = 2 không gặp khác biệt. |

## 5. So E-MIT với nghiệm tốt nhất toàn cục

**Cách làm.** Liệt kê mọi kế hoạch hạn ngạch hợp lệ cho hai kỳ suy giảm: mỗi kỳ tổng hạn ngạch bằng năng lực kỳ đó (Eq.(7) dạng đẳng thức), mỗi nhóm `0 ≤ q ≤ K`. Ở năng lực 12 có 578 vector mỗi kỳ, nên 334.084 kế hoạch. Mỗi kế hoạch được xếp lịch bằng chính bộ lập lịch `tsn_sim` và đo Cost + L (α = β = 1) bằng chính hàm của `tsn_sim`. Vậy đây là kiểm tra độc lập về **tìm kiếm**, không phải về cách đánh giá (cách đánh giá được kiểm độc lập riêng trong test, bằng phân số và đọc CSV).
Mã: `tsn_live/check_global_optimum.py`. Kết quả: `tsn_live/outputs/ORACLE_*.json`. Ca năng lực 12 mất khoảng 10 phút mỗi kịch bản trên máy 2 nhân (334.084 lần xếp lịch); các mức năng lực gần bình thường chỉ mất vài giây.

**Ca gốc (năng lực 12): E-MIT trùng đúng nghiệm tốt nhất toàn cục, ở cả hai kịch bản.**

| Kịch bản | Số kế hoạch thử | J nhỏ nhất toàn cục | J của E-MIT | Chênh |
|---|---:|---:|---:|---:|
| E1 | 334.084 | 393.013,0 | 393.013,0 | 0,00% |
| E2 | 334.084 | 547.986,3 | 547.986,3 | 0,00% |

Ở E1 có một kế hoạch khác cùng J (đổi chỗ hạn ngạch G2 và G3 ở kỳ 3). Điều này cho thấy số E-MIT trên web không phải kết quả dàn dựng: nó là nghiệm tối ưu thật của hàm mục tiêu đã định nghĩa. Nó **không** chứng minh hàm mục tiêu hay các giả định (mục 3) là đúng.

**Ở mức năng lực khác, E-MIT có thể kém nghiệm toàn cục.** Đó là hệ quả đúng của thiết kế ba giai đoạn của paper (Giai đoạn 1 chốt tổng slot mỗi nhóm bằng chi phí gộp, không xét L):

| Kịch bản | Năng lực | Chênh của E-MIT so với toàn cục | Nghiệm toàn cục là gì |
|---|---:|---:|---|
| E1 | 5 | +0,33% | Kế hoạch (1,1,1,1,1) mỗi kỳ, trùng Rate-based và Need-based\* |
| E1 | 8 | 0,00% | |
| E1 | 16 | 0,00% | |
| E1 | 19 | +0,95% | Trùng Need-based\* |
| E1 | 20 | +0,84% | Trùng Need-based\* |
| E1 | 21 | +0,85% | Trùng Need-based\* |
| E1 | 22 | +0,85% | Kế hoạch (5,5,5,3,4) mỗi kỳ; Need-based\* cách nghiệm này +0,59% |
| E2 | 8 | +0,04% | |
| E2 | 16 | 0,00% | |
| E2 | 19 | +1,20% | Trùng Need-based\* |

Ý nghĩa cho báo cáo: kết quả "E-MIT giảm J so với Rate-based" đúng ở ca gốc và quanh vùng năng lực 8–16, nhưng E-MIT không phải lúc nào cũng thấp nhất: ở E1 kém cách chia đơn giản ở 19–22 slot/giờ (0,3% đến 1,0%) và ở 5 slot/giờ (0,3%); ở E2 kém ở 19 slot/giờ (1,2%). Cần nói thẳng điều này. Nó khớp với kết quả quét năng lực của web.


## 6. Lỗi tôi và hồ sơ cũ đã mắc

1. **Eq.(5) ghi là làm tròn xuống trong hồ sơ TSN, nhưng ảnh PDF là làm tròn lên.** `HUANG_STEP02_DISCREPANCIES.md` mục 1 và hàm `mit_interval` trong `tsn_sim/scheduler.py` dùng floor (q = 4 cho 7 phút). Theo ảnh PDF, ceiling cho 8 phút. Hàm này không được gọi ở đâu trong lịch bay hay kết quả, nên không đổi số nào. File thuộc tập đóng băng, nên tôi **không sửa**. Cần ghi chú đính chính trong báo cáo. `beijing_emit` dùng ceiling, khớp ảnh PDF.
2. **Tôi đã sửa nhầm một lần ở tin nhắn trước.** Bản nháp đầu của mục Eq.(5) trong bản quyết định ghi "làm tròn gần nhất khớp Bảng 5". Câu đó đúng với Bảng 5. Tôi đã bảo bạn câu đó "sai/lẫn khái niệm" và viết lại thành "floor"; việc sửa đó dựa vào hồ sơ cũ có lỗi (lỗi 1) nên cũng không đúng. Mục D6 trong `DECISIONS_20261027_TSN_LIVE.md` đã được viết lại theo mục 4 ở trên.
3. **Số "q<K kém khoảng 0,4%" tôi nêu ở phiên trước chưa được kiểm lại.** Không dùng số đó.
4. `config/provenance.csv` dòng P13 (loại tàu bay, chi phí) ghi "DEFERRED". Dòng này lỗi thời: hợp đồng V2 sau đó đã chọn A320/ATR72. Đây là hồ sơ lịch sử, không sửa.
5. Giao diện web có một câu "khoảng 0,2 giây" cho mỗi lần giải. Đo thực tế: 125–175 ms ở lần giải đầu. Đúng thứ tự độ lớn, nhưng là số gõ sẵn trong HTML.

## 7. Việc còn lại trước khi gọi là xong

1. Ghi 6 chỗ paper mâu thuẫn (mục 4) và 15 chỗ khác paper (mục 3) vào chương phương pháp của báo cáo.
2. ~~Quyết định cách xử lý mâu thuẫn Eq.(5)~~ Đã xong (28/10/2026, D9 và D10): giao diện mục 5 hiện MIT đúng công thức in, làm tròn lên, kèm slot Eq.(8).
3. Thư xin dữ liệu tác giả: đã gửi, không phản hồi. Quyết định (28/10/2026): dùng giả định có ghi rõ, không dùng cụm "tái lập số của Huang". Báo cáo ghi: đã xin dữ liệu tác giả, không nhận được trả lời.
4. GVHD chưa xem gì. Quyết định (28/10/2026): hoàn thiện rồi báo cáo một lần để GVHD sửa. Rủi ro cần biết: nếu GVHD đổi một quyết định nền (sector ARR tổng hợp, mô hình chi phí, định nghĩa L, `q ≤ K`) thì phải chạy lại phần kết quả. Mốc nội bộ của kế hoạch 8 tuần là 06/11 (bản thảo) và 22/11 (khóa báo cáo).
5. ~~Ô "Khác paper" trên giao diện~~ Đã xong (28/10/2026): mục 5 của web, kèm chế độ ngoài mạng (D10). Danh sách trên web gọn hơn mục 3 của hồ sơ này; hồ sơ này là bản đầy đủ.
6. Còn lại: chương phương pháp và kết quả của báo cáo, độ nhạy theo thời lượng thời tiết (chưa làm), duyệt của GVHD.
