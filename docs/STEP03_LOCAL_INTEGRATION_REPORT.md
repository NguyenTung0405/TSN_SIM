# Tích hợp TSN_SIM Bước 3 vào bản local 95 tests

Ngày: 26/10/2026. Trạng thái: **PASS về tích hợp/kiểm chứng kỹ thuật**.
Nhãn kết quả: **ENGINEERING_PRELIMINARY_NOT_FINAL_HUANG_METHOD_COMPARISON**.
Không coi đây là kết quả nghiên cứu chính thức hoặc bằng chứng thắng thế.

## 1. Nguồn, sao lưu và thư mục làm việc

ZIP đính kèm đọc được: 69 tệp, 764.066 byte, CRC không lỗi.
SHA256: 3ec65e1430eb009ac7f2559030fb08c6cf57c060c5a3a6a68bccd57abe80977a.

- Bản gốc giữ nguyên: code/TSN_SIM_Codex_FULL/TSN_SIM.
- Bản làm việc mới: code/TSN_SIM_STEP03_BALANCED_INTEGRATED_20261026_3e4f6f96/TSN_SIM.
- Backup đầy đủ: code/TSN_SIM_BACKUPS/TSN_SIM_before_STEP03_20261026_3e4f6f96.zip.
- Backup SHA256: a9ebac3cfe93a948cac2a480a28a17bc522f27a3c6fc3bebb693c39de0b4f627.

Đã đối chiếu từng byte của cả **67 tệp gốc** với backup và bản sao làm việc.
Kiểm tra lại cuối phiên: dự án gốc không thay đổi, mọi tệp gốc trong bản sao
vẫn có cùng SHA256. Không sửa/import/sao chép mã S06.
Manifest đầu phiên nằm tại ../MERGE_MANIFEST.json.

## 2. Cách hợp nhất

Gói FULL dùng snapshot cũ 86 tests. Tám tệp trong gói khác bản local, gồm
README, ba tài liệu trạng thái, sensitivity output và ba mô-đun
objectives/research_trial/research_sensitivity. **Không lấy đè tám tệp này.**
Không nhập lại các file cũ dù giống nhau; không xóa file local ngoài gói.

Chỉ thêm 10 tệp mới từ ZIP:

1. README_STEP03_FIRST.md
2. config/research_contract_v2_BALANCED_REVIEW.json
3. data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv
4. docs/CODEX_PROMPT_STEP03_REVIEW.txt
5. docs/STEP03_METHOD_DECISIONS.md
6. docs/STEP03_TRIAL_QA.md
7. scripts/generate_balanced_cost.py
8. tests/test_step03_provisional.py
9. tsn_sim/baselines.py
10. tsn_sim/research_step03.py

Năm output Step03 trong ZIP chỉ dùng làm bằng chứng đối chiếu; các kết quả
trong bản làm việc được tính lại. Emit.py, scheduler.py, objectives.py,
research_trial.py, research_sensitivity.py, io.py và toàn bộ mã/tests local
được bảo toàn. Không sửa các file khóa Step 01 hoặc dữ liệu chi phí/cohort V1.
CSV chi phí V2 là tệp mới, không thay V1.

## 3. Các sửa tương thích chỉ trong phần mới

Phát hiện và tái hiện bằng tests thất bại trước khi sửa:

- CLI Step03 đã ghi kết quả đúng nhưng báo lỗi do in đường dẫn tiếng Việt
  vào console Windows dùng ASCII/cp1252. Chỉ escape JSON console bằng
  ensure_ascii=True; JSON/CSV lưu trên đĩa vẫn UTF-8 và giữ nguyên byte.
- Kiểm tra tổng ATR72 theo nhóm/kỳ không phát hiện việc đổi hai ID trong
  cùng nhóm/kỳ. Thêm guard dựng lại đúng rotation được contract V2 khai báo,
  từ lịch yêu cầu khóa, để kiểm tra từng ID và cột period/request/group.
