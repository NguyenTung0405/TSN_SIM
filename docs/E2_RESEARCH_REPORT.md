# E2: nhu cầu lệch giữa các nhóm luồng

Ngày kiểm chứng: 26/10/2026. **EXPLORATORY_NOT_FINAL**.
PASS về phần mềm và tính tái lập cho cấu hình đã khai báo;
chưa nghiệm thu kết quả nghiên cứu hoặc tính công bằng của đối chứng.

## 1. Phạm vi và bảo toàn dự án

Làm việc trong bản `TSN_SIM_STEP03_BALANCED_INTEGRATED_20261026_3e4f6f96/TSN_SIM`.
Đã đọc báo cáo tích hợp Bước 3, contract R1–R6, tài liệu quyết định đối chứng
và đối chiếu PDF Huang được đóng gói trước khi chỉnh sửa.

Backup trước E2:
`../../TSN_SIM_BACKUPS/TSN_SIM_before_E2_20261026_c97b615e.zip`.
SHA256: `2387871b652cf3ecabf81ffea49becf1351678b163da60207f9205fc8b38e5d9`.
Manifest SHA256 của 96 tệp cũ nằm cạnh ZIP, tên kết thúc
`_c97b615e_manifest.json`. Đã kiểm CRC và từng nội dung trong ZIP.

**Không sửa tệp cũ nào:** 96/96 tệp còn nguyên SHA256 sau toàn bộ thử nghiệm.
Bao gồm đầu vào E1 khóa, dữ liệu chi phí/cohort V1/V2, toàn bộ 121 tests cũ,
`emit.py`, `scheduler.py`, `objectives.py`, `baselines.py`, các runner E1 và
kết quả E1 cũ. Không đọc/import/sao chép/sửa S06. Không thêm GUI, CTOT hoặc
đường bay. Bản sao chạy sạch nằm trong `tmp/test_scratch/` của TSN_SIM này.

## 2. Quy tắc E2 khai báo trước tối ưu

Kế hoạch nằm tại [E2_IMPLEMENTATION_PLAN.md](E2_IMPLEMENTATION_PLAN.md);
đặc tả máy tại [E2_SKEW_EXPLORATORY.json](../config/E2_SKEW_EXPLORATORY.json).

- Tám kỳ có nhu cầu, mỗi kỳ G1–G5=(5,5,5,2,1), tổng 18; toàn bộ 144 chuyến.
  Tổng theo nhóm=(40,40,40,16,8). Không lấy lại ID hoặc danh sách cohort E1.
- Kỳ 60 phút; đánh giá 12 kỳ, [0,720). Sector bình thường 23, suy giảm 12
  tại chỉ số 2,3; phục hồi từ phút 240. K=(5,5,5,4,4), G4/G5=4+4,
  ngân sách chung 8, không vay chéo. Các số này giữ nguyên từ E1.
- `a_f=60*j+(r+0.5)*60/D_g+offset_g`, j=0..7, r=0..D_g-1;
  offset G1–G5=(-2,-1,0,1,2) phút. Đây là thời điểm tổng hợp xác định,
  chưa phải dữ liệu khai thác. Đặt E2F001..E2F144 sau khi sắp xếp theo
  (request,group,rank); scheduler luôn dùng (request,flight_id).
- 128 A320/16 ATR72; 16 A320 và 2 ATR72 mỗi kỳ nhu cầu. Phân bổ ATR theo
  nhu cầu bằng Hamilton/tie tên nhóm tăng dần: (5,4,4,2,1).
  Cặp nhóm ATR cho kỳ 0..7 lần lượt (G1,G2),(G3,G1),(G2,G3),(G1,G4),
  (G2,G3),(G1,G5),(G2,G4),(G3,G1). Trong nhóm-kỳ, vị trí được chọn bằng
  `(số lần đã chọn nhóm trước đó+chỉ số nhóm)%D_g`, thứ tự request/ID.
  Cặp nhóm và công thức đã ghi trước khi chạy tối ưu; không tìm rotation
  theo kết quả chi phí. Đây vẫn là giả định cần nghiên cứu viên duyệt.
- Giữ hệ số V2: A320=2916+150*50=10416 đơn vị/giờ;
  ATR72=208+30*50=1708 đơn vị/giờ; chi phí chuyến=delay(phút)*hệ số/60.
  Không dùng cột thập phân làm tròn làm hệ số tối ưu. Proxy kinh tế M/L của
  Huang không phải phân loại wake; không quy đổi sang VND/USD.
