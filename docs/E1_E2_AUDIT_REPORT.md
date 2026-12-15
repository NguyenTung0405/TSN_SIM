# Kiểm toán và giải thích kết quả E1–E2

Ngày 26/10/2026. **EXPLORATORY_NOT_FINAL**.

Phần mềm và số liệu được kiểm chứng cho hai fixture tổng hợp đã khóa. Báo cáo
không nghiệm thu giả định nghiên cứu, không kết luận ưu thế tổng quát của E-MIT,
không xác nhận công bằng nghiệp vụ hoặc tối ưu toàn cục của Eq.(6).

## 1. Phạm vi, nguồn và bảo toàn

Chỉ bổ sung lớp phân tích, tests và đầu ra kiểm toán. Không thay scheduler,
E-MIT, đối chứng, input E1/E2, hệ số chi phí, cohort hay công thức Huang.
Không mở/import/sao chép/sửa S06. Không GUI, CTOT hoặc mô phỏng đường bay.

E1 được dùng là **balanced V2** của Bước3: 128 A320/16 ATR72,
ATR theo nhóm=(4,3,3,3,3), cohort113. Không lấy sensitivity V1 từ
`research_sensitivity.py` hoặc báo cáo R1–R6 cũ làm kết quả beta của V2.
E2 dùng đúng dữ liệu đã đạt168 tests, cohort112, ATR=(5,4,4,2,1).
Tất cả144 chuyến vẫn được xếp lịch ở mọi phương án, chỉ Cost_ctl lọc cohort.

Manifest đầu phiên bảo vệ **133 tệp** nguồn/data/tests/kết quả cũ tại
`results/e1_e2_audit/verification/PRE_AUDIT_MANIFEST.json`.
Runner E1/E2 được gọi lại **trong bộ nhớ** và so byte với JSON đóng băng;
không gọi writer cũ để ghi lại các thư mục E1/E2. Mọi tệp được bảo vệ còn
nguyên SHA256 sau kiểm chứng. Một tên test mới bị trùng tệp test cũ đã được
phát hiện bằng kiểm tra hash: khôi phục tệp cũ đúng byte từ backup, đổi test
mới thành `test_e1_e2_analysis.py`, rồi chạy lại đầy đủ. Dữ liệu/engine không
bị thay đổi trong quá trình này.

## 2. Định nghĩa chỉ tiêu

Mỗi nhóm được báo riêng **all** và **ctl**:

- TD=Σ(s_f−a_f), phút tại abstract gate; AF=Σ1(delay>0).
- Mean=TD/N, gồm cả delay0. Cột `mean_affected_delay_min`=TD/AF là chỉ tiêu
  khác. Trung bình sector phải là ΣTD/ΣN, không trung bình đều năm group means.
- Max là delay lớn nhất trong đúng group/scope. Nhóm/scope rỗng không có mean
  hoặc max; chia0 trả null. Có chuyến chưa hoàn tất thì group không có bộ
  chỉ tiêu đầy đủ; lọc cohort không che censor. Global Cost/TD/J tuân thủ chính
  sách censor cũ. Tất cả phương án đang báo cáo đều hoàn tất144 chuyến.
- Cost theo Eqs.(9)–(11), A320=10416 đơn vị/giờ, ATR72=1708 đơn vị/giờ,
  nhân delay(phút)/60. Đây là proxy kinh tế, không phải VND/USD hay wake type.
- L=Σ_g[(q[g,3]−q[g,2])²+(q[g,4]−q[g,3])²], q[g,4]=K_g.
  Theo Eq.(12), gồm bước phục hồi đầu, không cộng bước vào suy giảm.
- J=Cost_ctl+beta*L, alpha1. J có đơn vị hỗn hợp. Chỉ so cùng scenario,
  cohort/cost scope và beta. Không so J beta1000 với J beta1, hoặc diễn giải
  J E1/E2 là cùng một thí nghiệm chỉ đổi một yếu tố.

N_all E1=(32,32,32,24,24), N_ctl=(25,25,25,19,19).
N_all E2=(40,40,40,16,8), N_ctl=(31,31,31,13,6).
AF_all=144 và AF_ctl=113/112 cho cả bốn phương án **và lịch all-normal**.
Vì vậy AF tuyệt đối không phân biệt tác động suy giảm trong hai fixture này;
không được hiểu AF là số chuyến tăng delay do điều tiết.

