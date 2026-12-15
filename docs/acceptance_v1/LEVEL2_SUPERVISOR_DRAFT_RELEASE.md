# Báo cáo thăm dò TSN_SIM — bản DRAFT dùng trao đổi GVHD

**DRAFT_FOR_SUPERVISOR_DISCUSSION — EXPLORATORY_NOT_FINAL. C12 cho phép trao đổi GVHD dưới dạng thăm dò; chưa phê duyệt phát hành kết luận nghiên cứu chính thức. Không tạo chữ ký/ngày ký hoặc xác nhận GVHD.**

Bản thảo này trình bày mô hình phân bổ luồng tổng hợp tại một mốc tiếp nhận trừu tượng, cách chuyển thể thuật toán E-MIT ba pha của Huang và cộng sự (2019), cùng bằng chứng kiểm chứng đã lưu của hai kịch bản E1–E2. Các bảng cho phép giải thích cơ chế phân bổ, chậm chuyến, sử dụng quota và hồi phục trong những cấu hình xác định. Chúng chưa đủ để kết luận ưu thế tổng quát của phương pháp, mức công bằng chấp nhận được, nghiệm tối ưu toàn cục của hàm mục tiêu gốc hoặc tính phù hợp khai thác tại Tân Sơn Nhất.

Nguồn quyết định hiện hành là [RESEARCHER_DECISION_RECORD_V1.md](RESEARCHER_DECISION_RECORD_V1.md), ghi nhận xác nhận do người nghiên cứu truyền đạt trong yêu cầu mới. C01 xác nhận nguyên tắc mô hình phân khu tổng hợp tham chiếu TSN ARR,không tái hiện hoạt động khai thác thực tế. C03/C05/C06/C09/C10/C11 đã được **người nghiên cứu chấp nhận có điều kiện**,giữ toàn bộ giới hạn của ma trận đã viện dẫn. Đây là quyết định của người nghiên cứu,không suy từ kiểm thử hoặc đề xuất Codex.

C02/C04/C07/C08 còn chờ quyết định cuối; [giải trình bổ sung](C02_C04_C07_C08_RATIONALE_ADDENDUM.md) đã hoàn thiện để xem xét,không tự biến thành APPROVED. C12 đã cho phép chuẩn bị và sử dụng **DRAFT thăm dò để trao đổi GVHD ngay trong phạm vi đó**; không đòi xác nhận lại quyền này. Quyền công bố kết luận nghiên cứu chính thức vẫn chưa được cấp. [Trạng thái cấp1 mới](LEVEL1_ACCEPTANCE_UPDATED.md) và [những việc còn chờ](REMAINING_SIGNOFF_ACTIONS.md) thay lớp trạng thái cũ cho phạm vi quyết định mới; các tài liệu cũ được giữ nguyên lịch sử.

## 1. Câu hỏi nghiên cứu và phương pháp tiếp cận

Nghiên cứu thăm dò xem xét cách một thuật toán phân bổ quota có sử dụng thông tin thời điểm yêu cầu và chi phí chậm chuyến phân phối nguồn lực giữa năm nhóm luồng khi năng lực sector giảm tạm thời. Câu hỏi được đặt trong cùng một mô hình xếp lịch xác định: với cùng yêu cầu chuyến bay, giới hạn nhóm, thời gian đánh giá, bảng chi phí và phạm vi tính mục tiêu, các quy tắc phân bổ tạo ra những khác biệt nào về chi phí, tổng chậm, biến động quota, gánh nặng từng nhóm và tiến trình hồi phục?

Cách tiếp cận gồm ba lớp. Lớp thứ nhất mô tả công thức và các lựa chọn chuyển thể để người đọc biết bài toán thực sự được giải. Lớp thứ hai kiểm chứng việc triển khai bằng kiểm thử, đối chiếu đầu ra đóng băng, truy vết từng slot và oracle độc lập dùng số hữu tỉ. Lớp thứ ba diễn giải những kết quả đã có trong E1–E2 và các ca nhạy đã khai báo, đồng thời nêu điều kiện giới hạn của kết luận. Đúng về số học và phần mềm là điều kiện để sử dụng bảng kết quả; điều đó chưa thay thế đánh giá tính đại diện của dữ liệu, ý nghĩa kinh tế hoặc tính phù hợp của đối chứng.

