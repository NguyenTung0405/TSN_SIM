# Các giả định cần nghiệm thu trước khóa kết luận

**EXPLORATORY_NOT_FINAL —26/10/2026.** Đây là danh sách quyết định nghiên cứu,
không tự thu hồi hoặc cấp thêm phê duyệt cho các nguyên tắc R1–R6 đã ghi.
R1–R6/V2 cho phép fixture đang thử; điều đó chưa chứng minh các chuyển thể
đồng nhất với Huang hoặc đại diện traffic thực. Không cần thay dữ liệu/engine
để giữ nguyên bộ benchmark hiện tại.

| Quyết định | Đã kiểm chứng | Điều còn cần người nghiên cứu nghiệm thu |
| --- | --- | --- |
| Timing/nhu cầu | E1/E2 giữ nguyên144request, tái lập đúng | Tính đại diện midpoint/stagger và nhạy grid phase; không suy ra ưu thế khai thác từ slot sớm hơn request2 phút |
| Cost mapping | Công thứcEqs9–11 và chia60 exact; known rates đầy đủ | A320→M,ATR72→L là proxy kinh tế; đơn vị,150/30 khách,50/h và ý nghĩa thực nghiệm cần lý do rõ; không phải wake |
| Type-ID placement | Rotations giữ128/16 và bucket totals | E1 có đổi plan/TD; quyết định dùng roster có căn cứ hay báo dải nhạy thay một con số duy nhất |
| Cohort | Fixed113 E1/frozen112 E2 giữ đúng IDs ở mọi ca | Lý do scope cố định thay dynamic F_ctl,T_fc; vai trò Cost_ctl vsCost_all và việc type trong cohort đổi khi rotate |
| Stage1 zero resource | v(0) là recovery-only cost thật, không zero giả; oracle đúng min | Diễn giải phần khởi tạo/zero chưa đầy đủ của Alg1; không khẳng định nguyên paper đã chỉ rõ mọi state |
| Ties | E1 hai aggregate minima; lex xác định đúng | Trình bày giữ một đại diện, không tự gán mọi tie cùng finalJ; mở rộng search cần yêu cầu/phê duyệt riêng |
| Need comparator | Rate,Need literal,Need* tách rõ; integer plans đối chiếu exact | Need*=share*Cw là TSN; chọn baseline chính, rounding/tie và new-demand share có phù hợp câu hỏi nghiên cứu không |
| L/J | Eq12 có first recovery; cùng alpha=beta1 trong từng ca | Scaling Cost/L, ý nghĩa beta; không so J khácprices/scopes/scenarios hoặc gọi J là tiền |
| Service/fairness | G4/G5 E2 q0=120phút, max134/88, không mất chuyến | Có chấp nhận mức chậm đó cho nghiên cứu không; nếu cần fairness/maxwait phải khai báo mô hình mới, chưa thêm lần này |
| Recovery | First-zero và sustained-excess được giữ song song | Chọn tên/diễn giải phù hợp, báo cảhai; không tự gọi làEq4 hoặc timestampCTOT |
| Kết luận toàn cục | Proxy và conditional minima exact, có counterexampleTEST_ONLY | Không viết “global optimum Eq6”; nếu cần chứng minh/đối chiếu global phải là tác vụ nghiên cứu riêng |
| Khả năng khái quát | Hai fixture xác định và sáu bộ giá đã kiểm | Chưa có đại diện nhiều ngày/bất định/thống kê hay xác nhận nghiệp vụ |

Không được nghiệm thu các dòng trên chỉ vì223 unit tests PASS hoặc vì J thấp
hơn trong một fixture. Có thể đóng băng mã/input/output kỹ thuật với nhãn
thăm dò; khóa kết luận nghiên cứu phải ghi rõ các quyết định và giới hạn này.