## 3. Kết quả chính beta1 và phân bố giữa các nhóm

**EXPLORATORY_NOT_FINAL**; Cost làm tròn2 chữ số, delay/phút.

| Scenario / phương án | Cost_ctl | TD_all | Mean_all | Max_all | L |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 E-MIT restricted | 392955.97 | 2730 | 18.96 | 68 | 57 |
| E1 Rate | 412105.63 | 2796 | 19.42 | 67.5 | 25 |
| E1 Need* TSN | 412105.63 | 2796 | 19.42 | 67.5 | 25 |
| E1 Literal diagnostic | 1020249.77 | 6672 | 46.33 | 99.5 | 66 |
| E2 E-MIT restricted | 547941.33 | 3721 | 25.84 | 134 | 45 |
| E2 Rate | 893130.93 | 5890 | 40.90 | 78 | 25 |
| E2 Need* TSN | 697428.67 | 4654 | 32.32 | 74 | 27 |
| E2 Literal diagnostic | 1595830.13 | 10309 | 71.59 | 134 | 80 |

Mean delay của tất cả chuyến theo G1..G5:

| Scenario / phương án | G1 | G2 | G3 | G4 | G5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 E-MIT | 18.5 | 21.0625 | 12.375 | 16.5 | 28 |
| E1 Rate=Need* | 14.75 | 15.25 | 29.625 | 19 | 18 |
| E1 Literal diagnostic | 50.75 | 50.5 | 49.5 | 39 | 38 |
| E2 E-MIT | 22.4 | 24.4 | 21.9 | **47.75** | **26.125** |
| E2 Rate | 41 | 40 | 57.3 | 14 | 16.75 |
| E2 Need* | 23.9 | 40 | 39 | 25.25 | 16.75 |
| E2 Literal diagnostic | 78.8 | 77.8 | 76.8 | 47.75 | 26.125 |

E1 E-MIT phân bố delay khác Rate dù đều dùng24/24 suất suy giảm: G3 có mean
thấp hơn, G1/G2/G5 có mean cao hơn. Mục tiêu tổng chi phí có trọng số aircraft/
passenger, thời điểm slot và vị trí type-ID ảnh hưởng lựa chọn; mục tiêu này
không tối thiểu hóa mean/max riêng cho mọi nhóm. E1 max E-MIT68 còn lớn hơn
Rate67.5: tổng Cost thấp hơn không bảo đảm mọi chỉ tiêu đều thấp hơn.

E2 dành nhiều quota cho G1..G3 có nhu cầu5=cap bình thường5. Backlog của các
nhóm này khó giảm trong lúc nhu cầu mới vẫn tiếp tục đến phút480. G4/G5 có
nhu cầu2/1<cap4 nên có dư phục hồi. Đây là cơ chế của fixture giải thích sự
khác biệt, chưa phải kết luận E-MIT có ưu thế khoa học tổng quát.

## 4. Phân tích riêng quota0 của G4/G5 ở E2

Pha1 chỉ tối thiểu hóa aggregate Cost proxy, dùng grid gộp[120,240), rồi
chốt tổng **(8,8,8,0,0)**. Pha2/3 chỉ chia các tổng đó; không có minimum-service,
maximum-wait hoặc intergroup-fairness constraint.

G4/G5 không bị bỏ chi phí: v_G4(0)=112567.4667 và v_G5(0)=29882.0667,
tức chi phí khi chỉ được phục vụ từ pha phục hồi. Nguồn đối chiếu ở bảng
`STAGE1_COSTS_EXPLORATORY.csv`, có cả giá trị Fraction chính xác.

| Thay đổi một đơn vị aggregate tại nghiệm pha1 | Chênh proxy Cost |
| --- | ---: |
| Lợi ích khi cho G4 từ0 lên1 | giảm36883 |
| Tổn thất khi lấy G1 từ8 xuống7 | tăng53104.8 |
| Tổn thất khi lấy G2 từ8 xuống7 | tăng53913.4 |
| Tổn thất khi lấy G3 từ8 xuống7 | tăng53602.4 |
| Chuyển một đơn vị G1→G4 | tăng16221.8 |
| Cho G5 từ0 lên1 | không đổi proxy Cost |