- Kiểm tra nhãn economic proxy NOT_WAKE và hai cột chi phí hiển thị khớp
  hệ số theo giờ/chia 60. Không sử dụng các cột hiển thị đã làm tròn để tối ưu.
- Need literal diagnostic từ chối cap âm, bool hoặc không nguyên; không đổi
  công thức beta*K_i hoặc quy tắc half-up.

Chỉ baselines.py và research_step03.py mới nhập được sửa sau khi tích hợp.
Không đổi formula, heuristic phân bổ, trọng số, cost coefficients, hoặc ID
trong CSV. Thêm tests/test_step03_local_integration.py gồm 7 tests.
Hai lượt review độc lập và review phần sửa không còn finding quan trọng
đối với ca E1 hiện tại.

## 4. Kết quả kiểm thử và tái lập

| Kiểm tra | Kết quả |
| --- | --- |
| Bản local trước tích hợp | 95/95 PASS; validator 25/25 |
| Chỉ thêm các tệp ZIP | 114/114 PASS = 95 local + 19 bổ sung |
| Sau sửa tương thích/guard | 121/121 PASS = 95 + 19 + 7 |
| Validator dữ liệu gốc | PASS_STATIC_CORE_TIMING_REVIEW_PENDING 25/25 |
| R1–R6 E1 V1 và sensitivity V1 tính lại trong bộ nhớ | Giống byte với output local cũ |
| E1 Step03 chạy hai lần | 5/5 output giống từng byte |
| So với 5 output Step03 trong ZIP thật | 5/5 SHA256 khớp |
| Bản sao nguồn sạch, không mang tmp/results | 121 tests PASS; E1 exit 0; 5 output cùng SHA256 |
| Generator V2 với TARGET tạm nội bộ | Tạo lại CSV V2 giống từng byte |
| Backup, bản gốc và 67 tệp local được bảo toàn | PASS |

Lệnh chạy từ bản làm việc mới:

```powershell
python -B tests/validate_inputs.py --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B -m tsn_sim.research_step03 --root .
```

Log và hồ sơ máy:
[STEP03_LOCAL_VERIFICATION.json](../results/step03_exploratory/local_integration/STEP03_LOCAL_VERIFICATION.json).
Thư mục này có unittest.log, static_validation.log, E1_run1/2.log, hai bảng
SHA256 và log chạy từ bản sao sạch. Manifest ghi hash nguồn/tests cuối cùng,
ZIP nhập, backup, đầu vào và output, cùng danh sách hai file mới đã sửa.

## 5. Kết quả E1 V2 thăm dò

Tất cả phương án dùng cùng **144 ID/a_f**, cost table V2, **113 ID cohort
đóng băng** (108 sau onset + TSNF032..036), scheduler và horizon 12 kỳ.
Cả bốn phương án hoàn tất 144/144, không censor, audit scheduler PASS.

V2 có 128 A320/16 ATR72; ATR72 theo G1..G5=(4,3,3,3,3), mỗi kỳ 0..7
có 2 ATR72. Hệ số theo giờ giữ nguyên 10.416 cho A320 và 1.708 cho ATR72,
theo ánh xạ kinh tế giả định; không phải phân loại wake hoặc giá VND/USD.

| Phương án | Cost_ctl (113) | Cost_all (144) | TD_all, phút | L | J |
| --- | ---: | ---: | ---: | ---: | ---: |
| E-MIT, giữ tổng quota pha 1 | 392.955,97 | 424.872,93 | 2.730 | 57 | 393.012,97 |
| Rate-based, integerized | 412.105,63 | 444.022,60 | 2.796 | 25 | 412.130,63 |
| Need-based* TSN | 412.105,63 | 444.022,60 | 2.796 | 25 | 412.130,63 |
| Need literal + half-up, chỉ chẩn đoán | 1.020.249,77 | 1.052.166,73 | 6.672 | 66 | 1.020.315,77 |

