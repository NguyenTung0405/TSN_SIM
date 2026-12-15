# Hướng 3 — Độ nhạy theo giờ yêu cầu: kết quả

Chạy ngày 07/11/2026 trên engine của web (`code_sha256` 137d03e7…), α = β = 1, quy ước q ≤ K,
200 mẫu cho mỗi kịch bản × biến thể, mỗi mẫu giải ở C = 10, 12, 14 (tổng 3.600 lần giải).

- **A**: giờ yêu cầu ngẫu nhiên đều trong kỳ (bước 0,1 phút).
- **B**: giữ mẫu so le của bộ gốc, mỗi nhóm dịch pha ngẫu nhiên.
- **AT**: như A, thêm hoán vị loại tàu bay giữa các chuyến cùng nhóm.

Mỗi mẫu giữ nguyên mã chuyến, nhóm, kỳ yêu cầu, năng lực, hạn mức và cách tính chi phí.
"Hạng của bộ gốc" là tỷ lệ mẫu có mức giảm nhỏ hơn hoặc bằng bộ gốc
(dưới 50% nghĩa là bộ gốc cho mức giảm thấp hơn phần lớn các mẫu).

## Kết quả chính

1. **E-MIT có Cost_ctl thấp hơn cả hai đối chứng ở 3.600/3.600 mẫu.** Mức giảm nhỏ nhất
   so với Need-based* là 0,4% (E1, C = 12, biến thể AT).
2. **E1: số của báo cáo là số thận trọng.** Ở C = 12, mức 4,65% của bộ gốc nằm ở hạng
   18% (A) và 13% (B); trung vị là 10,0% (A) và 7,5% (B). Mức kỳ vọng 10% ở mục 1.2 nằm
   trong khoảng thường gặp.
3. **E2: số của báo cáo ở C = 14 nằm ở mép trên với biến thể A.** So với Need-based*, mức
   28,05% của bộ gốc ở hạng 99,5% (trung vị A là 20,4%); so với Rate-based, 55,6% cao hơn
   mọi mẫu A. Với biến thể B, bộ gốc lại nằm ở nửa dưới (hạng 20% và 16,5%). Nghĩa là độ lớn
   mức giảm ở E2 phụ thuộc rõ vào cách giờ yêu cầu rơi trong kỳ.
4. **Xu hướng theo năng lực.** Ở E2, trung vị mức giảm so với Need-based* tăng theo C ở cả
   hai biến thể (A: 8,4 → 18,6 → 20,4%; B: 10,3 → 23,2 → 31,4%). Ở E1 thì không ổn định:
   A tăng (9,1 → 10,0 → 12,0%), B giảm (8,0 → 7,5 → 6,5%), khớp với nhận xét "không đơn điệu"
   của báo cáo.
5. **Loại tàu bay ít ảnh hưởng.** AT gần như trùng A; giờ yêu cầu là nguồn biến động chính.

![Hình](Hinh_do_nhay_gio_yeu_cau.png)

**Mức giảm Cost_ctl của E-MIT so với Rate-based (%)**

| Kịch bản | C | Biến thể | E-MIT thắng cả hai | 5% | Trung vị | 95% | Bộ gốc | Hạng của bộ gốc |
|---|---|---|---|---|---|---|---|---|
| E1 | 10 | A | 200/200 | 3,1 | 9,1 | 18,1 | 6,4 | 28,5% |
| E1 | 12 | A | 200/200 | 3,0 | 10,0 | 19,9 | 4,6 | 18,0% |
| E1 | 14 | A | 200/200 | 3,4 | 12,0 | 20,7 | 6,5 | 17,5% |
| E1 | 10 | B | 200/200 | 4,5 | 8,0 | 14,8 | 6,4 | 29,0% |
| E1 | 12 | B | 200/200 | 3,7 | 7,5 | 16,5 | 4,6 | 13,0% |
| E1 | 14 | B | 200/200 | 4,0 | 6,5 | 15,2 | 6,5 | 49,0% |
| E1 | 10 | AT | 200/200 | 3,2 | 9,1 | 18,1 | 6,4 | 29,0% |
| E1 | 12 | AT | 200/200 | 2,8 | 9,9 | 19,5 | 4,6 | 18,5% |
| E1 | 14 | AT | 200/200 | 3,9 | 11,7 | 21,7 | 6,5 | 16,5% |
| E2 | 10 | A | 200/200 | 25,0 | 28,8 | 33,0 | 32,3 | 89,5% |
| E2 | 12 | A | 200/200 | 28,2 | 33,1 | 38,5 | 38,6 | 95,0% |
| E2 | 14 | A | 200/200 | 38,1 | 43,9 | 50,2 | 55,6 | 100,0% |
| E2 | 10 | B | 200/200 | 31,0 | 33,5 | 36,3 | 32,3 | 24,0% |
| E2 | 12 | B | 200/200 | 37,1 | 40,5 | 44,2 | 38,6 | 24,5% |
| E2 | 14 | B | 200/200 | 54,1 | 58,5 | 63,9 | 55,6 | 16,5% |
| E2 | 10 | AT | 200/200 | 25,0 | 29,0 | 32,8 | 32,3 | 90,5% |
| E2 | 12 | AT | 200/200 | 28,1 | 33,3 | 38,1 | 38,6 | 96,5% |
| E2 | 14 | AT | 200/200 | 37,7 | 43,9 | 50,0 | 55,6 | 100,0% |