Với G5, duy nhất một aggregate slot ở phút120 đến trước request152 nên hết
hạn; v(0)=v(1). Có2 aggregate slots120/180 thì v(2)=16862.0667. Vì vậy không
được giả định lợi ích tuyến tính hoặc mỗi suất cấp đều được dùng.
Các exchange chỉ là chẩn đoán objective pha1, không phải kế hoạch mới được
áp dụng hoặc bằng chứng toàn cục cho J.

Tác động thực tế ở beta1:

| Group | q2/q3 | n2/n3 | backlog cuối kỳ2/3 | TD_all | Mean_all | Max_all | Cost_ctl |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| G4 | 0/0 | 0/0 | 3/5 | 764 | 47.75 | **134** | 112567.47 |
| G5 | 0/0 | 0/0 | 1/2 | 209 | 26.125 | **88** | 29882.07 |

Max G4 là E2F033: request106, nhận240, delay134; đây là carry-in trước onset.
Max G5 là E2F047: request152, nhận240, delay88. Hai kỳ không phục vụ không
đồng nghĩa mất chuyến hoặc không bao giờ được phục vụ; tất cả chuyến đều
hoàn tất. Cũng không thể xem các max này là chấp nhận được về nghiệp vụ khi
chưa có tiêu chí nghiên cứu hoặc nghiệp vụ được duyệt.

## 5. Quota được cấp và slot thực tế được dùng

Quy tắc Eq.(8): slot=j*60+k*60/q, k=0..q−1; FSFS request/ID, không nhận sớm.
Slot trống hết hạn, không vay chéo nhóm hoặc chuyển quota sang kỳ sau.

`C−n = (C−Σq) + (Σq−n)`:
phần chưa phân bổ và phần đã phân bổ nhưng không dùng là hai nguyên nhân khác.

| Scenario / phương án | C hai kỳ | Tổng q | Dùng n | Chưa cấp C−q | Đã cấp nhưng trống q−n | n/q |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E1 E-MIT | 24 | 24 | 24 | 0 | 0 | 100% |
| E1 Rate=Need* | 24 | 24 | 24 | 0 | 0 | 100% |
| E1 Literal diagnostic | 24 | 10 | 10 | 14 | 0 | 100% |
| E2 E-MIT | 24 | 24 | 24 | 0 | 0 | 100% |
| E2 Rate | 24 | 24 | 21 | 0 | 3 | 87.5% |
| E2 Need* | 24 | 24 | 23 | 0 | 1 | 95.83% |
| E2 Literal diagnostic | 24 | 6 | 6 | 18 | 0 | 100% |

E2 Rate nhận10 rồi11 chuyến; Need* nhận11 rồi12. Ví dụ G5 request152 trong
kỳ2: Rate q2 tạo slots120/150 đều quá sớm; Need* q1 chỉ có120. Không có
admission kỳ đó dù quota dương; scheduler không làm mất chuyến. Các slot
dành cho nhóm ít nhu cầu không tự chuyển sang G1..G3 đang backlog.

Trong cả12 kỳ, ba phương án chính cùng q254, nhận144 (56.69% quota dùng).
Literal E1 q240, E2 q236, vẫn nhận144 nên n/q nhìn cao hơn (60%/61.02%)!
Không suy ra hiệu quả tốt hơn: mẫu số quota ít hơn, thiếu cấp ở giai đoạn
quan trọng, và nhiều slot cuối horizon trống vì nhu cầu đã dừng. n/C toàn
horizon đều144/254 khi tất cả hoàn tất. Bảng riêng theo kỳ và cửa sổ suy giảm
cần thiết để tránh kết luận sai từ một tỷ lệ tổng.

## 6. Hồi phục: tách backlog tự nhiên khỏi excess

Xuất riêng cho mỗi nhóm và sector:

1. Biên cuối kỳ đầu j>=4 có backlog0.
2. Biên đầu mà với **mọi kỳ tương lai và mọi nhóm liên quan**, actual backlog
   <= all-normal backlog. Không chỉ so tổng để tránh nhóm này che nhóm khác.
3. Thời điểm chuyến cuối được nhận; không đồng nhất với biên quan sát60 phút.

Cả hai độ dài hồi phục dưới đây tính từ phút240, không tự nhận là Eq.(4).

