# Bộ hồ sơ nghiệm thu và kết quả báo cáo chuyên đề, phiên bản 1.0

**Hoàn thiện ngày 27/10/2026. DRAFT — EXPLORATORY_NOT_FINAL. Chờ nghiệm thu của người nghiên cứu.**

Đây là lớp trình bày từ kết quả E1 balanced V2/E2 đã lưu. Không chạy thêm tối ưu,
đổi input, scheduler, E-MIT hay đối chứng để tạo các bảng/hình. Kiểm thử có thể
chạy lại những ca mô phỏng trong bộ kiểm thử; chúng không được coi là kết quả
nghiên cứu mới. S06 nằm ngoài phạm vi và không được thao tác.

## 1. Đọc theo thứ tự

1. [Hợp đồng nghiên cứu phiên bản 1.0 — bản trình duyệt](../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md): phạm vi, công thức, dữ liệu, chuyển thể và quyết định C01–C12, tất cả vẫn PENDING.
2. [Bản thảo tiếng Việt phục vụ GVHD](SUPERVISOR_REPORT_V1_DRAFT.md): phương pháp, thiết kế, kiểm chứng, kết quả, giới hạn và 16 câu hỏi có căn cứ.
3. Các bảng B01–B10 và hình F01–F09 dưới đây: số liệu chính xác trong CSV/JSON; số trong prose có thể làm tròn.
4. [Kiểm chứng gói báo cáo](../results/report_package_v1/verification/FINAL_REPORT_PACKAGE_VERIFICATION.json) và [kiểm chứng khoa học trước đó](../results/scientific_review/verification/FINAL_SCIENTIFIC_VERIFICATION.json): hai lượt bằng chứng riêng, không phải quyết định nghiệm thu.

## 2. Phạm vi và quy ước đọc bảng

Hai kịch bản đều có 144 chuyến, nhu cầu trong tám kỳ và horizon 12 kỳ ×60 phút.
Kỳ bắt đầu từ 0; suy giảm j=2,3; phục hồi năng lực từ phút240. Các nhóm có
K=(5,5,5,4,4), sector23 bình thường/12 suy giảm. E1 có D=(4,4,4,3,3),
E2 có D=(5,5,5,2,1). Cost_ctl dùng cohort cố định113(E1)/112(E2),
Cost_all dùng144. AF đếm chuyến có delay>0, không phải số chuyến hoàn tất.

Tên ngắn trong hình: E-MIT là `EMIT_HUANG_THREE_STAGE_RESTRICTED`, Rate là
`RATE_HUANG_INTEGERIZED`, Need* là `NEED_SECTOR_SHARE_TSN_STAR`. Need literal
chỉ là chẩn đoán riêng trong hồ sơ gốc, không đưa vào ba phương pháp chính.
Rate/Need* trùng kế hoạch ở E1; E2 khác nhau. Không tính sự trùng đó thành hai
bằng chứng độc lập về cơ chế.

Cost mang **paper_cost_units**, một proxy kinh tế theo các giả định đang chờ
nghiệm thu; không tự đổi thành VND hoặc giá hiện hành. TD và delay dùng phút.
L là tổng bình phương thay đổi quota gồm bước phục hồi đầu tiên, theo cách
diễn giải Eq.(12) hiện hành. J=Cost_ctl+beta×L tại alpha=1 là điểm hỗn hợp,
không phải tiền. Chỉ so J khi cùng scenario, bộ giá, cohort và beta.

Các bảng đều mang nhãn **EXPLORATORY_NOT_FINAL** ở từng dòng và có:
`source_file`, `source_sha256`, `source_pointer`, `units`, `calculation`.
Pointer là RFC6901 vào JSON gốc hoặc FILE_BYTES khi nguồn là toàn tệp.
Đơn vị được lưu theo từng trường; `null` không phải0, đặc biệt n/q khi q=0.
CSV mã UTF-8; JSON giữ đầy đủ số. Không thay dấu thập phân hoặc làm tròn
trước khi tổng hợp.

[Từ điển dữ liệu](../results/report_package_v1/DATA_DICTIONARY_EXPLORATORY.json)
ghi metadata từng bảng; [JSON gói báo cáo](../results/report_package_v1/REPORT_DATA_EXPLORATORY.json)
giữ sáu trường hợp chính,24 điểm nhạy,43 nguồn cùng SHA256.

## 3. Bảng kết quả B01–B10