- Cohort Cost_ctl được tính từ **lịch all-normal của cùng E2**, đóng băng
  trước tối ưu: request>=120 HOẶC scheduled_normal>=120. Kết quả **112**:
  108 chuyến từ phút 120 và 4 carry-in E2F033..E2F036. Còn 32 chuyến chỉ
  thuộc Cost_all. Không áp dụng máy móc fixed113 của E1.

Generator kiểm tra từng byte đúng quy tắc, số chuyến/nhóm/kỳ, type/ID,
cohort/lịch tham chiếu, hash E1 nguồn và hash tệp E2. Sửa tệp rồi cập nhật
manifest thủ công vẫn bị phát hiện bởi tái dựng canonical. Chặn liên kết
file/junction thoát workspace. Runner không tạo lại hoặc chọn lại cohort.

## 3. Các phương án dùng chung và định nghĩa chỉ tiêu

Cùng 144 request E2, bảng chi phí, cohort 112, scheduler, horizon và ràng
buộc cho E-MIT, Rate, Need* và Need literal. Tất cả phương án hợp lệ cùng
`L=sum_g[(q[g,3]-q[g,2])^2+(q[g,4]-q[g,3])^2]`, q[g,4]=K_g (Eq.12).
Không cộng bước đi vào suy giảm. `J=Cost_ctl+L`, alpha=beta=1; Cost_all
chỉ bổ sung. J có đơn vị hỗn hợp, không gọi là tiền hoặc utility đã chuẩn hóa.
Chữ ký hàm mục tiêu/phạm vi giống nhau cho mọi phương án E2.

Điều này chỉ bảo đảm cùng phép tính, chưa chứng minh phương pháp đối chứng
đã hợp lý. J của E1 và E2 **không tương đương trực tiếp** do khác tập chuyến,
thời điểm, cohort và cách đặt type theo nhóm. Không dùng chênh J E1/E2 để
kết luận tác động riêng của nhu cầu lệch.

TD là tổng admission delay, AF là số chuyến có delay>0; báo riêng ctl/all.
Có chuyến chưa hoàn tất tại 720 thì Cost/TD đầy đủ và J bị giữ `null`;
không đặt bằng 0. Tất cả bốn phương án chính của E2 đã hoàn tất 144 chuyến.

Thời gian hồi phục trong báo cáo là **quan sát scheduler**, không tự nhận
là Eq.(4) của Huang. Xuất hai cách: kỳ đầu hết backlog sau suy giảm và kỳ
đầu không còn backlog vượt lịch all-normal trong tất cả các kỳ về sau.
Đo ở biên cuối kỳ; thời lượng tính từ phút 240. Xuất riêng thời điểm chuyến
cuối được tiếp nhận để không nhầm với độ phân giải 60 phút của backlog.

## 4. Kết quả định lượng

**EXPLORATORY_NOT_FINAL.** Cost tính bằng paper cost units, TD bằng phút;
bảng làm tròn 2 chữ số, JSON/CSV giữ giá trị xuất đầy đủ.

| Phương án | Cost_ctl (112) | Cost_all (144) | TD_ctl | TD_all | AF_ctl/all | L | J |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E-MIT ba pha, miền cố định pha 1 | 547941.33 | 588347.67 | 3464 | 3721 | 112/144 | 45 | 547986.33 |
| Rate, Hamilton/tie tăng | 893130.93 | 933537.27 | 5633 | 5890 | 112/144 | 25 | 893155.93 |
| Need* TSN, Hamilton/tie tăng | 697428.67 | 737835.00 | 4397 | 4654 | 112/144 | 27 | 697455.67 |
| Need literal, half-up — chẩn đoán | 1595830.13 | 1636236.47 | 10052 | 10309 | 112/144 | 80 | 1595910.13 |

Các giá trị trên chỉ mô tả cấu hình đã khai báo. Không kết luận E-MIT tốt
hơn đối chứng hoặc tối ưu toàn cục. E-MIT cấp 0 cho G4/G5 trong cả hai kỳ
suy giảm; mô hình hiện tại không có minimum-service/fairness constraint.
Không tự thêm ràng buộc để làm kết quả đẹp hơn.