| Scenario / phương án | Biên hết excess / độ dài | Biên backlog0 / độ dài |
| --- | --- | --- |
| E1 E-MIT | **420 / 180** | 540 / 300 |
| E1 Rate=Need* | **480 / 240** | 540 / 300 |
| E1 Literal diagnostic | 540 / 300 | 540 / 300 |
| E2 E-MIT | 540 / 300 | 540 / 300 |
| E2 Rate | 600 / 360 | 600 / 360 |
| E2 Need* | 540 / 300 | 540 / 300 |
| E2 Literal diagnostic | 600 / 360 | 600 / 360 |

E2 E-MIT G4 hết excess ở biên360, nhưng backlog0 chỉ ở540: backlog1 của kỳ5..7
giống lịch bình thường. G5 có backlog0 ở300 nhưng còn request tương lai và
chuyến cuối ở465. Không diễn giải “backlog0” thành “đã xử lý hết mọi nhu cầu”.

All-normal E1 TD_all984, E2 TD_all1168; delay bình thường khác0 do request
không khớp slot. Không quy toàn bộ TD của phương án suy giảm cho cú sốc năng lực.

## 7. Nhạy beta: đổi trade-off thời gian, không thêm công bằng

Alpha giữ1, beta chỉ nhận0,1,100,1000 như yêu cầu. Pha1 không có beta nên
tổng vẫn E1=(6,5,6,4,3), E2=(8,8,8,0,0). E1 có exchange aggregate G3→G2
đồng chi phí; engine vẫn giữ đại diện tie xác định cũ, không mở rộng qua các
tổng pha1 đồng tối ưu. Không tìm nghiệm J toàn cục ngoài miền này.

| Scenario | beta | Cost_ctl | L | J |
| --- | ---: | ---: | ---: | ---: |
| E1 | 0 | 392955.97 | 57 | 392955.97 |
| E1 | 1 | 392955.97 | 57 | 393012.97 |
| E1 | 100 | 394697.57 | 37 | 398397.57 |
| E1 | 1000 | 397600.23 | 27 | 424600.23 |
| E2 | 0 | 547941.33 | 45 | 547941.33 |
| E2 | 1 | 547941.33 | 45 | 547986.33 |
| E2 | 100 | 547941.33 | 45 | 552441.33 |
| E2 | 1000 | 550118.33 | 35 | 585118.33 |

E1 beta1000 quota các nhóm=(3,3),(3,2),(3,3),(2,2),(1,2), L giảm nhưng Cost tăng.
E2 beta1000 thành (4,4) cho G1..G3; G4/G5 vẫn(0,0). L=35 gồm32 từ hai bước
0→4 của G4/G5 và3 từ ba bước4→5 của G1..G3. **L là ổn định quota theo thời
gian, không phải công bằng giữa nhóm.** Tăng beta không giải quyết zero totals.

Các baseline không phụ thuộc objective beta; giữ plan/schedule/Cost/L và chỉ
tính lại J=Cost_ctl+beta*L. CSV có đủ32 trường hợp, cùng objective signature
trong cùng scenario/beta. Không gọi việc rescore này là baseline được tối ưu.
Beta chưa chuẩn hóa theo cost units; không dùng độ lớn tùy ý làm bằng chứng
nghiệm nghiên cứu đã bền vững hoặc trọng số đã được hiệu chỉnh theo Huang.

## 8. Nhất quán đối chứng và khác biệt với Huang

- Rate=(Cw/Cnormal)*K; cùng K và C nên vector E1/E2 đều(3,3,2,2,2).
- Need* dùng tỷ trọng **new requests** nhân Cw, không tính thêm backlog.
  E1 Hamilton ra cùng vector Rate; đó là một plan, không phải hai bằng chứng
  đối chứng độc lập. E2 ra(4,3,3,1,1), khác Rate do nhu cầu lệch.
- Công thức in Sec.6.2 trang9 cho Need literal là share*K_i; Need*=share*Cw
  là chuyển thể TSN. Literal half-up E1=(1,1,1,1,1), E2=(1,1,1,0,0), thiếu
  cấp so với sector12. Giữ riêng vai trò chẩn đoán, không coi capacity-matched.
- Hamilton/lex và independent half-up không được paper chỉ định đầy đủ.
  Kiểm toán tái dựng raw Fraction và rounding riêng để đối chiếu frozen plans.
  Chưa đổi quy tắc làm tròn hoặc đặt lại timing để làm đối chứng đẹp hơn.