Mỗi hàng trong danh mục sau áp dụng nhãn EXPLORATORY_NOT_FINAL. Nguồn chính
S = [SCIENTIFIC_RESULTS_EXPLORATORY.json](../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json);
A = [AUDIT_RESULTS_EXPLORATORY.json](../results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json);
V = [FINAL_SCIENTIFIC_VERIFICATION.json](../results/scientific_review/verification/FINAL_SCIENTIFIC_VERIFICATION.json).
Tệp CSV có hash và pointer cụ thể cho từng dòng, không chỉ tên nguồn chung.

| ID / CSV | Số dòng | Nguồn, đơn vị và cách tính |
| --- | ---: | --- |
| B01 [So sánh chính](../results/report_package_v1/COMPARISON_EXPLORATORY.csv) | 6 | S.primary, alpha=beta=1; Cost_ctl/all, TD/AF, L/J; mean=TD/N, max đúng scope. Cùng giá trong mỗi scenario. |
| B02 [Quota, actual admitted, backlog](../results/report_package_v1/GROUP_PERIODS_EXPLORATORY.csv) | 360 | S.primary.group_periods; quota và n: chuyến/kỳ; backlog: chuyến cuối kỳ. Copy kết quả Eq8, B_end=B_begin+D−n; biên thời gian=60j,60(j+1). |
| B03 [Gánh nặng từng nhóm](../results/report_package_v1/FAIRNESS_GROUPS_EXPLORATORY.csv) | 30 | S.primary.group_metrics và group-period summaries; Cost/TD/AF/mean/max đúng scope; backlog cuối kỳ; phút quota0; n/q hoặc null. |
| B04 [Phân tán giữa nhóm](../results/report_package_v1/FAIRNESS_SUMMARY_EXPLORATORY.csv) | 6 | Từ B03: range=max(mean_g)−min(mean_g), ratio=max/min nếu min>0; trung bình sector=ΣTD_g/ΣN_g. Phút quota0 cộng nhóm là group-minute, không phải thời gian lịch. Chỉ mô tả, chưa là tiêu chuẩn công bằng. |
| B05 [Hai định nghĩa hồi phục sector](../results/report_package_v1/RECOVERY_SECTOR_EXPLORATORY.csv) | 6 | S.primary.sector_recovery; first-zero và sustained-excess; phút từ gốc/khôi phục240 được tách cột, last admission riêng. Độ phân giải cuối kỳ60phút; không gán trực tiếp Eq4. |
| B06 [Hồi phục theo nhóm](../results/report_package_v1/RECOVERY_GROUP_EXPLORATORY.csv) | 30 | S.primary.group_recovery; cùng định nghĩa B05, kiểm tra từng nhóm; backlog0 có thể có trước các yêu cầu tương lai. |
| B07 [Cost–L và nhạy beta](../results/report_package_v1/BETA_COST_L_EXPLORATORY.csv) | 24 | A.sensitivity tại beta0/1/100/1000; Cost_ctl/all, L,J và tổng quota pha1. Đối chứng giữ lịch, chỉ tính lại J; không gọi là tối ưu theo beta. |
| B08 [Sử dụng quota/năng lực](../results/report_package_v1/UTILIZATION_EXPLORATORY.csv) | 18 | A.capacity_windows; tổng q,n,C trên full/degraded/recovery; q/C,n/q,n/C, unused=q−n, unallocated=C−q. Không lấy trung bình tỷ lệ các nhóm. |
| B09 [Bằng chứng kiểm chứng khoa học](../results/report_package_v1/VERIFICATION_SUMMARY_EXPLORATORY.csv) | 10 | V:223tests,185 tệp bảo toàn ở lượt khoa học,14 data outputs tái lập,8 figure files,1146 và100180 kiểm tra oracle,0 failures,48 ca phương pháp/giá; hai dòng trạng thái validator không suy diễn thành số0. |
| B10 [Danh mục nguồn và phiên bản](../results/report_package_v1/SOURCE_CATALOG_EXPLORATORY.csv) | 43 | SHA256 byte gốc; ghi vai trò và thứ tự phiên bản. V1/R1–R6 giữ làm lịch sử, không dùng thay bảng chi phí E1 V2. |

## 4. Hình F01–F09

Mỗi hình có nhãn **EXPLORATORY_NOT_FINAL**, nguồn/SHA256, đơn vị và công thức
hoặc cách lấy số. PNG2400×1800 để chèn báo cáo; SVG là bản vector với font
đóng gói. Giữ nguyên cảnh báo và chú thích khi trích dẫn.