**Mức giảm Cost_ctl của E-MIT so với Need-based* (%)**

| Kịch bản | C | Biến thể | E-MIT thắng cả hai | 5% | Trung vị | 95% | Bộ gốc | Hạng của bộ gốc |
|---|---|---|---|---|---|---|---|---|
| E2 | 10 | A | 200/200 | 4,9 | 8,4 | 10,8 | 6,9 | 43,0% |
| E2 | 12 | A | 200/200 | 13,7 | 18,6 | 23,7 | 21,4 | 79,5% |
| E2 | 14 | A | 200/200 | 14,4 | 20,4 | 26,7 | 28,0 | 99,5% |
| E2 | 10 | B | 200/200 | 6,7 | 10,3 | 11,9 | 6,9 | 12,5% |
| E2 | 12 | B | 200/200 | 18,6 | 23,2 | 28,3 | 21,4 | 22,5% |
| E2 | 14 | B | 200/200 | 24,3 | 31,4 | 39,3 | 28,0 | 20,0% |
| E2 | 10 | AT | 200/200 | 4,8 | 8,4 | 10,9 | 6,9 | 40,5% |
| E2 | 12 | AT | 200/200 | 13,9 | 19,1 | 24,4 | 21,4 | 76,5% |
| E2 | 14 | AT | 200/200 | 13,8 | 20,7 | 26,6 | 28,0 | 99,5% |

Ở E1, Rate-based và Need-based* cho cùng kế hoạch nên chỉ có một bảng.

---

## Bản nháp phụ lục PL6 (để nhóm sửa câu chữ)

**PL6. Độ nhạy theo giờ yêu cầu của chuyến bay**

Các kết quả ở Chương 4 dùng một bộ giờ yêu cầu tổng hợp duy nhất cho mỗi kịch bản. Vì độ
chậm sinh ra khi giờ yêu cầu không trùng các mốc tiếp nhận, một câu hỏi tự nhiên là mức giảm
chi phí của E-MIT có phụ thuộc vào cách đặt giờ yêu cầu hay không. Để trả lời, chúng tôi tạo
200 bộ giờ yêu cầu khác nhau cho mỗi kịch bản. Mỗi bộ giữ nguyên mã chuyến, nhóm và kỳ yêu cầu
của từng chuyến, nên số chuyến theo nhóm và theo kỳ, hạn mức, năng lực và cách tính chi phí
không đổi; chỉ giờ yêu cầu bên trong kỳ thay đổi. Chúng tôi dùng hai cách tạo: (A) đặt giờ
ngẫu nhiên đều trong kỳ; (B) giữ mẫu so le của bộ gốc nhưng dịch pha ngẫu nhiên cho từng nhóm.
Một lượt thứ ba (AT) lặp lại cách A và hoán vị thêm loại tàu bay giữa các chuyến cùng nhóm.
Với mỗi bộ, tập chuyến tính chi phí được xác định lại theo đúng quy tắc ở mục 3.4.2; quy tắc
này cho lại đúng 113 và 112 chuyến khi áp dụng cho bộ gốc.

E-MIT có Cost_ctl thấp hơn cả Rate-based và Need-based* ở toàn bộ 3.600 lần giải
(Bảng PL6.1, Hình PL6.1). Ở E1, mức giảm 4,65% của bộ gốc thấp hơn khoảng 80% số mẫu; trung
vị ở C = 12 là 10,0% với cách A và 7,5% với cách B. Ở E2, độ lớn mức giảm phụ thuộc rõ hơn vào
cách tạo giờ: tại C = 14, mức 28,05% so với Need-based* của bộ gốc nằm gần mép trên của cách A
(trung vị 20,4%) nhưng ở nửa dưới của cách B (trung vị 31,4%). Trung vị mức giảm so với
Need-based* ở E2 tăng theo năng lực ở cả hai cách, trong khi ở E1 xu hướng theo năng lực đổi
chiều giữa hai cách. Hoán vị loại tàu bay hầu như không làm thay đổi kết quả.

Như vậy, kết luận về chiều so sánh (E-MIT thấp hơn hai đối chứng) không phụ thuộc vào một bộ
giờ yêu cầu cụ thể trong phạm vi đã xét; còn độ lớn mức giảm nên được hiểu là một khoảng giá
trị, không phải một con số cố định. Phân tích này vẫn dựa trên dữ liệu tổng hợp và các giả định
của Chương 3.

### Gợi ý chỉnh câu ở thân bài (chỉ thêm, không đổi số v1)

- **5.1, sau Q1:** "Khi thay đổi giờ yêu cầu trong 200 bộ dữ liệu, E-MIT vẫn thấp hơn hai đối
  chứng ở mọi lần giải; mức giảm ở E1 thường nằm trong khoảng 3–22% (PL6)."
- **5.1, Q3 (năng lực):** thêm "xu hướng tăng ở E2 vẫn giữ khi thay đổi giờ yêu cầu; độ lớn ở
  C = 14 phụ thuộc cách đặt giờ (PL6)".
- **5.1, đoạn đối chiếu kỳ vọng 10%:** có thể nói mức 4,65% của E1 là trường hợp thận trọng.
- **5.3:** câu "dữ liệu chuyến được tổng hợp" có thể thêm "độ nhạy theo giờ yêu cầu được xét ở
  PL6; độ nhạy theo thời lượng suy giảm và cấu trúc chi phí chưa xét".