- Eq.(5) MIT có floor và khác Eq.(8) slot exact; q4 cho MIT7 phút và slot15.
  Giữ audit khác biệt ví dụ60/8 trong paper, không âm thầm dùng7 thay7.5.
- Eq.(12) gồm phục hồi đầu; Eq.(7) in q<K trong khi TSN dùngq<=K, còn search
  E-MIT giữ tổng quota=C mỗi kỳ. Validator cho phép underallocation chẩn đoán.
- Algorithm1 aggregate proxy, Algorithm2 distinct separators (T2), Sec.4.3
  restricted search giữ nguyên. T>2 và Eq4/F_ctl động vẫn là giới hạn đã nêu.
- Cohort cố định113/112, abstract gate, no-early/tie, shared4+4 không vay và
  các quan sát recovery là quy ước TSN; không khẳng định tương đương khai thác.

Nguồn gốc và ambiguity chi tiết giữ nguyên tại
[HUANG_STEP02_DISCREPANCIES.md](HUANG_STEP02_DISCREPANCIES.md),
[STEP03_METHOD_DECISIONS.md](STEP03_METHOD_DECISIONS.md) và PDF đóng gói.

## 9. Tệp bàn giao và tái lập

Chỉ thêm code `tsn_sim/audit_beta.py`, `tsn_sim/research_audit.py`,
tests `test_audit_beta.py`, `test_e1_e2_analysis.py`, script vẽ và tài liệu mới.

Tại `results/e1_e2_audit/`:

| Tệp | Nội dung |
| --- | --- |
| AUDIT_RESULTS_EXPLORATORY.json | 8 ca chính, 32 ca beta, định nghĩa và toàn bộ chi tiết |
| GROUP_PERIODS_EXPLORATORY.csv | 480 hàng group/kỳ: quota, admission, backlog, unused |
| GROUP_METRICS_EXPLORATORY.csv | 80 hàng group/scope: TD, AF, mean, affected mean, max, Cost, normal/excess |
| GROUP_RECOVERY_EXPLORATORY.csv | 40 hàng recovery từng nhóm |
| SECTOR_PERIODS_EXPLORATORY.csv | 96 hàng theo kỳ, đủ phân rã capacity/slot |
| SECTOR_METRICS_EXPLORATORY.csv | Tổng chỉ tiêu, hai recovery, signatures |
| CAPACITY_WINDOWS_EXPLORATORY.csv | 24 hàng theo toàn horizon/suy giảm/phục hồi |
| BETA_SENSITIVITY_EXPLORATORY.csv | 32 ca, Cost/L/J, stage1, quota suy giảm, signature |
| BETA_GROUP_METRICS_EXPLORATORY.csv | 320 hàng group/scope/beta |
| BETA_GROUP_PERIODS_EXPLORATORY.csv | 1920 hàng group/kỳ/beta |
| BASELINE_CONSISTENCY_EXPLORATORY.csv | Raw exact và integerization so với dữ liệu khóa |
| STAGE1_COSTS_EXPLORATORY.csv | v_i(A), v_i(0), marginal và tổng được chọn |
| STAGE1_EXCHANGES_EXPLORATORY.csv | Chẩn đoán chuyển một đơn vị aggregate, không áp dụng plan mới |
| FLIGHTS_EXPLORATORY.csv | 1152 hàng flight/method/scenario để trace delay/cohort/cost |
| figures/ | 4 biểu đồ, mỗi biểu đồ PNG+SVG có nhãn EXPLORATORY_NOT_FINAL |
| verification/ | Logs, manifest trước/sau, script tái lập và oracle độc lập |

Lệnh từ thư mục TSN_SIM:

```powershell
python -B -m tsn_sim.research_audit --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B results/e1_e2_audit/verification/reproduce_audit.py
python -B results/e1_e2_audit/verification/independent_audit.py
```

Biểu đồ dùng ReportLab charts và PDFium đã có trong bundled runtime, không
cài dependency mới. Matplotlib ở Python mặc định thiếu, bản venv lỗi DLL;
không sửa môi trường hoặc package. Lệnh vẽ dùng bundled Python:

```powershell
& 'C:/Users/Tung Nguyen/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B scripts/plot_e1_e2_audit.py
```