Nguồn phương pháp là Huang và cộng sự, *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management* (2019), DOI [10.1155/2019/6059608](https://doi.org/10.1155/2019/6059608), bản PDF đóng gói tại [references/Huang_et_al_2019.pdf](../../references/Huang_et_al_2019.pdf). Phần đối chiếu chính gồm Eqs. (5)–(14), Mục 4.1–4.3, Algorithms 1/2, Figures 4–7, Table 3 và hai đối chứng tại Mục 6.2, trang in 9. TSN_SIM sử dụng cấu hình tổng hợp riêng; không tái tạo bộ traffic, thí nghiệm ILP hoặc môi trường khai thác của bài báo.

## 2. Mô hình và thiết kế hai kịch bản

### 2.1. Cấu trúc chung

Mỗi kịch bản có 144 yêu cầu, năm nhóm G1–G5 và 12 kỳ đánh giá dài 60 phút, tức cửa sổ [0,720). Nhu cầu mới chỉ xuất hiện trong tám kỳ đầu, đến phút 480. Năng lực sector bình thường là 23 suất/kỳ, giảm còn 12 tại hai kỳ có chỉ số từ 0 là 2 và 3, tức [120,240), rồi phục hồi từ phút 240. Giới hạn bình thường của các nhóm là K=(5,5,5,4,4). G4/G5 có giới hạn cố định 4+4, ngân sách chung 8 và không vay chéo. Với hai giới hạn riêng bằng 4, điều kiện tổng không quá 8 không tạo một cơ chế borrowing động.

Những con số này là giả định mô phỏng đã khai báo, không phải công bố năng lực ATS hoặc lưu lượng thực. Tên TSN_ARR và các tham chiếu bối cảnh không biến mốc tiếp nhận trong mô hình thành một điểm kiểm soát, đường bay hoặc quy trình khai thác vật lý.

| Thành phần | E1 balanced V2 | E2 nhu cầu lệch |
| --- | --- | --- |
| Nhu cầu G1–G5 mỗi kỳ có nhu cầu | (4,4,4,3,3) | (5,5,5,2,1) |
| Tổng số chuyến theo nhóm | (32,32,32,24,24) | (40,40,40,16,8) |
| Tổng yêu cầu | 144 | 144 |
| Số proxy A320/ATR72 | 128/16 | 128/16 |
| Số ATR72 theo G1–G5 | (4,3,3,3,3) | (5,4,4,2,1) |
| Cohort cố định dùng cho Cost_ctl | 113 ID | 112 ID |
| Năng lực, giới hạn, horizon | Cùng cấu trúc chung | Cùng cấu trúc chung |

Nguồn: [contract V2](../../config/research_contract_v2_BALANCED_REVIEW.json), [đặc tả E2](../../config/E2_SKEW_EXPLORATORY.json), [báo cáo E2](../E2_RESEARCH_REPORT.md), và các trường `primary[].metrics`, `stage1_by_scenario` trong [JSON scientific](../../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json).

### 2.2. Thời điểm yêu cầu và ý nghĩa của E1–E2

Các yêu cầu được bố trí theo công thức midpoint có độ lệch nhóm:

`a_f = 60*j + (r+0.5)*60/D_g + offset_g`,

với j=0..7, r=0..D_g−1 và offset của G1–G5 bằng (−2,−1,0,1,2) phút. E1 giữ nguyên tệp thời điểm yêu cầu đã khóa; E2 có ID và dữ liệu riêng, được dựng và đóng băng theo đặc tả E2 trước tối ưu. Tệp E1 gốc vẫn mang nhãn PROVISIONAL theo lịch sử khóa dữ liệu; lớp contract V2 ghi nhận quyết định dùng lịch đó cho fixture. Cả hai vẫn là traffic tổng hợp xác định, chưa có kiểm định tính đại diện cho nhiều ngày khai thác.

E1 cung cấp một cấu hình nhu cầu tương đối cân đối, trong đó Rate và Need* TSN sau làm tròn tạo cùng quota. E2 làm lệch nhu cầu để quan sát sự khác biệt giữa hai heuristic. Tuy nhiên E1 và E2 đồng thời khác số chuyến theo nhóm, vị trí request, phân bổ type theo ID và cohort. Vì vậy chúng không phải một thí nghiệm nhân quả chỉ thay duy nhất độ lệch nhu cầu; không được gán mọi chênh lệch Cost hoặc J giữa E1 và E2 cho yếu tố đó.

### 2.3. Proxy kinh tế và phạm vi chi phí

Chi phí chậm của từng chuyến được tính theo Eqs. (9)–(11), gồm thành phần tàu bay và hành khách. A320 dùng proxy kinh tế M của Table 3, với 2916 đơn vị/giờ cho tàu bay và 150 hành khách thường, mỗi người 50 đơn vị/giờ; tổng là 10416 đơn vị/giờ. ATR72 dùng proxy kinh tế L với 208 đơn vị/giờ và 30 hành khách, tổng 1708 đơn vị/giờ. Chi phí chuyến bằng hệ số giờ nhân delay tính bằng phút rồi chia 60.

Đây là ánh xạ kinh tế giả định. Nhãn M/L trong phép tính chi phí không phải quyết định phân loại wake; không suy ra tiêu chuẩn phân cách từ các hệ số này. Đơn vị được giữ là paper cost units, chưa quy đổi sang VND/USD. Số khách 150/30, tỷ trọng 128/16 và vị trí type theo từng ID phải có lý do nghiên cứu và được trình bày cùng độ nhạy.

Mọi chuyến đều được xếp lịch trước khi lọc tập tính Cost_ctl. Cohort được đóng băng từ lịch all-normal của chính kịch bản: lấy các chuyến có request từ phút 120 trở đi, hoặc còn carry-in tại phút 120 theo lịch tham chiếu. E1 có 113 ID, E2 có 112 ID; danh sách không thay đổi theo phương pháp hoặc kế hoạch tối ưu. Cost_ctl dùng trong mục tiêu; Cost_all của đủ 144 chuyến là chỉ tiêu bổ sung. Cohort cố định giúp giữ cùng phạm vi so sánh trong mỗi kịch bản nhưng chưa được chứng minh trùng tập F_ctl động theo T_fc/T_rec của Huang.

Nguồn: các trường `aircraft_proxy`, `control_cohort` trong hai contract; `cost_attributes[]`, `cost_components[]` và `primary_groups[]` của JSON scientific. Không dùng sensitivity V1 có cách đặt type cũ thay kết quả E1 balanced V2.

## 3. Các phương pháp và hàm mục tiêu

### 3.1. Scheduler dùng chung

Trong kỳ j, quota q>0 tạo q slot tại `60*j+k*60/q`, k=0..q−1, theo Eq. (8) chính xác. Scheduler sắp xếp chuyến theo (request, flight_id), nhận chuyến ở slot đầu tiên còn dùng được thỏa s_f≥a_f, và chuyển các chuyến chưa được nhận sang kỳ tiếp. Quota 0 tạo không slot. Khoảng thời gian đóng trái, mở phải bảo đảm slot ở đúng biên phải thuộc kỳ sau.

Slot đã qua mà chưa có chuyến sẵn sàng bị hết hạn; không được dời tới request kế tiếp, chuyển sang kỳ sau hoặc chuyển qua nhóm. Do đó cần phân biệt quota được cấp, slot thực sự được dùng và năng lực sector. Tính hợp lệ yêu cầu admission không vượt quota, quota không vượt giới hạn nhóm, tổng quota không vượt sector và số chuyến được bảo toàn.

Delay trong nghiên cứu là `s_f−a_f` tại một abstract research gate. Mô hình không dựng CTOT/ETOT, thời gian bay đến gate, quỹ đạo hoặc phân cách liên tục qua ranh giới kỳ. Kết quả scheduler không phải bằng chứng an toàn hoặc lịch điều tiết sẵn sàng triển khai.

### 3.2. E-MIT ba pha trong miền restricted

Pha 1 gộp hai kỳ suy giảm thành một cửa sổ [120,240), tổng nguồn lực SC=24. Với tổng A_i cấp cho nhóm i, lưới slot trong cửa sổ đó có bước 120/A_i; ngoài cửa sổ dùng lưới bình thường 60/K_i. Giá trị v_i(A_i) là Cost_ctl của lịch proxy này. Với A_i=0, nhóm không có slot suy giảm nhưng được phục vụ khi phục hồi, nên v_i(0) là chi phí recovery-only có thật; không đặt bằng 0. Bài toán pha 1 tối thiểu hóa tổng v_i(A_i), với 0≤A_i≤2K_i và tổng A_i=24. Pha này không có thành phần L.

Pha 2 tạo các cặp quota nguyên bị chặn có tổng bằng A_i. Với đúng hai kỳ suy giảm, một separator k tương ứng cặp (k,A_i−k), nên cách liệt kê bị chặn tương đương tập ứng viên hai phần đang xét. Sự tương đương này chưa mở rộng tự động sang T_imb>2, nơi bộ distinct-separator của paper và toàn bộ weak compositions có thể khác nhau.

Pha 3 chọn tổ hợp quota giữa các nhóm, thỏa tổng 12 mỗi kỳ và các giới hạn, để tối thiểu hóa J trong khi giữ nguyên tổng pha 1 đã chọn. Ca chính đặt alpha=beta=1:

`J = Cost_ctl + L`,

`L = Σ_g[(q[g,3]−q[g,2])² + (K_g−q[g,3])²]`.

Các chỉ số 2,3,4 ở đây đếm từ 0; q[g,4]=K_g ở kỳ phục hồi đầu. TSN chọn cách diễn giải Eq. (12) gồm bước cuối suy giảm sang phục hồi, không gồm bước từ bình thường đi vào suy giảm. Bất nhất với Load0 của Table7 được công bố ở Mục8 dưới đây; không coi đây là quy ước biên nhất quán ở mọi phần paper. L đo biến động quota theo thời gian; không phải mức công bằng giữa nhóm hay thời gian dọn backlog. J kết hợp hai thang đo khác nhau và không được gọi là một số tiền.

Oracle đã xác nhận E1 có hai tổng pha 1 cùng chi phí nhỏ nhất: (6,5,6,4,3) và (6,6,5,4,3). Engine giữ đại diện lexicographic (6,5,6,4,3); pha 3 không xét lại đại diện còn lại. E2 có tổng proxy nhỏ nhất duy nhất là (8,8,8,0,0). Chi phí proxy pha 1 lần lượt là 399051.5667 và 550118.3333, khác Cost_ctl của kế hoạch từng kỳ cuối cùng. Sự khác biệt này là hệ quả của hai lưới slot, không phải một sai số cần ép bằng nhau.

Do pha 1 tối ưu proxy, bỏ L và khóa tổng trước khi pha 3 chọn kế hoạch, kết quả chỉ là tối ưu có điều kiện trong miền restricted đã công bố. Hồ sơ có counterexample TEST_ONLY cho thấy một kế hoạch khả thi bị loại bởi tổng pha 1 có thể có J thấp hơn. Ví dụ đó bác bỏ bảo đảm toàn cục tổng quát; nó không phải một kết quả TSN hoặc một optimizer mới cho E1–E2.

Nguồn: `stage1_by_scenario`, `stage1_costs[]` của JSON scientific; `scenarios.*.enumeration` trong [phase1_oracle.json](../../results/scientific_review/verification/phase1_oracle.json); [HUANG_STEP02_DISCREPANCIES.md](../HUANG_STEP02_DISCREPANCIES.md), mục 5–6.

### 3.3. Hai đối chứng chính và chẩn đoán Need literal

Ba phương pháp so sánh chính của bản thảo là:

| Tên báo cáo | Quy tắc | Quota mỗi kỳ suy giảm |
| --- | --- | --- |
| E-MIT restricted | Ba pha, giữ tổng pha 1 và tối ưu J có điều kiện | E1: (1,3,4,3,1) rồi (5,2,2,1,2); E2: (5,3,4,0,0) rồi (3,5,4,0,0) |
| Rate integerized | Raw quota=(12/23)K_i, làm tròn Hamilton | E1 và E2: (3,3,2,2,2) |
| Need* TSN | Raw quota=12×tỷ trọng new demand của nhóm, Hamilton | E1: (3,3,2,2,2); E2: (4,3,3,1,1) |

Hamilton lấy phần nguyên trước, cấp phần còn lại theo phần dư giảm dần, với tie theo tên nhóm tăng dần và giữ các giới hạn. Đây là quy tắc số nguyên hóa TSN được công bố; paper không chỉ rõ đầy đủ Hamilton/tie. Need* dùng nhu cầu mới trong kỳ, không tự cộng backlog.

Công thức Need in tại Mục 6.2 của paper là tỷ trọng nhu cầu nhân K_i, khác Need* dùng tỷ trọng nhân C_reduced. Bản literal half-up được giữ riêng để chẩn đoán cách hiểu công thức: E1 ra (1,1,1,1,1), E2 ra (1,1,1,0,0), tương ứng chỉ cấp 10/24 và 6/24 suất trong hai kỳ. Không gộp literal vào bộ so sánh chính như một baseline đã khớp năng lực, cũng không dùng kết quả chi phí lớn của nó làm bằng chứng ưu thế.

E1 Rate và Need* cho cùng kế hoạch và cùng lịch; đó là sự trùng kết quả cần báo thẳng, không phải hai bằng chứng đối chứng độc lập. Trong E2 hai heuristic tạo kế hoạch khác nhau, nhưng độ nhạy tie vẫn đáng kể. Hồ sơ E2 ghi nhận đổi tie Need* có thể thay quota thành (3,3,3,2,1) và Cost_ctl thành 778827.47; không được coi lựa chọn tie là chi tiết không ảnh hưởng nghiên cứu.

Nguồn: `baseline_consistency[]`, `baseline_plan_identity` trong [JSON audit](../../results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json); [STEP03_METHOD_DECISIONS.md](../STEP03_METHOD_DECISIONS.md); mục 5 của [E2_RESEARCH_REPORT.md](../E2_RESEARCH_REPORT.md).

## 4. Quy trình mô phỏng và quy trình dùng bằng chứng

Quy trình mô phỏng được giữ nhất quán trong từng kịch bản. Trước hết, dữ liệu xác định ID, nhóm, request, giới hạn, chi phí và cohort; lịch all-normal của cùng tập request làm tham chiếu. Sau đó từng phương pháp tạo quota, quota được kiểm tra tính khả thi, và scheduler dùng chung xếp lịch đủ 144 chuyến. Cuối cùng lớp chỉ tiêu tính Cost_ctl/Cost_all, TD/AF, L/J, quota/admission/backlog theo kỳ, các chỉ tiêu nhóm và hai cách đo hồi phục. Nếu chưa hoàn tất tại phút 720, Cost/TD đầy đủ và J phải để null, đồng thời báo ID/số chuyến unfinished; không thay bằng 0 hoặc che censor bằng lọc cohort.

Lượt đóng gói báo cáo sử dụng các JSON/CSV đã lưu của các lượt scientific/audit. Những nội dung diễn giải, bảng và hình của báo cáo phải truy được về đúng scenario, method, beta, cost case và scope. Không có nhu cầu chạy một mô phỏng mới, thay scheduler, sửa đối chứng hoặc tìm kế hoạch khác để viết bản thảo này. Kết quả E1 gốc, E2 và scientific được bảo toàn để người đọc có thể đối chiếu lịch sử bằng chứng.

Các kiểm tra theo nhóm và theo kỳ có vai trò thiết yếu. Một Cost tổng hợp thấp có thể đi cùng max delay cao ở nhóm ít chuyến; một tỷ lệ sử dụng quota cao có thể do phương pháp cấp ít quota; backlog tổng bằng tham chiếu có thể che một nhóm còn excess. Vì vậy báo cáo không chỉ lấy một bảng sector cuối cùng làm căn cứ diễn giải.

## 5. Chỉ tiêu và cách đọc đúng

| Chỉ tiêu | Định nghĩa và phạm vi diễn giải |
| --- | --- |
| TD | Tổng delay tại gate, tính bằng phút; báo riêng all/ctl |
| AF | Số chuyến có delay>0; không phải số chuyến bị tăng delay do suy giảm |
| Mean delay | TD/N, gồm chuyến delay 0; TD/AF là chỉ tiêu khác |
| Cost_ctl | Cost trên 113 ID E1 hoặc 112 ID E2 đã đóng băng; dùng trong J |
| Cost_all | Cost của đủ 144 chuyến; bổ sung để minh bạch toàn bộ lịch |
| Max delay | Delay lớn nhất trong đúng nhóm và scope |
| Max backlog | Giá trị backlog lớn nhất ở cuối kỳ; không phải peak queue liên tục trong kỳ |
| Zero-quota minutes | Số kỳ quota 0 nhân 60; không phải thời gian chờ thực của một chuyến |
| Quota utilization | Admission/allocated quota; mẫu số 0 trả null |
| First-zero recovery | Biên cuối kỳ đầu sau phục hồi có backlog 0 |
| Sustained-excess recovery | Biên từ đó mọi nhóm liên quan không còn backlog vượt lịch all-normal ở mọi kỳ về sau |

Mean sector phải tính bằng tổng TD chia tổng N, không lấy trung bình đều năm mean của nhóm khi quy mô nhóm khác nhau. Chẳng hạn E2 E-MIT có TD_all=3721 và N_all=144, nên mean_all=25.8403 phút, trong khi G4 có mean riêng 47.75 phút trên 16 chuyến.

Trong hai fixture, AF_all=144 và AF_ctl=113/112 cho các phương án đang xét, kể cả lịch all-normal. Request không khớp lưới slot đã tạo delay dương khi năng lực bình thường. Vì thế AF tuyệt đối không phân biệt ảnh hưởng của cú sốc năng lực ở đây. Lịch all-normal có TD_all=984 ở E1 và 1168 ở E2; không được quy toàn bộ TD suy giảm cho điều tiết, hoặc dùng fixture E0 slot-aligned thay lịch tham chiếu cùng request.

Hai hồi phục đều là quan sát của scheduler ở biên kỳ 60 phút, với thời lượng tính từ phút 240. Không tự đồng nhất chúng với Eq. (4), T_rec vật lý hoặc mốc CTOT. Thời điểm chuyến cuối được nhận được giữ riêng vì không nhất thiết trùng biên backlog được quan sát.

Nguồn: `definitions`, `primary[].metrics`, `primary[].group_metrics`, `primary[].sector_recovery` trong JSON audit và `primary_groups[]` trong JSON scientific.

## 6. Kiểm chứng tính đúng và khả năng tái lập

Bằng chứng scientific đã lưu ghi nhận 223/223 tests PASS, không skip; đây là kết quả của lượt scientific trước khi đóng gói báo cáo, không phải một số kiểm thử mới tự suy ra cho lượt reporting. Cùng lượt đó, validator E1 đạt 25/25, kiểm tra dữ liệu E2 frozen PASS và 185 tệp được bảo vệ giữ nguyên SHA256. Hai lần chạy và bản sao sạch cho 14 JSON/CSV cùng hash. Các số này được trích từ [FINAL_SCIENTIFIC_VERIFICATION.json](../../results/scientific_review/verification/FINAL_SCIENTIFIC_VERIFICATION.json), các trường `tests_total`, `skips`, `E1_validator`, `E2_frozen_validation`, `protected_file_count`, `protected_file_mismatches` và `data_outputs_identical_two_runs_and_clean_copy`.

Oracle pha 1 dùng stdlib, raw CSV và Fraction, không import engine, đã so 102 giá trị proxy exact và xét 6258 vector tổng 24 cho mỗi kịch bản trong 107811 vector bị chặn. Kết quả 1146 checks, không failure, xác nhận đúng min của proxy và ghi cả hai tie E1. Oracle cost cases độc lập ghi 100180 checks, không failure; đối chiếu thuộc tính kinh tế, phân rã chi phí, quota, lịch và chỉ tiêu trong các ca đã khai báo. Phạm vi này xác nhận phép tính đã công bố, không phải kiểm toán global optimum của Eq. (6).

Tracer độc lập tái dựng lưới slot và phân lịch, đối chiếu 2000 slot cùng 1152 lượt nhận trong tám tổ hợp scenario/phương pháp. Tất cả assignment khớp; không có slot trống khi có chuyến ready theo chính sách hiện hành. Trong 848 slot trống toàn horizon, 208 do request tiếp theo đến sau slot và 640 do không còn request. Chỉ có bốn slot trống trong hai kỳ suy giảm; chúng đều thuộc E2/G5 và được phân tích ở mục 7.3.

Những kiểm tra này có ba ý nghĩa khác nhau: test kiểm tra các quy tắc triển khai; oracle kiểm tra số học và miền tìm kiếm đã khai báo; hash và tái lập kiểm tra sự ổn định của artifact. Không lớp nào tự nghiệm thu timing, proxy chi phí, cohort, tiêu chí công bằng hoặc tính khái quát. Trạng thái nguồn vẫn là `PASS_TECHNICAL_SCIENTIFIC_ASSUMPTIONS_PENDING`, và `ready_to_lock_research_conclusions=false`.

Phân biệt ba lớp bằng chứng: lượt scientific ghi223tests/185tệp,14data outputs/8figure files; **B09 chỉ chứa các số lịch sử scientific đó**. Lượt reporting riêng ghi233tests/243tệp,12data outputs/18figure files tại [FINAL_REPORT_PACKAGE_VERIFICATION.json](../../results/report_package_v1/verification/FINAL_REPORT_PACKAGE_VERIFICATION.json). Không gán số của lượt này cho lượt khác.

Lượt nghiệm thu hai cấp **trước bản ghi quyết định này** đã chạy233tests,validator E1/E2 và bảo toàn305tệp, tại [manifest cũ](verification/PRE_ACCEPTANCE_MANIFEST.json) và [kiểm chứng cũ](verification/FINAL_TECHNICAL_VERIFICATION.json). [Artifact consistency](verification/ARTIFACT_CONSISTENCY.json) đã đối chiếu10bảng/533dòng,9hình/1218giá trị,1356phép kiểm số học và6666phép đối chiếu raw-input với schedule đóng băng. Những số tests này là bằng chứng lịch sử,không được trình bày như lượt tests mới.

Lượt ghi nhận quyết định hiện tại chỉ thêm tài liệu và kiểm tra nguồn/trạng thái/số liệu/SHA256, bảo vệ toàn bộ332tệp đã có. [Manifest mới](verification/decision_update_v1/PRE_DECISION_UPDATE_MANIFEST.json) và [kiểm chứng cập nhật](verification/decision_update_v1/FINAL_DECISION_UPDATE_VERIFICATION.json) tách riêng bằng chứng lượt này. Không chạy lại tối ưu hoặc thí nghiệm khoa học chỉ để hoàn tất thủ tục; không thay bất kỳ số liệu đã công bố nào.

## 7. Kết quả và đánh đổi trong hai fixture

### 7.1. Kết quả sector của ba phương pháp chính

**Bảng thăm dò, EXPLORATORY_NOT_FINAL.** Cost làm tròn hai chữ số; TD/mean bằng phút. Cost_ctl dùng cohort của đúng kịch bản. Dữ liệu đầy đủ còn Cost_all, TD_ctl, AF, J và các trường kiểm chứng.

| Kịch bản / phương pháp | Cost_ctl | Cost_all | TD_all, phút | AF_ctl/all | L | J, điểm hỗn hợp | Max delay_all, phút |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| E1 E-MIT restricted | 392955.97 | 424872.93 | 2730.0 | 113/144 | 57 | 393012.97 | 68.0 |
| E1 Rate integerized | 412105.63 | 444022.60 | 2796.0 | 113/144 | 25 | 412130.63 | 67.5 |
| E1 Need* chuyển thể TSN | 412105.63 | 444022.60 | 2796.0 | 113/144 | 25 | 412130.63 | 67.5 |
| E2 E-MIT restricted | 547941.33 | 588347.67 | 3721.0 | 112/144 | 45 | 547986.33 | 134.0 |
| E2 Rate integerized | 893130.93 | 933537.27 | 5890.0 | 112/144 | 25 | 893155.93 | 78.0 |
| E2 Need* chuyển thể TSN | 697428.67 | 737835.00 | 4654.0 | 112/144 | 27 | 697455.67 | 74.0 |

Nguồn số: JSON audit `primary[]` và JSON scientific `primary[]`, với beta=1 và case `REFERENCE_V2_OR_E2`; bảng đóng gói [COMPARISON_EXPLORATORY.csv](../../results/report_package_v1/COMPARISON_EXPLORATORY.csv). Hình F01 trình bày Cost_ctl, Cost_all và TD_all; F08 trình bày cặp Cost_ctl–L. Các giá trị phải được đọc theo từng kịch bản, không so J chéo E1/E2, beta hoặc bộ giá.

Trong E1, kế hoạch E-MIT cho Cost_ctl và TD_all thấp hơn hai heuristic tại cấu hình đang xét, đồng thời L cao hơn và max delay 68 lớn hơn 67.5 của Rate/Need*. Việc tổng chi phí thấp hơn không kéo theo mọi chỉ tiêu hoặc mọi nhóm đều thấp hơn. E1 G3 có mean 12.375 phút ở E-MIT so với 29.625 ở Rate/Need*, nhưng G5 có mean 28 so với 18. Đó là sự thay đổi phân bố gánh nặng dưới mục tiêu chi phí, chưa phải kết luận công bằng hoặc ưu thế tổng quát.

Trong E2, E-MIT tập trung quota suy giảm cho G1–G3, những nhóm có nhu cầu 5 bằng giới hạn bình thường 5. Khi nhu cầu vẫn đến đến phút 480, dư năng lực của mỗi nhóm này ít để giảm backlog. G4/G5 có nhu cầu 2/1 thấp hơn giới hạn 4 nên còn khả năng dọn tồn trong phục hồi. Cấu trúc này giải thích cơ chế của kế hoạch trong fixture; nó không chứng minh mọi lựa chọn cấp 0 cho nhóm ít nhu cầu đều hợp lý.

### 7.2. Quota 0 và gánh nặng của G4/G5 trong E2

Tổng pha 1 E2=(8,8,8,0,0) là nghiệm proxy duy nhất, không phải kết quả của việc quên chi phí hai nhóm cuối. Pha 1 có v_G4(0)=112567.4667 và v_G5(0)=29882.0667. Cho G4 đơn vị aggregate đầu tiên giảm proxy Cost 36883, nhưng lấy một đơn vị ở mức 8 từ G1/G2/G3 làm tăng lần lượt 53104.8/53913.4/53602.4. Vì vậy chuyển một đơn vị G1→G4 tăng proxy 16221.8 trong phép chẩn đoán đã lưu.

Lợi ích mỗi đơn vị không tuyến tính. G5 chỉ có một aggregate slot ở 120 nếu A=1, sớm hơn request đầu ở 152, nên v_G5(1)=v_G5(0). Khi A=2, có slot ở 120/180 và v_G5(2)=16862.0667. Các con số này giải thích objective pha 1; không phải một phép thay kế hoạch hoặc bằng chứng cho mọi trao đổi trong J cuối.

| E2, scope all | E-MIT G4 | Rate G4 | Need* G4 | E-MIT G5 |
| --- | ---: | ---: | ---: | ---: |
| Mean delay | 47.75 | 14 | 25.25 | 26.125 |
| Max delay | 134 | 14 | 74 | 88 |
| Max backlog cuối kỳ | 5 | 1 | 3 | 2 |
| Phút quota 0 trong suy giảm | 120 | 0 | 0 | 120 |

E2 E-MIT G4 có carry-in E2F033 yêu cầu106,nhận240,delay134phút;G5E2F047 yêu cầu152,nhận240,delay88phút. Người nghiên cứu đã chấp nhận C10 **có điều kiện** để giữ và công bố các đánh đổi trong nghiên cứu tổng hợp này,cùng toàn bộ giới hạn cũ. Việc chấp nhận đó không chứng nhận công bằng hoặc mức chờ chấp nhận khai thác. Mô hình vẫn không có minimum service,max wait hoặc ràng buộc công bằng mới;không yêu cầu xác nhận lại C10 đã được truyền đạt.

Nguồn: `stage1_costs[]`, `stage1_exchanges[]` của JSON audit; `primary_groups[]` với E2, scope all; bảng [FAIRNESS_GROUPS_EXPLORATORY.csv](../../results/report_package_v1/FAIRNESS_GROUPS_EXPLORATORY.csv) và [FAIRNESS_SUMMARY_EXPLORATORY.csv](../../results/report_package_v1/FAIRNESS_SUMMARY_EXPLORATORY.csv). Tên bảng fairness là nhóm chỉ tiêu mô tả phân bố gánh nặng; chưa phải một chứng nhận fairness.

### 7.3. Phân biệt thiếu phân bổ và slot đã cấp nhưng trống

Quan hệ `C−admission=(C−allocated quota)+(allocated quota−admission)` tách hai nguyên nhân không sử dụng năng lực. Với ba phương pháp chính, E1 đều cấp và dùng đủ 24 suất trong suy giảm. E2 E-MIT cấp/dùng 24/24, Rate cấp 24 nhưng dùng 21, Need* cấp 24 nhưng dùng 23.

Bốn slot trống suy giảm đều ở G5 E2:

| Phương pháp | Kỳ từ 0 | Slot | Request kế tiếp | Diễn giải |
| --- | ---: | ---: | ---: | --- |
| Rate | 2 | 120 | 152 | Request chưa đến |
| Rate | 2 | 150 | 152 | Request chưa đến |
| Rate | 3 | 210 | 212 | Request chưa đến |
| Need* TSN | 2 | 120 | 152 | Request chưa đến |

Không có chuyến ready tại bốn slot này. Chỉ sớm hơn request hai phút, slot 150 hoặc 210 vẫn hết hạn theo quy tắc hiện hành. Không được suy từ khoảng cách nhỏ đó rằng scheduler phải dời slot; dời slot sẽ là đổi mô hình. Cũng không được bỏ qua sự nhạy timing/grid phase khi diễn giải chênh kết quả. E-MIT khai thác chi tiết request/type/cost offline, trong khi Rate dùng tỷ lệ cap và Need* dùng tỷ trọng nhu cầu mới; dùng chung input không đồng nghĩa các phương pháp sử dụng cùng mức thông tin.

Trong toàn horizon, ba phương pháp chính đều có 254 quota và nhận 144 chuyến, nên tỷ lệ admission/quota toàn kỳ là 56.69%. Nhiều slot cuối trống vì nhu cầu đã dừng. Bản literal có mẫu số quota nhỏ hơn nên tỷ lệ toàn kỳ có thể nhìn cao hơn dù thiếu cấp lớn trong suy giảm; đó không phải bằng chứng hiệu quả hơn. Báo cả cửa sổ suy giảm và toàn horizon giúp tránh kết luận từ một mẫu số thuận lợi.

Nguồn: `capacity_windows[]` của JSON audit; `slot_summary[]`, `slot_traces[]` của JSON scientific; [UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv](../../results/scientific_review/UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv); bảng [UTILIZATION_EXPLORATORY.csv](../../results/report_package_v1/UTILIZATION_EXPLORATORY.csv). F02–F07 dùng để đối chiếu quota, admission và backlog theo nhóm/kỳ của ba phương pháp trong E1/E2.

### 7.4. Hồi phục phụ thuộc cách đo

| Kịch bản / phương pháp | Biên hết excess / độ dài từ 240 | Biên backlog 0 / độ dài từ 240 |
| --- | --- | --- |
| E1 E-MIT restricted | 420 / 180 | 540 / 300 |
| E1 Rate integerized | 480 / 240 | 540 / 300 |
| E1 Need* TSN | 480 / 240 | 540 / 300 |
| E2 E-MIT restricted | 540 / 300 | 540 / 300 |
| E2 Rate integerized | 600 / 360 | 600 / 360 |
| E2 Need* TSN | 540 / 300 | 540 / 300 |

Nếu chỉ báo first-zero, E1 không thấy khác biệt ở bảng này; sustained-excess cho thấy E-MIT trở về mức backlog không vượt all-normal từ 420, Rate/Need* từ 480. Cả hai phép đo đều phải được giữ để tránh chọn định nghĩa theo kết quả thuận lợi.

Ở cấp nhóm, E2 E-MIT G4 hết excess tại biên 360 nhưng backlog 0 tại 540. Backlog còn một chuyến cuối các kỳ 5–7 giống lịch all-normal nên không còn được quy là excess. G5 có backlog 0 tại 300 nhưng vẫn có request về sau; chuyến cuối của nhóm nhận ở 465. “Backlog bằng 0 ở một biên” không có nghĩa toàn bộ nhu cầu tương lai đã được xử lý.

Nguồn: `primary[].sector_recovery`, `primary[].group_recovery` và `primary_groups[]`; bảng [RECOVERY_SECTOR_EXPLORATORY.csv](../../results/report_package_v1/RECOVERY_SECTOR_EXPLORATORY.csv) và [RECOVERY_GROUP_EXPLORATORY.csv](../../results/report_package_v1/RECOVERY_GROUP_EXPLORATORY.csv).

### 7.5. Nhạy beta: đánh đổi Cost–L, không thêm fairness

Các ca beta=0,1,100,1000 giữ alpha=1. Vì pha 1 không chứa beta, tổng aggregate vẫn E1=(6,5,6,4,3), E2=(8,8,8,0,0). Beta chỉ thay việc chọn kế hoạch trong miền đã cố định đó.

| Kịch bản | beta | Cost_ctl | L |
| --- | ---: | ---: | ---: |
| E1 | 0 | 392955.97 | 57 |
| E1 | 1 | 392955.97 | 57 |
| E1 | 100 | 394697.57 | 37 |
| E1 | 1000 | 397600.23 | 27 |
| E2 | 0 | 547941.33 | 45 |
| E2 | 1 | 547941.33 | 45 |
| E2 | 100 | 547941.33 | 45 |
| E2 | 1000 | 550118.33 | 35 |

Tăng beta có thể chấp nhận Cost lớn hơn để giảm biến động quota theo thời gian. E2 beta1000 cho G1–G3 quota (4,4), nhưng G4/G5 vẫn (0,0). Vì thế giảm L không giải quyết zero totals và không chứng minh công bằng giữa nhóm. Baseline không được tối ưu theo beta; kế hoạch được giữ nguyên và chỉ chấm lại J theo đúng beta của ca so sánh.

J chỉ so trong cùng scenario, cohort, bộ giá, beta và chữ ký hàm mục tiêu. Độ lớn J ở beta1000 không thể so với J ở beta1 như một thước đo tiến bộ. Cost/L chưa được chuẩn hóa thành một thang giá trị thực nghiệm chung.

Nguồn: JSON audit `sensitivity[]`, method `EMIT_HUANG_THREE_STAGE_RESTRICTED`; [BETA_COST_L_EXPLORATORY.csv](../../results/report_package_v1/BETA_COST_L_EXPLORATORY.csv). F09 minh họa Cost_ctl, L và J theo beta; J chỉ so trong cùng scenario và cùng beta.

### 7.6. Nhạy cơ cấu kinh tế và vị trí type theo ID

Lượt scientific đã có sáu ca kinh tế cho mỗi kịch bản: reference, aircraft-only, uniform A320 proxy, uniform ATR proxy, Rotate+1 và Rotate+2 trong từng bucket nhóm/kỳ. Đây là shadow economic attributes trên cùng ID/request/cohort/capacity, không phải traffic scenario mới, không phải một đội tàu bay vật lý mới và không phải thay dữ liệu thiếu bằng 0. Các ca uniform thay thang đo chi phí; aircraft-only chủ ý bỏ thành phần hành khách đã biết.

E1 cho thấy cùng tổng 128/16 và cùng số proxy trong từng bucket chưa quyết định duy nhất kết quả. Reference có TD_all=2730, L=57; Rotate+1 có TD_all=2724, L=53; Rotate+2 có TD_all=2760, L=63. Ở Rotate+2, J thấp hơn kế hoạch reference đã được định giá lại bằng đúng giá Rotate+2 một lượng 1171.87, dù TD tăng 30 phút. Mục tiêu chi phí có trọng số có thể chấp nhận tổng chậm lớn hơn khi gánh nặng chuyển sang các chuyến có hệ số rẻ hơn. Không được so Cost/J của hai bộ giá trực tiếp rồi gọi phần giảm là chất lượng lịch.

Rotations giữ ID cohort nhưng có thể đổi thành phần economic proxy nằm bên trong cohort. E1 có 12 ATR proxy trong cohort reference và 13 ở hai rotation; E2 lần lượt 12/12/13. Vì vậy phải giữ cả chữ ký giá và scope khi đối chiếu. Thành phần hành khách của Cost_ctl reference lần lượt là 284362.50 ở E1 và 396200.00 ở E2, còn thành phần tàu bay 108593.47 và 151741.33. Cấu phần hành khách lớn làm giả định số khách và hệ số 50/giờ có ý nghĩa đáng kể khi bảo vệ mô hình.

E2 giữ tổng pha 1 (8,8,8,0,0) trong sáu ca đã xét; đó chỉ là tính ổn định trong bộ ca này. Không suy ra mọi tỷ lệ chi phí đều dẫn đến cùng phân bổ hoặc mức chậm 134/88 phút có thể được chấp nhận.

Nguồn: `case_definitions[]`, `cost_attributes[]`, `cost_cases[]`, `cost_components[]` trong JSON scientific; `case_assignment_counts[]` và `interpretation` của [cost_case_oracle.json](../../results/scientific_review/verification/cost_case_oracle.json).

## 8. Các sai khác cần ghi rõ khi dẫn Huang (2019)

| Nội dung của nguồn | Cách làm TSN và giới hạn diễn giải |
| --- | --- |
| Eq. (5) và Eq. (8) | MIT có floor trong thành phần đếm; slot span dùng chia exact. Không đồng nhất hai đại lượng. Ví dụ 60/8=7 trong prose/figure không bằng 7.5 của Eq. (8). |
| Quy tắc không sớm | Huang trang 4, constraint (1) in dấu strict, nhưng thuật toán slot nói “at or later”. TSN dùng s≥a với tie xác định, không thêm chậm dương giả tạo. Đây không phải Eq. (1) ở trang 3, vốn định nghĩa T_fc=T_imb+T_rec. |
| Eq. (7) | Paper in q<K; TSN dùng q≤K theo contract và guard của Algorithm 1. Search E-MIT giữ tổng quota bằng C mỗi kỳ suy giảm; validator chấp nhận underallocation cho chẩn đoán riêng. |
| Eqs. (9)–(11), Table 3 | Giữ cấu trúc aircraft+passenger, đổi phút sang giờ. A320→M/ATR72→L, 150/30 khách và gate delay là proxy TSN, không phải wake/CTOT thực. |
| Algorithm 1, Section 4.1 | Giữ aggregate grid và mục tiêu Cost ở pha 1. TSN làm rõ trạng thái DP, v(0), horizon và cohort; paper không đặc tả đủ mọi trạng thái khởi tạo. |
| Algorithm 2, Figure 6 | Liệt kê cặp bị chặn hợp với T_imb=2. Không âm thầm suy rộng thành toàn bộ weak compositions khi T_imb>2. |
| Section 4.3, Figure 7 | Pha 3 giữ tổng pha 1 và một đại diện tie. Kết quả là conditional restricted optimum; không phải định lý global Eq. (6). |
| Eq. (12), Eqs. (6)/(14) | L gồm phục hồi đầu; Eq. (6) có trọng số, Eq. (14) viết Cost+L. TSN khai báo alpha/beta rõ, báo Cost và L riêng. |
| Rate/Need tại Section 6.2 | Rate giữ tỷ lệ cap rồi số nguyên hóa. Need* dùng share×Cw là chuyển thể; Need literal share×K giữ chẩn đoán riêng. Rounding/tie cần công bố. |
| F_ctl và recovery | Fixed113/frozen112, hai recovery ở biên kỳ và abstract gate chưa được chứng minh đồng nhất với F_ctl/T_rec động của Huang. |
| Cấu trúc không gian và ngân sách | Năm nhóm, G4/G5 4+4 không vay là cấu trúc TSN; không suy ra đường bay, ranh giới sector vật lý hoặc tiêu chuẩn phân cách qua kỳ. |

Các khác biệt được ghi để người đọc phân biệt công thức nguồn, phần hoàn thiện kỹ thuật và giả định nghiên cứu. Không sửa engine hoặc công thức để che một ambiguity. Phần đối chiếu đầy đủ giữ tại [HUANG_STEP02_DISCREPANCIES.md](../HUANG_STEP02_DISCREPANCIES.md), [SCIENTIFIC_REVIEW_REPORT.md](../SCIENTIFIC_REVIEW_REPORT.md) và PDF nguồn.

### Bổ sung kiểm toán cấp1: Eq.(12) và Table7 chưa thống nhất endpoint

Eq.(12), trang in6, cộng j=1..T_imb nên nếu q ở kỳ tiếp theo được khôi phục về normal theo constraint(2), trang4, tổng có bước phục hồi đầu. TSN chọn convention IMBALANCE_PLUS_FIRST_RECOVERY và không đổi engine trong lần nghiệm thu. Tuy nhiên Table7 trang12–13 ghi special-case DP Load0, prose trang13 giải thích do quota các kỳ suy giảm giống nhau. Table6 trang12 cho repeated q=(8,8,12,3), normal K=(16,12,15,5), reduced31; cách tính recovery-inclusive cho64+16+9+4=93, khác0 ở Table7 dòng31. Đây là đối chiếu đại số từ paper, **không phải kết quả TSN mới**.

Chưa xác định chắc tác giả dùng convention nào trong thí nghiệm đó. Không sửa Eq.(12) hoặc scheduler để ép khớp bảng; không gọi cách diễn giải TSN là tái hiện không có ambiguity của mọi kết quả Huang. Section5 special-case DP chưa được triển khai. Giải trình C08 về biên và thang Cost/L đã được bổ sung nhưng vẫn chờ quyết định người nghiên cứu; xem [C08 trong ma trận](C01_C11_DECISION_MATRIX.md#c08--l-j-trọng-số-và-bất-nhất-nguồn) và [giả định/giới hạn](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md). Nguồn: [Huang PDF](../../references/Huang_et_al_2019.pdf), Eq12/Table6/Table7, trang6/12/13.

## 9. Giới hạn, điều kiện áp dụng và nghiệm thu

Kết quả hiện chỉ hỗ trợ thảo luận cơ chế trong hai fixture xác định, với toàn bộ request/capacity/type-cost đã biết trước. Chưa có bất định, phân phối nhiều ngày, khoảng tin cậy hoặc cơ sở suy luận thống kê. Midpoint/stagger và grid phase có thể chi phối slot sử dụng; vị trí type theo ID và integer ties đã cho thấy độ nhạy. Vì thế không dùng bộ số này để xếp hạng tổng quát phương pháp hoặc dự báo lợi ích khai thác.

Nếu dùng bản thảo trong chuyên đề, phạm vi phù hợp là mô hình phân bổ quota và xếp lịch tổng hợp, có ghi rõ bộ input, phiên bản cost/cohort, scheduler và miền restricted. Mọi bảng/hình phải giữ nhãn EXPLORATORY_NOT_FINAL, đồng thời báo Cost–TD–L, gánh nặng nhóm, utilization theo cửa sổ và hai định nghĩa hồi phục. Nếu câu hỏi nghiên cứu yêu cầu minimum service, max wait hoặc fairness giữa nhóm, cần đặc tả biến thể và tiêu chí chấp nhận riêng; không tự thêm ràng buộc vào kết quả hiện tại rồi vẫn gọi là cùng mô hình.

C01 đã xác nhận nguyên tắc;C03/C05/C06/C09/C10/C11 đã được người nghiên cứu chấp nhận có điều kiện theo ma trận,giữ toàn bộ giới hạn. Bốn mục C02/C04/C07/C08 còn chờ quyết định sau [giải trình mới](C02_C04_C07_C08_RATIONALE_ADDENDUM.md). C12 đã cho phép DRAFT trao đổi GVHD;phát hành kết luận chính thức vẫn cần quyết định sau. Các trạng thái này dựa trên [yêu cầu người nghiên cứu](verification/decision_update_v1/USER_DECISION_REQUEST.txt),không suy từ test PASS/J thấp hơn và không tạo chữ ký/ngày ký.

Có thể đóng băng mã, input và output thành một benchmark thăm dò được khai báo, nhưng nghiệm thu benchmark kỹ thuật khác nghiệm thu tính hợp lệ của kết luận nghiên cứu. Việc chuyển sang ứng dụng thực cần dữ liệu và mô hình sự kiện phù hợp, xác minh nghiệp vụ, phương pháp đánh giá đại diện và quy trình an toàn tương ứng; bản thảo này chưa cung cấp các bằng chứng đó.

Nguồn trạng thái hiện hành: [bản ghi quyết định mới](RESEARCHER_DECISION_RECORD_V1.md). Nguồn lịch sử được giữ nguyên: [SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md](../SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md); `ready_to_lock_research_results=false` của JSON scientific; `ready_to_lock_research_conclusions=false` của manifest scientific.

## 10. Câu hỏi có thể gặp từ GVHD và câu trả lời có căn cứ

### 1. Mục tiêu của bộ thí nghiệm này đã được giới hạn như thế nào?

Mục tiêu hiện tại là kiểm chứng và giải thích cơ chế phân bổ quota trong hai cấu hình tổng hợp xác định. Có thể mô tả khác biệt Cost, TD, L, quota/admission/backlog và gánh nặng nhóm của các phương pháp ở đúng fixture. Chưa đủ dữ liệu để kết luận ưu thế tổng quát hoặc lợi ích thực tại Tân Sơn Nhất. Căn cứ là trạng thái EXPLORATORY_NOT_FINAL và các mục `limitations` của hai JSON nguồn.

### 2. Vì sao cần E2 khi đã có E1?

Trong E1, Rate và Need* Hamilton đều ra (3,3,2,2,2), nên chúng tạo cùng kế hoạch. E2 dùng nhu cầu (5,5,5,2,1) khiến Need* ra (4,3,3,1,1), giúp quan sát khác biệt cơ chế. Tuy nhiên E2 còn thay timing/type placement/cohort theo đặc tả riêng, nên không coi chênh E1–E2 là tác động thuần của một biến. Căn cứ: `baseline_plan_identity`, `baseline_consistency[]` và contract E2.

### 3. Need* có phải đúng công thức Need-based trong bài báo không?

Need* là chuyển thể TSN: share×C_reduced. Công thức in ở Mục 6.2 là share×K_i. Bản literal được giữ riêng để chẩn đoán, với quota chỉ 5/12 ở E1 và 3/12 ở E2 mỗi kỳ. Vì vậy bảng chính phải gọi rõ Need* TSN; không dùng literal thiếu cấp như một đối chứng đã khớp năng lực. Căn cứ: PDF trang 9, contract V2 và `baseline_consistency[]`.

### 4. Tại sao E2 cấp 0 cho G4/G5? Có phải bỏ mất chi phí hai nhóm?

Không. v_G4(0)=112567.4667 và v_G5(0)=29882.0667 là chi phí recovery-only được cộng đầy đủ. Với proxy aggregate, lấy nguồn lực khỏi G1–G3 ở mức đang chọn tốn nhiều hơn lợi ích đơn vị đầu cho G4; G5 còn có v(1)=v(0) vì slot 120 đến trước request 152. Oracle exact xác nhận (8,8,8,0,0) là min proxy duy nhất. Kết luận này mô tả objective pha 1; chưa đánh giá tính chấp nhận nghiệp vụ. Căn cứ: `stage1_costs[]`, `stage1_exchanges[]`, `phase1_oracle.json/scenarios.E2.enumeration`.

### 5. Max delay 134 phút có mâu thuẫn với hai kỳ quota 0 dài 120 phút không?

Không. Chuyến G4 E2F033 yêu cầu ở phút 106, đã là carry-in trước onset 120 và được nhận ở 240. Delay là 240−106=134 phút; zero-quota minutes chỉ đếm hai kỳ dài 60 phút. Hai số đo khác nhau. Rate và Need* có max G4 lần lượt 14 và 74, cho thấy cần trình bày đánh đổi cấp nhóm. Căn cứ: flight rows và `primary_groups[]` của E2/G4/scope all.

### 6. Nếu mọi chuyến cuối cùng đều được nhận, có thể gọi kết quả công bằng không?

Không đủ căn cứ. Hoàn tất 144 chuyến là kiểm tra bảo toàn và censor. G4/G5 E2 vẫn nhận quota 0 trong 120 phút và có max delay 134/88. Mô hình chưa có minimum service, max wait hoặc thước đo fairness được nghiệm thu. Các bảng fairness chỉ mô tả phân bố chỉ tiêu để GVHD đánh giá theo tiêu chí được chọn. Căn cứ: `zero_quota_minutes_degraded`, `max_delay_min`, `unfinished_count` và acceptance pending.

### 7. Vì sao Rate/Need* có quota nhưng không dùng hết trong E2?

Do slot theo Eq. (8) chỉ dùng khi request đã đến. Rate G5 có slot 150 trước request 152 và 210 trước request 212; các slot này hết hạn. Tracer độc lập ghi không có chuyến ready tại bốn slot trống suy giảm. Thay đổi giờ slot hoặc chuyển quota sang nhóm khác sẽ đổi quy tắc hiện tại. Căn cứ: `slot_traces[]`, `slot_summary[]` và bảng unused degraded slots.

### 8. Vì sao AF luôn 144? AF có đo ảnh hưởng suy giảm không?

AF đếm delay>0. Trong lịch all-normal, request tổng hợp cũng không khớp slot nên mọi chuyến đã có delay dương. Vì vậy AF_all=144 ở cả normal và suy giảm, không phân biệt phần ảnh hưởng cú sốc trong bộ này. Cần xem TD/Cost và excess trên tham chiếu cùng request. Căn cứ: mục định nghĩa và normal metrics trong JSON audit.

### 9. Mean delay phải lấy TD/144 hay TD/AF?

Mean của toàn bộ chuyến là TD/N. Mean affected là TD/AF và phải đặt tên riêng. Ở fixture này AF=N nên hai giá trị có thể bằng nhau, nhưng định nghĩa không đồng nhất nói chung. Với E2 E-MIT, mean_all=3721/144=25.8403; mean_ctl dùng TD_ctl/112. Căn cứ: `mean_delay_all_min`, `mean_delay_ctl_min`, `mean_affected_delay_min` và flight_count.

### 10. Vì sao E1 hồi phục 420 hoặc 540 tùy bảng?

420 là biên sustained-excess của E-MIT: từ đó backlog mọi nhóm không vượt all-normal ở mọi kỳ sau. 540 là biên đầu backlog sector bằng 0. Rate/Need* hết excess ở 480 nhưng cũng first-zero 540. Phải báo song song hai định nghĩa và không gọi chúng là timestamp CTOT hoặc Eq. (4) đã tái hiện. Căn cứ: `sector_recovery`; E2 G4 cũng có cặp 360/540 minh họa khác biệt này.

### 11. Tăng beta có làm các nhóm được đối xử công bằng hơn không?

Beta tăng trọng số L, tức biến động quota theo thời gian. Nó không thêm ràng buộc giữa nhóm. E2 beta1000 giảm L từ 45 xuống 35 bằng quota (4,4) cho G1–G3, nhưng G4/G5 vẫn (0,0), vì pha 1 không thay theo beta. Chỉ có thể gọi đây là đánh đổi Cost–L trong miền restricted. Căn cứ: `sensitivity[]` và `stage1_totals`.

### 12. E-MIT đang tối ưu toàn cục hay chưa?

Chưa có bằng chứng global optimum Eq. (6). Oracle xác nhận min proxy pha 1 và min J có điều kiện theo tổng pha 1 đã chọn. Proxy dùng grid gộp, không chứa L; E1 còn có hai tổng đồng tối ưu nhưng engine chỉ giữ một đại diện. Counterexample TEST_ONLY trong hồ sơ cho thấy kế hoạch ngoài tổng được chọn có thể có J thấp hơn. Không biến oracle restricted thành một baseline global hoặc một định lý. Căn cứ: phase1 oracle, cost-case oracle và discrepancy mục 5.

### 13. Vì sao chọn cohort 113/112 thay toàn bộ 144?

Cohort được đóng băng từ onset/carry-in của lịch all-normal cùng input để mọi phương pháp trong cùng scenario được định giá trên cùng IDs. Cost_all vẫn báo đủ 144 chuyến để minh bạch phần ngoài cohort. Đây là proxy TSN có chủ đích; chưa chứng minh trùng F_ctl động của paper. Không được chỉ xếp lịch chuyến trong cohort, vì chuyến ngoài cohort cũng chiếm slot. Căn cứ: `control_cohort`, oracle manual cohort check và Cost_ctl/Cost_all.

### 14. Tỷ trọng 128/16 có đủ xác định tác động của chi phí không?

Không. E1 Rotate+2 giữ tổng 128/16 và số type từng bucket nhưng TD_all đổi 2730→2760; Rotate+1 còn đổi aggregate total. Vị trí economic proxy theo ID/request và thành phần bên trong cohort ảnh hưởng kế hoạch. Vì vậy cần báo độ nhạy và lý do chọn roster, thay vì xem tỷ trọng tổng là đủ. Căn cứ: `cost_cases[]`, `cost_attributes[]` và `case_assignment_counts[]`.

### 15. Có thể so J E1 với E2, hoặc J giữa các ca giá, để nói kịch bản nào tốt hơn không?

Không. E1/E2 khác request, phân bổ type và cohort; đổi beta hoặc bộ giá còn đổi chữ ký mục tiêu. J chỉ có nghĩa so trong cùng scenario/case/cohort/beta. Khi thay giá, so kế hoạch mới với kế hoạch reference được định giá lại bằng cùng giá để tách ảnh hưởng giá khỏi phân bổ. Căn cứ: `objective_signature`, `repriced_reference_method_metrics` và `delta_J_vs_repriced_reference_method`.

### 16. Với 233 tests PASS, có thể nghiệm thu nghiên cứu và áp dụng khai thác chưa?

223và233 là các số kiểm thử đã lưu của những lượt kiểm chứng trước;không có lượt tests hoặc tối ưu mới để ghi nhận quyết định này. Tests/oracle/hash hỗ trợ tính đúng triển khai,không tự phê duyệt khoa học. Trong yêu cầu mới,người nghiên cứu đã xác nhận C01,chấp nhận có điều kiện sáu mục và cho phép DRAFT trao đổi GVHD;đó là căn cứ quyết định thật. C02/C04/C07/C08 còn chờ và chưa có quyền phát hành kết luận chính thức hoặc áp dụng khai thác. Xem [bản ghi](RESEARCHER_DECISION_RECORD_V1.md) và [việc còn chờ](REMAINING_SIGNOFF_ACTIONS.md).

### 17. Mô hình có áp dụng được khi năng lực suy giảm vì nguyên nhân khác thời tiết không?

Ở mức toán học trừu tượng, có thể đặt câu hỏi đó vì mô hình nhận chuỗi năng lực ngoại sinh C_j cùng caps nhóm, không ước lượng một hàm nhân quả thời tiết→năng lực. Nếu giữ nguyên mọi input, chỉ đổi tên nguyên nhân thì mô hình không có biến nào để tạo kết quả khác. Đây là giới hạn cấu trúc, không phải bằng chứng hai nguyên nhân có tác động nghiệp vụ tương đương. Huang tập trung convection weather; TSN hiện chỉ có hai fixture năng lực tổng hợp đã khóa, chưa có ca phi thời tiết được kiểm chứng riêng.

Sự cố thiết bị, hạn chế nhân lực hoặc đóng đường băng có thể làm thay route khả thi, cap riêng, thông tin và cách phục hồi, những cơ chế chưa được mô hình hóa. Vì vậy chỉ nói có thể nghiên cứu giả định giảm năng lực ở mức exogenous capacity với các điều kiện được công bố; không tuyên bố đã xác nhận cho mọi nguyên nhân hoặc đề xuất triển khai thực. Không tạo E3 hoặc chạy một tình huống mới trong phiên này. Căn cứ: Huang §2.3/Eq7, scenario JSON, C01/C02/C11 và K16/K28 trong ma trận kết luận.

### 18. Quy trình sử dụng mô hình trong một tình huống điều tiết giả định gồm những bước nào?

Đây là **quy trình nghiên cứu/mô phỏng**, không phải quy trình ban hành điều tiết của đơn vị ATS. Các bước mô tả cách dùng thành phần hiện có, không phải một lượt chạy mới của phiên nghiệm thu:

1. Nêu câu hỏi và phạm vi giả định: sector tổng hợp, sự kiện abstract gate, thời gian suy giảm/phục hồi và những cơ chế chưa xét.
2. Đặc tả dữ liệu và giả định trước so sánh: request/nhóm/ID, C_j/K, horizon, economic type/passenger/rates; người nghiên cứu quyết định các mục còn mở.
3. Kiểm tra validator/SHA256; lập all-normal cùng scenario và đóng băng cohort trước tối ưu theo chính sách đã được chọn. Không lấy winner để định lại cohort.
4. Dùng các phương pháp đã định nghĩa để tạo quota trên cùng input; kiểm tra caps, sector/shared budget và integerization; giữ Need literal thành chẩn đoán riêng.
5. Qua cùng scheduler Eq8 exact/request-ID, kiểm tra q/n/backlog, no-early, bảo toàn và unfinished/censor. Không dời hoặc vay slot đã hết hạn.
6. Tính Cost_ctl/Cost_all,TD/AF,mean/max,L/J cùng đơn vị/chữ ký; xem từng nhóm và cả hai recovery, không chỉ một tổng sector.
7. Đối chiếu oracle/tracer và sensitivity đã khai báo; xem quota0/max delay,slot trống,rounding/type/timing và giới hạn restricted/globality trước diễn giải.
8. Lưu input/code/output hashes,báo cáo nguồn/giới hạn;phân loại kết luận và quyết định nghiên cứu/phát hành cuối. Với bộ hiện tại,quyền DRAFT trao đổi GVHD đã được cấp;quyền phát hành kết luận chính thức vẫn còn mở. Nếu thay mô hình, lập phiên bản riêng, không ghi đè benchmark.

Quy trình này không tạo CTOT/ETOT, đường bay, tiêu chuẩn phân cách, thông báo ATS hoặc quyền điều hành. Muốn dùng ngoài nghiên cứu phải có dữ liệu, mô hình sự kiện, căn cứ nghiệp vụ và kiểm chứng phù hợp mà bộ hồ sơ hiện tại chưa cung cấp. Căn cứ: mã và contracts hiện hành, kiểm chứng kỹ thuật, C01–C12 và [review phát hành](LEVEL2_REPORT_RELEASE_REVIEW.md).

## 11. Danh mục bằng chứng và bảng/hình dùng khi chỉnh báo cáo

Các đường dẫn dưới đây giúp truy từ đoạn diễn giải đến artifact. JSON giữ giá trị đầy đủ; số trong prose/bảng có thể làm tròn để đọc. Bộ bảng/hình của report_package_v1 là lớp trình bày từ bằng chứng đã lưu, không phải một lượt mô phỏng mới.

| Nhóm nội dung | Bằng chứng gốc / trường chính | Bảng báo cáo |
| --- | --- | --- |
| So sánh sector beta1 | scientific/audit `primary[].metrics`, `objective_signature` | COMPARISON_EXPLORATORY.csv |
| Quota/admission/backlog | audit `primary[].group_periods`, `sector_periods` | GROUP_PERIODS_EXPLORATORY.csv |
| Gánh nặng từng nhóm | scientific `primary_groups[]`, audit `group_metrics` | FAIRNESS_GROUPS_EXPLORATORY.csv; FAIRNESS_SUMMARY_EXPLORATORY.csv |
| Hồi phục | audit `sector_recovery`, `group_recovery`; scientific group recovery fields | RECOVERY_SECTOR_EXPLORATORY.csv; RECOVERY_GROUP_EXPLORATORY.csv |
| Nhạy beta | audit `sensitivity[]` với cùng scenario/beta | BETA_COST_L_EXPLORATORY.csv |
| Quota được cấp và dùng | audit `capacity_windows[]`; scientific `slot_traces[]` | UTILIZATION_EXPLORATORY.csv |
| Kiểm chứng | final scientific verification; phase1/cost-case oracles; manifest reporting | VERIFICATION_SUMMARY_EXPLORATORY.csv |

Toàn bộ bảng mới nằm trong [results/report_package_v1](../../results/report_package_v1). METADATA và data dictionaries đi cùng gói quy định source fields, scope, đơn vị, vai trò phương pháp và chính sách null; cần dùng chúng khi sao số vào báo cáo Word hoặc slide.

Danh mục hình theo ID của gói:

| ID | Nội dung và tệp PNG | Bản vector |
| --- | --- | --- |
| F01 | [Cost_ctl, Cost_all và TD_all của ba phương pháp chính](../../results/report_package_v1/figures/F01_COST_TD_COMPARISON.png) | [SVG](../../results/report_package_v1/figures/F01_COST_TD_COMPARISON.svg) |
| F02 | [E1 E-MIT: quota/admission/backlog](../../results/report_package_v1/figures/F02_E1_EMIT_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F02_E1_EMIT_GROUP_DYNAMICS.svg) |
| F03 | [E1 Rate: quota/admission/backlog](../../results/report_package_v1/figures/F03_E1_RATE_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F03_E1_RATE_GROUP_DYNAMICS.svg) |
| F04 | [E1 Need* TSN: quota/admission/backlog](../../results/report_package_v1/figures/F04_E1_NEEDSTAR_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F04_E1_NEEDSTAR_GROUP_DYNAMICS.svg) |
| F05 | [E2 E-MIT: quota/admission/backlog](../../results/report_package_v1/figures/F05_E2_EMIT_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F05_E2_EMIT_GROUP_DYNAMICS.svg) |
| F06 | [E2 Rate: quota/admission/backlog](../../results/report_package_v1/figures/F06_E2_RATE_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F06_E2_RATE_GROUP_DYNAMICS.svg) |
| F07 | [E2 Need* TSN: quota/admission/backlog](../../results/report_package_v1/figures/F07_E2_NEEDSTAR_GROUP_DYNAMICS.png) | [SVG](../../results/report_package_v1/figures/F07_E2_NEEDSTAR_GROUP_DYNAMICS.svg) |
| F08 | [Các điểm Cost_ctl–L theo beta](../../results/report_package_v1/figures/F08_COST_L_BETA_POINTS.png) | [SVG](../../results/report_package_v1/figures/F08_COST_L_BETA_POINTS.svg) |
| F09 | [Đáp ứng Cost_ctl, L và J theo beta](../../results/report_package_v1/figures/F09_BETA_RESPONSE.png) | [SVG](../../results/report_package_v1/figures/F09_BETA_RESPONSE.svg) |

Mọi hình giữ cảnh báo EXPLORATORY_NOT_FINAL, đơn vị và nguồn. Chỉ đối chiếu J giữa các phương pháp ở cùng beta/scenario/case/cohort; hình Cost–L theo beta trình bày đánh đổi hai thành phần, không xếp hạng giá trị J giữa các beta. Khi trích hình, giữ đoạn giải thích quota 0, unused slot, hai recovery và miền restricted đi kèm để tránh mất điều kiện diễn giải.

Tài liệu nền: [báo cáo scientific](../SCIENTIFIC_REVIEW_REPORT.md), [báo cáo audit E1–E2](../E1_E2_AUDIT_REPORT.md), [báo cáo E2](../E2_RESEARCH_REPORT.md), [hợp đồng R1–R6 lịch sử](../TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md), [contract V2 đang dùng](../../config/research_contract_v2_BALANCED_REVIEW.json), [các quyết định còn chờ nghiệm thu](../SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md) và [bản thảo hợp đồng v1](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md).

**C12: AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY. Bản này được dùng DRAFT để trao đổi GVHD với nhãn EXPLORATORY_NOT_FINAL. C02/C04/C07/C08 còn chờ;chưa có phê duyệt phát hành kết luận nghiên cứu chính thức.**



Phụ lục quyết định hiện hành: [bản ghi xác nhận](RESEARCHER_DECISION_RECORD_V1.md), [giải trình bốn mục](C02_C04_C07_C08_RATIONALE_ADDENDUM.md), [cấp1 cập nhật](LEVEL1_ACCEPTANCE_UPDATED.md), [các quyết định còn mở](REMAINING_SIGNOFF_ACTIONS.md). Các dòng trạng thái trong tài liệu nguồn cũ phản ánh lịch sử,không phủ nhận hoặc mở rộng quyết định mới.