| Phương án | q kỳ 2 (G1..G5) | q kỳ 3 | n thực tế kỳ 2/3 | backlog lớn nhất | biên hết backlog | thời lượng từ 240 | chuyến cuối |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| E-MIT | (5,3,4,0,0) | (3,5,4,0,0) | 12/12 | 16 | 540 | 300 | 504 |
| Rate | (3,3,2,2,2) | như kỳ 2 | 10/11 | 19 | 600 | 360 | 552 |
| Need* | (4,3,3,1,1) | như kỳ 2 | 11/12 | 17 | 540 | 300 | 528 |
| Literal diagnostic | (1,1,1,0,0) | như kỳ 2 | 3/3 | 34 | 600 | 360 | 576 |

Tất cả kỳ còn lại có quota (5,5,5,4,4). Tổng quota của ba phương án so sánh
chính bằng 12 trong hai kỳ suy giảm; số nhận thực tế n có thể thấp hơn quota
do thời điểm yêu cầu và slot không dùng được, không được chuyển thành quota
kỳ sau. Literal chỉ cấp 3/12 (25%) và nhận 3/12; không coi là đối chứng
đã cân bằng năng lực. Ràng buộc TSN `sum(q)<=C` PASS nhưng literal không
đáp ứng equality của Eq.(7) áp cho tìm kiếm E-MIT.

Backlog cuối kỳ 0..11:

| Phương án | Chuỗi backlog |
| --- | --- |
| E-MIT | 4,4,10,16,12,10,10,10,0,0,0,0 |
| Rate | 4,4,12,19,18,18,18,18,2,0,0,0 |
| Need* | 4,4,11,17,14,14,14,14,0,0,0,0 |
| Literal diagnostic | 4,4,19,34,30,28,28,28,12,0,0,0 |

Không vi phạm audit scheduler/caps/group/shared/no-early/conservation;
unfinished=0. Chỉ tiêu hồi phục theo excess-over-normal và hết backlog
trùng biên trong ca E2 này, không mặc định chúng luôn đồng nhất.
Lịch all-normal cùng E2 có TD_all=1168, TD_ctl=911,
Cost_all=183462.06666666668, Cost_ctl=143055.73333333334, AF=112/144.
Delay bình thường khác 0 do request không khớp slot; đây là tham chiếu chẩn
đoán, không thay request E2 bằng fixture E0. 32 chuyến ngoài cohort có
Cost=40406.333333333336 và TD=257 ở mọi phương án chính.

## 5. Độ nhạy với làm tròn

Rate raw=(60/23,60/23,60/23,48/23,48/23); Need* raw=(10/3,10/3,10/3,4/3,2/3).
Hamilton trước lấy floor, sau phân bổ suất còn lại theo phần dư lớn nhất;
tie mặc định tên nhóm tăng dần. Khác E1, E2 không còn trùng quota giữa hai
heuristic. Không thay quy tắc để tạo ra khác biệt sau khi thấy kết quả.

| Phương án/rounding | q mỗi kỳ suy giảm | tổng q/12 | Cost_ctl | L | J | vai trò |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Rate Hamilton tăng | (3,3,2,2,2) | 12/12 | 893130.93 | 25 | 893155.93 | chính |
| Rate Hamilton tie giảm | (2,3,3,2,2) | 12/12 | 895453.07 | 25 | 895478.07 | nhạy tie |
| Need* Hamilton tăng | (4,3,3,1,1) | 12/12 | 697428.67 | 27 | 697455.67 | chính |
| Need* Hamilton tie giảm | (3,3,3,2,1) | 12/12 | 778827.47 | 25 | 778852.47 | nhạy tie |
| Rate floor độc lập | (2,2,2,2,2) | 10/12 | 1125511.33 | 35 | 1125546.33 | thiếu năng lực, chẩn đoán |
| Need* floor độc lập | (3,3,3,1,0) | 10/12 | 818741.47 | 37 | 818778.47 | thiếu năng lực, chẩn đoán |
| Rate half-up độc lập | (3,3,3,2,2) | 13/12 | null | null | null | INVALID, không chạy lịch |
| Need* half-up độc lập | (3,3,3,1,1) | 11/12 | 805721.47 | 30 | 805751.47 | thiếu năng lực, chẩn đoán |
| Literal half-up hoặc floor | (1,1,1,0,0) | 3/12 | 1595830.13 | 80 | 1595910.13 | công thức in, chẩn đoán |