Kiểm chứng: **189/189 tests PASS**=168 cũ+10 beta+11 phân tích, không skip;
validator E1 25/25 và E2 frozen validation PASS. Hai lần chạy cho14/14 output
CSV/JSON giống byte; bản sao sạch giữ frozen E1/E2 làm nguồn đầu vào, chạy189
tests PASS và14 output cùng SHA256. Không dùng thư mục tmp hoặc output mới
của audit làm nguồn cho bản sao này.

Oracle độc lập dùng raw CSV/JSON, Fraction, tự dựng slots, không import engine:
**38169 checks,0 failures**, liệt kê362 tổ hợp E1 và7 tổ hợp E2 trong miền
Stage1 cố định, khớp8 nghiệm E-MIT beta và dựng lại32 schedules/group metrics/
recovery/utilization/J. Không xác minh tối ưu pha1 độc lập trong lần audit này
hoặc tối ưu toàn cục Eq6. Censor/empty scope được kiểm bằng unit tests.
Tất cả133 tệp trước audit giữ nguyên hash.

Hai lần xuất biểu đồ cho8/8 PNG/SVG cùng SHA256, kích thước PNG2400×1560,
SVG nhúng font, mọi hình có nhãn EXPLORATORY_NOT_FINAL. Đã kiểm tra trực quan
cả4 hình. Bằng chứng tại `verification/FIGURE_VERIFICATION.json`; hồ sơ cuối
tại `verification/FINAL_AUDIT_VERIFICATION.json`. Snapshot133 tệp đầu phiên
được lưu trong `verification/PRE_AUDIT_SNAPSHOT.zip`, đối chiếu từng nội dung
với manifest đầu phiên, không chứa scratch hoặc phần audit mới.

Các biểu đồ:

- [Mean delay theo nhóm E1/E2](../results/e1_e2_audit/figures/01_group_mean_delay_all.png).
- [Quota/admission/backlog G4/G5 E2](../results/e1_e2_audit/figures/02_e2_g4_g5_quota_admitted_backlog.png).
- [Quota đã cấp và slot dùng trong suy giảm](../results/e1_e2_audit/figures/03_reduced_sector_allocated_used.png).
- [Nhạy beta: Cost_ctl và L](../results/e1_e2_audit/figures/04_beta_sensitivity_cost_ctl_L.png).

## 10. Những điểm phải trình bày trước GVHD

1. Kết quả kỹ thuật đã tái lập; sự hợp lệ khoa học của timing/type-ID/cost/
   cohort/đối chứng vẫn cần phê duyệt. Một fixture xác định không cho suy luận
   thống kê hoặc đánh giá đại diện traffic thực.
2. E-MIT đang chọn tổng chi phí trong miền restricted, có thể đổi gánh nặng
   sang nhóm ít nhu cầu và tạo max delay lớn. Không đánh đồng Cost với fairness.
3. Beta điều tiết biến động theo thời gian sau khi pha1 đã chốt. Nếu nghiên cứu
   cần minimum service/max wait, phải đề xuất biến thể riêng và phê duyệt;
   lần này chưa thêm hoặc đổi bất kỳ ràng buộc nào.
4. Need* là chuyển thể; literal thiếu cấp lớn. Cùng scheduler/cost/cohort chưa
   đủ để gọi mọi đối chứng công bằng. Integer tie/timing/type vẫn có độ nhạy.
5. Hồi phục và AF phụ thuộc định nghĩa. E1 first-zero che khác biệt excess;
   AF tất cả chuyến dương ngay cả all-normal. Không chọn cách đo theo kết quả
   thuận lợi; báo song song các định nghĩa đã công bố.
6. E1/E2 đồng thời khác demand, request placement, type distribution và cohort.
   Không gán chênh Cost/J giữa hai scenario chỉ cho nhu cầu lệch.
7. Cost units/trọng số chưa chuẩn hóa và gate delay không phải CTOT. Không
   đưa kết luận về phân cách an toàn hoặc khuyến nghị khai thác từ các bảng này.

Chưa mở rộng thuật toán. Bộ đầu ra này đủ để thảo luận cơ chế và hạn chế với
GVHD, chưa đủ để khóa xếp hạng phương pháp hoặc kết luận nghiên cứu chính thức.
