# TSN_SIM — HOP DONG NGHIEN CUU R1-R6 v1 (BAN TRIỂN KHAI DE XEM XET)

**Ngày:** 26/10/2026. **Tình trạng:** `USER_APPROVED_PRINCIPLES_DETAIL_ASSUMPTIONS_UNDER_REVIEW` — người nghiên cứu đã chọn R1, phương án B ở R2, hai lớp Cost ở R3, R4 bám Eq. (12), R5 bám paper và yêu cầu R6 truy vết; **chưa xác nhận chi tiết phân bổ từng ID A320/ATR72 và cách cố định F_ctl_proxy 113**. Do đó dữ liệu chạy từ bản này chỉ là **EXPLORATORY / KHÔNG PHẢI KẾT QUẢ CHÍNH THỨC**.

**Nguồn chính:** Huang et al. (2019), *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management*, https://doi.org/10.1155/2019/6059608 ; file `references/Huang_et_al_2019.pdf`. Dữ liệu TSN hoàn toàn **tổng hợp**, không phải FPL hay năng lực khai thác được công bố. S06 không được chỉnh sửa hoặc import.

## R1 — Lịch yêu cầu (người nghiên cứu đã chốt)

Giữ 144 chuyến, cùng thời điểm yêu cầu `a_f` của `data/flights_E1_timing_provisional_144.csv` ở mọi phương pháp. Tệp gốc vẫn mang nhãn `PROVISIONAL` vì bị khóa SHA256 từ Step 01; **quyết định R1 trong hợp đồng này là lớp phê duyệt bổ sung**, không chỉnh sửa file dữ liệu cũ. Mốc tiếp nhận là **abstract research gate**, không phải CTOT/ETOT thật.

12 kỳ, 60 phút/kỳ, 5 nhóm, nhu cầu 18/kỳ trong 8 kỳ đầu. Năng lực 23 bình thường, giảm 12 ở kỳ zero-based 2 và 3, rồi phục hồi 23. G4=4, G5=4, tổng ngân sách =8.

## R2 — Phương án B: giả định chi phí không đồng nhất

| Thuộc tính | A320 (đại diện) | ATR72 (đại diện) |
|---|---:|---:|
| Số chuyến trong bản thăm dò | 128 | 16 |
| Nhóm chi phí kinh tế theo Bảng 3 Huang | M-proxy | L-proxy |
| Chi phí tàu bay theo paper / giờ | 2.916 | 208 |
| Hành khách thường giả định | 150 | 30 |
| Chi phí người/giờ (Eq. 11) | 50 | 50 |
| Chi phí chậm / giờ | 10.416 | 1.708 |

Tỷ trọng 128/16 và **quy tắc gán mỗi chuyến thứ 9 thành ATR72** kế thừa bản *đề xuất v0.1*; **người nghiên cứu mới chốt chọn phương án B, chưa xác nhận riêng quy tắc rải 16 chuyến**. Do chu kỳ gán, 16 ATR72 hiện tập trung ở **G3=8, G4=8**, các nhóm khác bằng 0; điều này có thể làm thiên lệch so sánh công bằng giữa luồng. Phải xem xét trước khi đưa ra kết luận chính thức. Trạng thái: thăm dò, còn cần duyệt phân bổ ID/tỷ trọng. Đây là **ánh xạ kinh tế giả định**, KHÔNG phải nhóm wake turbulence: ATR72 vẫn thuộc Medium theo phân loại nhiễu động truyền thống; tốc độ 8/4 NM/phút KHÔNG tham gia vòng tối ưu quota.

## R3 — Chi phí kép (đã thống nhất nguyên tắc; chốt quy tắc kỹ thuật có điều kiện)

Phân biệt sự kiện `a_f` (yêu cầu mốc) và `s_f` (xếp lịch mốc). `delay_f = s_f-a_f >=0` phút. Huang tính `Cost` trên các chuyến chịu điều tiết `F_ctl` theo thời gian `T_fc=T_imb+T_rec` (Mục 2.2 và Eqs. 9–11), với delay gắn với CTOT. **TSN chưa có khả năng chứng minh F_ctl động theo T_rec như paper**, nên không gọi tập dưới đây là *F_ctl literal của Huang*.

**Lớp 1 — `Cost_ctl_proxy_TSN` (dùng làm mục tiêu thuật toán trong bản thăm dò):** tập ID cố định trước khi chạy gồm tất cả chuyến có `a_f >= 120` **hoặc** có `a_f <120` nhưng vẫn chưa được nhận ở phút 120 theo lịch tham chiếu **năng lực bình thường dùng CÙNG 144 `a_f`**. Kết quả: **113 ID** = 108 yêu cầu sau onset + 5 carry-in (`TSNF032`..`TSNF036`). Có **31 ID ngoài tập**. Danh sách xuất ở `data/control_cohort_TSNR3_FIXED113_REVIEW.csv`. Không thay đổi danh sách theo phương pháp hoặc kết quả tối ưu.