G4 có phần dư 1/3 trong Need*, cùng với G1..G3; khi tie giảm G4 nhận suất
bổ sung sau G5. Không nhầm reverse với chỉ đảo thứ tự G1..G3.
Rate tie đảo có cùng TD nhưng khác chi phí vì vị trí aircraft/type khác.
Need* nhạy tie rõ: Cost_ctl đổi khoảng 81398.8; cần khảo sát tính đại diện
trước khi xếp hạng. E-MIT vốn chọn quota nguyên nên không gán Hamilton
cho thuật toán này. Không sửa ngầm vector INVALID=13 để lấp thành 12.

## 6. Đối chiếu Huang (2019)

Nguồn: `references/Huang_et_al_2019.pdf`, DOI 10.1155/2019/6059608.
Giữ nguyên audit tại [HUANG_STEP02_DISCREPANCIES.md](HUANG_STEP02_DISCREPANCIES.md).

| Điểm | Triển khai/phạm vi E2 |
| --- | --- |
| Eq.(5), Eq.(8), Fig.4 | MIT=max(floor(tau/(2q)),sep) khác slot_span=tau/q. Scheduler giữ Eq.(8) exact; ví dụ 60/8=7 trong paper không khớp 7.5 của công thức. Không sửa theo ví dụ làm tròn. q=0 không có slot, không chia 0. |
| Eqs.(9)–(11) | Cùng chi phí theo delay của từng chuyến và proxy A320/ATR72 đã công bố. Delay tại abstract gate không được gọi là CTOT/ground delay thực tế. |
| Eq.(12) | Gồm bước q3→q4 phục hồi, không gồm q1→q2 đi vào suy giảm (chỉ số 0-based). Không dùng L chỉ trong hai kỳ suy giảm. |
| Algorithm1, Eq.(13) | DP chi phí aggregate với một grid 120 phút/A_i, SC=24. Không thay thành tối ưu ngầm các chia kỳ. v_i(0) là recovery-only cost có thật, không mặc định 0. Tie xác định. |
| Algorithm2, Fig.6 | Distinct-separator candidates; với T_imb=2 trùng toàn bộ cặp nguyên bị chặn. T>2 có ambiguity với weak compositions; E2 không mở rộng T. |
| Sec.4.3, Fig.7, Eq.(14) | Search có ràng buộc tổng 12 mỗi kỳ, **cố định tổng pha 1**. Không chứng minh global optimum Eq.(6). |
| Eq.(7) | TSN dùng q<=K theo hợp đồng/guard Algorithm1, trong khi paper in q<K; shared4+4 không vay là quy định TSN. General validator chấp nhận underallocation cho chẩn đoán, E-MIT giữ equality. |
| Sec.6.2, trang in 9 | Rate=(Cw/Cnormal)*K; Need literal=beta*K. Need*=beta*Cw là chuyển thể TSN, không thay thế lặng lẽ công thức in. Paper không quy định đầy đủ integer rounding/Hamilton/tie. |
| Eqs.(1)–(4), F_ctl, T_rec | Cohort onset/carry-in cố định, horizon12, gate event, thứ tự tie và quan sát hồi phục là lựa chọn TSN; chưa chứng minh tương đương F_ctl động hay thời gian điều tiết Huang. |

Không thay công thức hoặc mã E-MIT gốc để xử lý bất kỳ ambiguity nào.

## 7. Kiểm chứng và tái lập

| Kiểm tra | Kết quả |
| --- | --- |
| Trước chỉnh sửa | validator25/25, 121/121 unit tests PASS |
| Sau bổ sung | **168/168 PASS**, không skip: 121 cũ+15 data+23 rounding+9 runner |
| Validator dữ liệu E1 | `PASS_STATIC_CORE_TIMING_REVIEW_PENDING 25/25` |
| Hai lần dựng input E2 | cùng bytes, khớp toàn bộ 5 artifact đóng băng |
| Hai lần chạy E2 | 7/7 JSON/CSV cùng SHA256 |
| E1 chạy lại | 5/5 output Step03 cùng SHA256 bản trước E2 |
| Bản sao nguồn sạch, không tmp/results | 168/168 PASS; validator25/25; E1 5/5, E2 7/7 cùng SHA256 |
| Bảo toàn nguồn | 96/96 tệp cũ nguyên SHA256, backup khớp nội dung |
| Oracle làm tròn | 98 toy cases đối chiếu; dữ liệu E2/cap/tie/invalid được test riêng |
| Oracle E-MIT độc lập full E2 | Stage1 xét107811 bounded vectors, 6258 có tổng24; Stage3 xét27, 7 feasible; khớp nghiệm duy nhất |
| Review độc lập | Không còn finding có thể hành động trong phần bổ sung |