| ID / hình PNG | SVG | Nguồn, đơn vị, cách tính và điều kiện đọc |
| --- | --- | --- |
| [F01 Cost_ctl, Cost_all, TD_all](../results/report_package_v1/figures/F01_COST_TD_COMPARISON.png) | [SVG](../results/report_package_v1/figures/F01_COST_TD_COMPARISON.svg) | B01/S.primary.metrics; ba phương pháp, hai scenario, alpha=beta1. Cost:proxy units; TD:phút trên144. Cột so trong cùng scenario, không kết luận ưu thế tổng quát. |
| [F02 E1 E-MIT](../results/report_package_v1/figures/F02_E1_EMIT_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F02_E1_EMIT_GROUP_DYNAMICS.svg) | B02/S.primary.group_periods; q,n,backlog theo5nhóm×12kỳ; đơn vị chuyến/kỳ hoặc chuyến cuối kỳ. |
| [F03 E1 Rate](../results/report_package_v1/figures/F03_E1_RATE_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F03_E1_RATE_GROUP_DYNAMICS.svg) | Cùng nguồn/cách tính F02, lọc Rate; n có thể nhỏ hơn q vì request đến sau slot đã qua. |
| [F04 E1 Need*](../results/report_package_v1/figures/F04_E1_NEEDSTAR_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F04_E1_NEEDSTAR_GROUP_DYNAMICS.svg) | Cùng nguồn/cách tính F02, lọc Need* TSN; kế hoạch trùng Rate trong E1. |
| [F05 E2 E-MIT](../results/report_package_v1/figures/F05_E2_EMIT_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F05_E2_EMIT_GROUP_DYNAMICS.svg) | Cùng nguồn/cách tính F02 với E2; G4/G5 q=0 trong120phút suy giảm. Đây là gánh nặng cần công bố, chưa được đánh giá là công bằng. |
| [F06 E2 Rate](../results/report_package_v1/figures/F06_E2_RATE_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F06_E2_RATE_GROUP_DYNAMICS.svg) | Cùng nguồn/cách tính F02; phân biệt quota được cấp và tiếp nhận thực. |
| [F07 E2 Need*](../results/report_package_v1/figures/F07_E2_NEEDSTAR_GROUP_DYNAMICS.png) | [SVG](../results/report_package_v1/figures/F07_E2_NEEDSTAR_GROUP_DYNAMICS.svg) | Cùng nguồn/cách tính F02; Need* sector-share là chuyển thể TSN, không gán nguyên văn Huang. |
| [F08 Các điểm Cost_ctl–L](../results/report_package_v1/figures/F08_COST_L_BETA_POINTS.png) | [SVG](../results/report_package_v1/figures/F08_COST_L_BETA_POINTS.svg) | B07/A.sensitivity;4beta có sẵn. Cost:proxy units; L:quota². Các điểm lấy mẫu, không phải đường biên Pareto hay chứng minh tối ưu toàn cục. |
| [F09 Nhạy beta của Cost_ctl,L,J](../results/report_package_v1/figures/F09_BETA_RESPONSE.png) | [SVG](../results/report_package_v1/figures/F09_BETA_RESPONSE.svg) | B07/A.sensitivity; alpha1, beta0/1/100/1000; J=Cost_ctl+betaL. J là điểm hỗn hợp; đối chứng chỉ định giá lại. Không so J giữa các beta để kết luận phương pháp tốt hơn. |

## 5. Bằng chứng kỹ thuật của lượt báo cáo

- **233/233 tests PASS**: giữ223 kiểm thử cũ, thêm10 kiểm thử lớp báo cáo.
  [Log đầy đủ](../results/report_package_v1/verification/final_tests.log).
- Validator E1 **25/25**, E2 frozen validation PASS; giữ cảnh báo timing E1
  PROVISIONAL. [Log E1](../results/report_package_v1/verification/static_validation.log),
  [log E2](../results/report_package_v1/verification/E2_input_validation.log).
- **243/243 SHA256 tệp trước lượt này không đổi**, gồm code/data/kết quả/hồ sơ
  cũ. [Manifest](../results/report_package_v1/verification/PRE_REPORT_MANIFEST.json)
  và [snapshot đúng243tệp](../results/report_package_v1/verification/PRE_REPORT_SNAPSHOT.zip).