**Lớp 2 — `Cost_all_144` (chỉ số báo cáo bổ sung):** công thức Eq. 9–11 với đủ 144 chuyến, gồm chậm do làm tròn slot ngay cả khi không suy giảm. Chỉ số này KHÔNG dùng thay `Cost_ctl_proxy_TSN` trong hàm mục tiêu; chỉ dùng minh bạch ảnh hưởng tổng thể. Đồng thời báo `TD_ctl/TD_all`, `AF_ctl/AF_all`.

Đối chiếu phục vụ giải thích sử dụng **chính lịch 144 `a_f` E1 với năng lực luôn 23**, KHÔNG sử dụng E0 slot-aligned fixture. Báo `Delta Cost`/`Delta TD` giữa cùng input và hai chế độ năng lực, **không gọi đó là lợi ích của E-MIT so với rate/need**.

Nếu có chuyến `CENSORED` ở phút 720: `Cost_ctl`, `Cost_all`, `TD_ctl`, `TD_all` đầy đủ đều = null / không thể kết luận; báo ID và số chưa phục vụ.

**Giới hạn nghiên cứu cần xem lại:** tập 113 này rộng hơn một tập điều tiết được xác định theo thời điểm kết thúc phục hồi thay đổi theo chiến lược. Việc lựa chọn fixed cohort hỗ trợ đối chứng công bằng nhưng là **phương án chuyển thể cần mô tả rõ**, không phải tái hiện hoàn toàn `F_ctl` Huang. Nên bổ sung ca nhạy theo `T_fc` nếu cần bảo vệ phạm vi lý thuyết.

## R4 — Độ ổn định L (bám paper Eq. 12)

`L = sum_g [(q_g,4 - q_g,3)^2 + (K_g - q_g,4)^2]` với **số kỳ đếm từ 1**, ở TSN kỳ 3–4 suy giảm và kỳ 5 phục hồi. Theo zero-based, các mốc tương ứng là `2`, `3`, `4`. Tính cả bước **cuối suy giảm → kỳ phục hồi đầu**, KHÔNG cộng bước bình thường → suy giảm đầu (không nằm trong Eq. 12 in). L là độ biến động quota, không phải thời gian dọn backlog. Kiểm thử E1 tính lại L theo lịch và đối chiếu với stage3.

## R5 — Trọng số / giới hạn kết luận

Ca chính: `alpha=1, beta=1`, tương thích cách Eq. (14) viết `Cost_g+L_g` của Huang; Eq. (6) cho phép trọng số. Không âm thầm chuẩn hóa Cost và L hay gọi `J` là tiền. `beta=0,100,1000` là ca NHẠY TSN phụ. Báo riêng Cost và L vì khác thang đo.

## R6 — Các chuyển thể TSN phải ghi chú

| Thành phần | Giữ từ Huang | Điều chỉnh/giới hạn TSN |
|---|---|---|
| 3 pha E-MIT | Algorithm 1, Algorithm 2 cho T_imb=2, Fig.7 | Năm nhóm TSN, hai kỳ suy giảm |
| MIT/slot | Eq. (5) `floor(tau/(2q))` và Eq. (8) `tau/q` khác nhau | Không tự suy pair separation; chưa chứng minh an toàn ATC, chưa xử lý ranh giới kỳ |
| Năng lực nhóm | Eq. (7) in dấu `<` | Dùng `q<=K` như nghĩa giới hạn tối đa, phải ghi sai khác và có thể thử nhạy |
| Cost | Eqs. (9)–(11) | `Cost_ctl_proxy_TSN` trên 113 ID đóng băng; `Cost_all_144` báo bổ sung; chậm tại gate, không phải cất cánh |
| L | Eq. (12) | Bảo toàn cả bước phục hồi đầu tiên |
| Hàm mục tiêu | Eqs. (6), (14) | Chọn 1:1; khác thang Cost/L; không khẳng định tối ưu toàn cục |
| Bài toán sector | Nhiều luồng vào một sector bị giảm capacity | TSN ARR tham chiếu AIP, capacity 23→12 do giả định nghiên cứu, không phải số liệu thực |
| G4-G5 | Không có budget 8 riêng như thế | Với K4=K5=4, budget 8 là ràng buộc dư; không được nói có borrowing động |
| Tối ưu toàn cục | Thuật toán ba pha bám mô tả paper | Chỉ tối ưu J trong tập candidate giữ nguyên tổng quota chọn tại pha 1 |

## Nghiệm thu và bước tiếp

- 4 tệp đầu vào gốc bất biến và được kiểm tra theo SHA256.
- R1/R3 nguyên tắc/R4/R5/R6 đã được người nghiên cứu đồng ý; lựa chọn R2-B đã đồng ý.
- **Chưa khóa:** quy tắc chi tiết 128/16 và nhóm chứa ATR72; danh sách `F_ctl_proxy=113` là đề xuất kỹ thuật bám R3 nhưng chưa được người nghiên cứu xác nhận riêng.
- Bản chạy có thể cung cấp **số liệu thăm dò tái lập**; không công bố là so sánh nghiên cứu cuối cùng, không kết luận E-MIT tốt hơn phương pháp khác trước Step 03.