Oracle full E2 dùng stdlib/raw CSV/JSON, tự dựng slot Fraction và cộng chi phí;
không import scheduler/adapter/DP/search. Pha1 chọn (8,8,8,0,0), chi phí proxy
1650355/3. Pha3 cho ((5,3),(3,5),(4,4),(0,0),(0,0)), Cost_ctl=1643824/3,
L=45, J=1643959/3; Cost_all=1765043/3. Chỉ xác nhận miền restricted, không
liệt kê hoặc tuyên bố nghiệm tối ưu toàn cục Eq.(6).

Bằng chứng: [reproducibility_audit.json](../results/e2_exploratory/verification/reproducibility_audit.json),
[independent_oracle.json](../results/e2_exploratory/verification/independent_oracle.json),
logs full/clean tests, E1/E2 runs và validator trong cùng thư mục.
Script tái lập bằng chứng và oracle cũng lưu tại đó; chạy script reproducibility
với `--backup-manifest ../../TSN_SIM_BACKUPS/TSN_SIM_before_E2_20261026_c97b615e_manifest.json`.
Chạy oracle bằng `python -B results/e2_exploratory/verification/independent_oracle.py`.

## 8. Tệp bổ sung

Không có tệp trước E2 bị sửa. Các nhóm tệp mới:

- `tsn_sim/e2_data.py`, `e2_rounding.py`, `research_e2.py`.
- `tests/test_e2_data.py`, `test_e2_rounding.py`, `test_e2_research.py`.
- `config/E2_SKEW_EXPLORATORY.json`; `data/e2/` gồm flights, costs, cohort,
  `INPUT_MANIFEST.json`.
- `LOCAL_E2_START_HERE.md`, tài liệu kế hoạch và báo cáo này.
- `results/e2_exploratory/E2_RESULTS_EXPLORATORY.json` (đầy đủ cả sensitivity),
  `E2_METRICS_EXPLORATORY.csv`, `E2_QUOTAS_EXPLORATORY.csv`,
  `E2_BACKLOG_EXPLORATORY.csv`, `E2_FLIGHTS_EXPLORATORY.csv`,
  `E2_ROUNDING_EXPLORATORY.csv`, `E2_SENSITIVITY_QUOTAS_EXPLORATORY.csv`.
- `results/e2_exploratory/verification/`: logs, scripts/oracle và manifest
  kiểm chứng cuối `E2_FINAL_VERIFICATION.json`.

## 9. Các quyết định nghiên cứu còn cần duyệt

1. Tính đại diện của D=(5,5,5,2,1), midpoint/stagger, horizon và abstract gate;
   `a_f` E2 là tổng hợp thăm dò; E1 cũ vẫn giữ trạng thái PROVISIONAL.
2. 128/16, passenger150/30, proxy kinh tế, ATR totals(5,4,4,2,1), period pairs
   và rotation ID; giữ hệ số V2 không có nghĩa các phân bổ E2 đã nghiệm thu.
3. Cohort112 theo onset/carry-in có thích hợp câu hỏi nghiên cứu không;
   quan hệ với F_ctl động và T_fc/T_rec trong Huang còn cần xác minh.
4. Need* hay Need literal cho báo cáo chính; định nghĩa nhu cầu là new demand
   hay có backlog, quy tắc integerization/tie và phạm vi đối chứng công bằng.
   Không tự đổi demand share sang backlog từ kết quả E2.
5. Độ nhạy type/timing/tie, alpha/beta và chuẩn hóa J; cùng số học không
   đồng nghĩa cùng giá trị nghiên cứu. Một fixture xác định không cho suy luận
   thống kê hoặc khẳng định ưu thế tổng quát.
6. Việc G4/G5 có quota0 trong suy giảm có chấp nhận về nghiên cứu không.
   Nếu yêu cầu minimum-service/fairness, đó là biến thể mô hình phải khai báo
   và phê duyệt riêng, không âm thầm sửa Huang.
7. Phương pháp đo hồi phục và chuyển đổi đơn vị/bối cảnh nghiệp vụ trước khi
   dùng chỉ tiêu này ngoài scheduler tổng hợp.

Sẵn sàng dùng E2 làm ca kiểm chứng thăm dò trong Bước3 và nghiên cứu độ nhạy
đã khai báo. Chưa sẵn sàng khóa kết quả chính thức hoặc xếp hạng phương pháp;
cần phê duyệt các giả định trên trước khi mở rộng kết luận nghiên cứu.