- **12/12 tệp dữ liệu** giống byte qua hai lần xuất và bản sao sạch; toàn bộ233
  tests cũng PASS trong bản sao. [Bằng chứng tái lập](../results/report_package_v1/verification/REPRODUCIBILITY_REPORT_PACKAGE.json).
- **18/18 tệp hình** (9PNG+9SVG) giống byte qua hai lần dựng.
  [Kiểm tra hình](../results/report_package_v1/verification/FIGURE_VERIFICATION.json).
- Kiểm tra độc lập hai bản thảo với PDF/JSON: không phát hiện sai lệch khoa học
  đáng kể; đã sửa hai liên kết và bổ sung tên đại lượng trong chú thích hình.
  Kiểm thử/hash không cấp phê duyệt nghiên cứu.

Lệnh tái tạo lớp báo cáo, thực hiện trong TSN_SIM:

```powershell
python -B -m tsn_sim.report_package_v1 --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B results/report_package_v1/verification/reproduce_report_package_v1.py
& 'C:/Users/Tung Nguyen/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B scripts/plot_report_package_v1.py
```

Không chạy các writer kết quả cũ để tái tạo lớp trình bày. Kiểm tra lại hash
trước/sau; lỗi nguồn hoặc hash drift làm builder dừng thay vì tự sửa dữ liệu.

## 6. Những quyết định cần nghiệm thu

C01–C12 trong hợp đồng vẫn để trống chữ ký/ngày. Người nghiên cứu cần quyết
định ít nhất các nhóm vấn đề sau:

- Mô hình TSN trừu tượng; timing tổng hợp E1 PROVISIONAL/E2; phân bổ128A320/
  16ATR72 và ID;150/30 hành khách; chi phí hourly và ánh xạ hạng kinh tế.
- Cohort113/112 là chuyển thể cố định TSN, không đồng nhất F_ctl động của paper.
- Proxy DP pha1, tổng quota cố định, tied optima E1 và quy tắc tie; ba pha chỉ
  tìm trong miền restricted, chưa có bảo đảm tối ưu toàn cục của J.
- Need* sector-share, Need literal diagnostic, quota nguyên/Hamilton/tie và
  giới hạn so sánh công bằng; Eq5 MIT khác Eq8 slot spacing.
- L có bước phục hồi; chữ ký/phạm vi Cost/J; hai recovery cuối kỳ; việc để
  G4/G5 quota0 và max-delay134/88 ở E2 có được chấp nhận về tiêu chí nghiên cứu.
- Phạm vi câu kết luận được phát hành và cách giữ nhãn trạng thái. Không tự
  bổ sung fairness constraint hoặc suy ra độ phù hợp khai thác thực tế.

Các slot trống có thể là hệ quả của request chưa sẵn sàng khi slot đi qua;
điều đó chưa chứng minh một chính sách đối chứng phù hợp cho mọi mục tiêu.
Kết quả chi phí thấp hơn đi cùng chậm cục bộ lớn hơn trong cấu hình này cần
được trình bày như đánh đổi, không như chứng minh phương pháp tốt hơn.

## 7. Tài liệu có thể đưa vào chuyên đề sau quyết định phù hợp

| Thành phần | Cách sử dụng sau khi được duyệt |
| --- | --- |
| Hợp đồng v1.0 | Phụ lục giả định và phạm vi; người nghiên cứu điền từng quyết định, không thay chữ ký bằng kết quả tests. |
| Bản thảo GVHD | Nền cho chương phương pháp/thiết kế/kiểm chứng/kết quả/giới hạn và phần chuẩn bị vấn đáp. |
| B01,B03–B08 và F01–F09 | Chương kết quả và phân tích đánh đổi; giữ source, đơn vị, scope, nhãn và các hạn chế kèm hình. |
| B02 và JSON gốc | Phụ lục truy vết từng nhóm/kỳ và kiểm toán quota–actual–backlog. |
| B09/B10, manifest, oracle, log tái lập | Phụ lục kiểm chứng phần mềm và provenance; phân biệt223 của lượt khoa học với233 của lượt báo cáo. |

Việc chấp thuận một số giả định không tự biến dữ liệu tổng hợp thành dữ liệu
thực tế. Chỉ thay trạng thái phát hành hoặc câu kết luận theo quyết định có
ghi phạm vi; giữ nguyên nguồn đóng băng để kiểm chứng lại. Chưa khóa kết quả
nghiên cứu chính thức trong lượt này.