Chỉ làm tròn khi hiển thị. J=Cost_ctl+L cho alpha=beta=1; Cost_all không
tham gia chọn nghiệm. L có cả bước phục hồi đầu, không cộng onset.

| Phương án | Quota kỳ zero-based 2, G1..G5 | Quota kỳ 3 |
| --- | --- | --- |
| E-MIT | (1,3,4,3,1) | (5,2,2,1,2) |
| Rate / Need* TSN | (3,3,2,2,2) | (3,3,2,2,2) |
| Need literal diagnostic | (1,1,1,1,1) | (1,1,1,1,1) |

All-normal dùng cùng E1 a_f và V2 costs: Cost_ctl=122.069,97,
Cost_all=153.986,93, TD_all=984 phút. Đây là chẩn đoán năng lực, không phải
một baseline phân bổ hoặc fixture E0.
Không so chênh Cost V1–V2 để kết luận thuật toán tốt hơn: phân bố cost theo
ID đã thay ở phiên bản dữ liệu, còn thuật toán E-MIT cũ không đổi.

## 6. Khác biệt với Huang và giới hạn cần quyết định

Đã đối chiếu trực tiếp PDF Huang, đặc biệt p9 Section 6.2:

- Rate in lambda*K_i, lambda=Cw/Cnormal. Hamilton/lexicographic tie là quy
  tắc integerization TSN thêm vào; paper không chốt quy tắc này.
- Need in beta*K_i. Need-based* dùng beta*Cw là **chuyển thể TSN**, được
  đặt tên riêng, không âm thầm thay biểu thức paper.
- Need literal cộng half-up chỉ là chẩn đoán biểu thức in. Quota 5/12 để
  trống 7 suất và không thỏa sector equality Eq. (7). Không sử dụng hàng
  này như đối chứng exact-paper đã nghiệm thu hoặc chứng minh thắng thế.
- E1 cân đối làm Rate và Need* có cùng quota/kết quả. Cần một ca E2 nhu
  cầu lệch riêng để phân biệt; chưa tạo E2 hoặc sửa E1 trong đợt này.
- Khi cap bind ở E2, routine phân bổ ghế theo target deficit là một chi
  tiết heuristic bổ sung cần mô tả/duyệt, không tự gọi là Hamilton gốc
  không ràng buộc. Không đổi heuristic trong lần hợp nhất.
- Eq. (5) MIT và Eq. (8) slot duration tiếp tục tách biệt. Không có CTOT,
  wake-pair separation hoặc kiểm chứng an toàn tại biên kỳ.
- Eqs. (9)–(11) được chuyển từ chậm tại cất cánh sang abstract gate;
  fixed113 là proxy TSN, không phải F_ctl động literal theo T_fc.
- Eq. (12) có bước cuối suy giảm→phục hồi đầu, không cộng onset.
  q<=K là cách hiểu TSN khác dấu < in ở Eq. (7).
- Ba pha chỉ tối ưu trong candidate giữ nguyên tổng pha 1; không bảo đảm
  tối ưu toàn cục Eq. (6).

Nhãn USER_APPROVED trong contract/data của ZIP được giữ như metadata nguồn;
bản thân nhãn trong một tệp không chứng minh một quyết định mới của người
nghiên cứu. Việc tích hợp theo yêu cầu này cho phép kiểm tra/chạy thăm dò,
không chuyển kết quả thành nghiệm thu nghiên cứu chính thức.

## 7. Trạng thái bàn giao

Bản mới có thể chạy lại đầy đủ và dùng để rà soát Bước 3. Bản gốc cùng
backup vẫn nguyên vẹn; không chuyển nhánh hay tự ghi đè bản gốc.
Cần chốt tên/cách hiểu Need, integerization, ca nhạy E2 và phạm vi F_ctl
trước báo cáo so sánh cuối cùng. Không bổ sung GUI, ETOT/CTOT hoặc đường bay.
