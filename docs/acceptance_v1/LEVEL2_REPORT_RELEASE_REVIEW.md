# Review điều kiện phát hành báo cáo — nghiệm thu cấp2

**READY_FOR_RESEARCHER_SIGNOFF — EXPLORATORY_NOT_FINAL. C12: PENDING.**

Cấp2 được thực hiện sau khi năm tài liệu cấp1 đã hoàn thành và qua gate
review độc lập; [LEVEL1_HANDOFF.json](verification/LEVEL1_HANDOFF.json) ghi
hash tài liệu tại thời điểm chuyển cấp. Gate đó xác nhận tính đầy đủ và
nhất quán của hồ sơ, không phải phê duyệt nghiên cứu. C01 chỉ đã xác nhận
nguyên tắc phạm vi; C02–C12 chưa được người nghiên cứu ký duyệt riêng.

## 1. Quyết định C12 hiện tại

Hồ sơ đủ để đưa ra xem xét và ký quyết định, nhưng chưa có quyền phát hành
kết luận nghiên cứu chính thức. Đặc biệt C02/C04/C07/C08 được Codex đề xuất
REVISE về căn cứ/diễn giải, chưa phải người nghiên cứu đồng ý với các câu
chữ được đề xuất. Không thay đổi nhãn EXPLORATORY_NOT_FINAL, không tự tạo
APPROVED hoặc FINAL_RESEARCH_CONCLUSIONS.

| Lớp kiểm tra | Kết quả của công việc rà soát | Quyền phê duyệt thực tế |
| --- | --- | --- |
| Cấp1 | Hoàn thành11mục×8chiều;7đề xuất conditional,4REVISE | C01 nguyên tắc; C02–C11PENDING |
| Bảng/hình | Đủ10bảng và9hình,khớp nguồn đóng băng; các lỗi prose được giải trình | Không tự nghiệm thu giả định hoặc kết luận |
| Cấp2 | Ma trận28mệnh đề, candidate tiếng Việt,điều kiện C12 và phiếu quyết định đầy đủ | READY_FOR_RESEARCHER_SIGNOFF,C12PENDING |
| Phát hành kết luận cuối | Chưa thực hiện | Cần quyết định riêng về từng mục và phạm vi câu chữ |

## 2. Đối chiếu các điều kiện báo cáo

Nguồn chính là [bảng/hình hiện hành](../REPORT_PACKAGE_V1_INDEX.md),
[artifact consistency mới](verification/ARTIFACT_CONSISTENCY.json) và
[ma trận kết luận](CLAIMS_AND_EVIDENCE_MATRIX.md). Kiểm toán dữ liệu không
tái tạo schedule/slot/quota hoặc chạy một bài tối ưu mới.

| Điều kiện | Kết quả review và giới hạn |
| --- | --- |
| Đúng phiên bản input/cost | Dùng E1 balanced V2 và E2 frozen; giữ128/16,cost10416/1708 mỗi giờ,cohort113/112,all144; V1 chỉ lịch sử. |
| Truy vết kết quả | B01–B10 đủ533dòng; nguồn/hash/RFC6901 hoặc FILE_BYTES/đơn vị/cách tính/nhãn đều có.43nguồn đối chiếu đúng bytes. |
| Công thức và ký hiệu | d=s−a;hourlycost×d/60;Cost_ctl vàoJ;rawCost/L tách;TSNmeanTD/N khác paperAD=TD/AF. Không dùng beta demand share của baseline như beta objective mà không phân biệt. |
| MIT/slot | Eq5 count-floor/max khác Eq8tau/q exact; q0NA/no slots; q4 minh họa7/15phút; không suy actual wake/separation qua kỳ. |
| L và trọng số | Cùng convention phục hồi đầu,không onset;alpha1,beta theo ca. Bổ sung bất nhất Table7Load0; không khẳng định endpoint đồng nhất ở mọi thí nghiệm paper. |
| J | Chỉ so cùng scenario,prices,cohort,alpha,beta,boundary/signature; J không tiền/fairness. Baseline giữ plan và chỉ rescore khi beta đổi. |
| Pha1/2/3 | Giữ aggregate proxy/v(0)/lex một tie, T2 candidate và fixedA search; nêu conditional optimum,không globalEq6. |
| Đối chứng | Need* luôn là chuyển thể TSNshare×Cw,khác literalshare×K_i; Hamilton/tie được khai báo; literal diagnostic underallocates. E1Rate=Need* không che hoặc gọi hai control độc lập. |
| Phục vụ nhóm | Công bố G4/G5E2quota0=120phút,max134/88; completion144 không được gọi fairness. Chưa có acceptability threshold nghiên cứu/khai thác. |
| Quota/actual/backlog | C/q/n tách;E2degraded24/24,24/21,24/23;slot trống do request chưa sẵn sàng; không dời/vay slot ngầm. |
| Recovery | Hai định nghĩa song song,biên60phút,mốc240,horizon720,all-normal cùnginput;last admission riêng. Không gán Eq4/CTOT. |
| Nhạy | Beta và sáu shadow economic cases từ output cũ; typeplacement/rounding/gridlimitations không bị che. Hai fixture không là statisticalsample/one-factorcausalexperiment. |
| Nhãn và provenance hình | Đã xem9PNG;9SVG/1218giá trị plotted khớp source;nhãnEXPLORATORY_NOT_FINAL,units,methodscopes và sourcehash đầy đủ. |
| Sửa lời giải thích | Chỉ candidate mới làm rõ B09historical223/185 vs reporting233/243;F01 cóCost_ctl/Cost_all/TD_all,F09 cóCost_ctl/L/J;C01currentprinciple;nguồn cũ không bị sửa. |
| Hai câu hỏi GVHD mới | Q17 chỉ chuyển mức capacity ngoại sinh,không causalvalidation ngoài thời tiết. Q18 có8bước nghiên cứu,không quy trình điều hành ATS/CTOT. |

Kết quả kỹ thuật:1.356phép kiểm số học và6.666phép đối chiếu rawinput với
schedule đóng băng khớp; không có mismatch số liệu hoặc giá trị biểu đồ.
Các phép kiểm này **không** kiểm toán một optimum toàn cục hoặc tạo thêm
sample khoa học. Không dùng số phép kiểm để nâng trạng thái nghiên cứu.

## 3. Kết luận đủ căn cứ và giới hạn sử dụng

[K01–K16](CLAIMS_AND_EVIDENCE_MATRIX.md) giữ các quan sát hoặc kết luận có
giới hạn: bộ input khai báo; kết quả Cost/TD/AF/L/J đúng scope; E1baseline
trùng; E2quota0/gánh nặng nhóm/slot trống; min proxy và minJ có điều kiện;
hai recovery; nhạy beta/cost-ID; MIT khác slot và bất nhất L của nguồn.
Một phát biểu có bằng chứng số học vẫn phải giữ điều kiện và C12pending.

E-MIT có Cost_ctl thấp hơn hai heuristic ở đúng hai reference fixtures,
nhưng L và max delay cao hơn. Có thể giải thích đánh đổi tại cấu hình đã
khóa; không chuyển thành bảng xếp hạng chung, bằng chứng fairness hoặc
khuyến nghị khai thác. E1/E2 thay nhiều yếu tố, không cô lập riêng demand skew.

[K17–K20](CLAIMS_AND_EVIDENCE_MATRIX.md) chưa đủ chứng cứ: đại diện traffic/
capacity,timingrobustness, economic validity thực,F_ctl/recoveryequivalence
và acceptability của quota0/maxdelay. Chúng được giữ như vấn đề mở.

[K21–K28](CLAIMS_AND_EVIDENCE_MATRIX.md) không được công bố như kết luận:
globalEq6/ưu thế phổ quát/công bằng thực tế/operationalsafety hayCTOT,Need*
nguyên văn hoặc literalcapacity-matched,Jchéo scope/beta/giá là cùng thang,
hiệu ứng nhân quả riêng của demand skew,kiểm thử thay phê duyệt,actualmoney
saving hoặc statistical/non-weathercausalclaim không có dữ liệu.

## 4. Những điểm cần giải trình trước khi người nghiên cứu quyết định

1. **C02:** chấp nhận bộ23/12,caps/nhóm và midpoint/stagger như một stress
   fixture xác định có giới hạn hay yêu cầu lý do/bằng chứng bổ sung. Không
   có căn cứ trong Huang để gọi chúng là năng lực/lịch thực TSN.
2. **C04:** chấp nhận mapping và150/30 như hypothetical economic weights
   hay cần căn cứ valuation khác. Không biến source hourly coefficients
   thành bằng chứng mapping vật lý hoặc thiệt hại thực.
3. **C07:** chọn Rateintegerized và Need*TSN làm primarycomparators,ghi
   rationale new-demand/rounding/tie/thông tin; không đồng nhất literal.
4. **C08:** chọn và đặt tên endpoint L đang dùng; công bố Eq12/Table7
   ambiguity và trade-off1:1 chưa chuẩn hóa. Không biết chủ ý tác giả; việc
   ký convention TSN không chứng minh đã giải quyết mâu thuẫn của paper.
5. **C10:** quyết định gánh nặng nhóm có được chấp nhận **cho câu hỏi nghiên
   cứu tổng hợp** không. Nếu yêu cầu fairness/maxwait, đó là biến thể tương
   lai cần đặc tả riêng; không sửa trong bộ benchmark này.
6. **C12:** ghi ID/câu chữ/phạm vi được phát hành,điều kiện C02–C11,phiên
   bản/hash và nhãn. Không tự chuyển nhận xét GVHD thành ký duyệt hoặc
   dùng một chữ ký để biến mệnh đề thiếu chứng cứ thành kết luận đúng.

## 5. Candidate và trình tự bàn giao

[SUPERVISOR_RELEASE_CANDIDATE.md](SUPERVISOR_RELEASE_CANDIDATE.md) là bản
tiếng Việt để trao đổi GVHD, gồm phương pháp/thiết kế/quy trình/kiểm chứng/
kết quả/đánh đổi/sai khác/giới hạn và18câu hỏi. Tài liệu giữ READY_FOR_RESEARCHER_SIGNOFF
và EXPLORATORY_NOT_FINAL; phạm vi/nguyên tắc C01 được ghi nhận đúng nguồn.

Người nghiên cứu đọc ma trận/giả định, ghi quyết định riêng cấp1 rồi C12 tại
[phiếu signoff](RESEARCHER_SIGNOFF_SHEET.md). Nếu có yêu cầu thay data hoặc
thuật toán, giữ nguyên tất cả nguồn, đưa vào danh sách quyết định và tác vụ
phiên bản mới. [Tổng kết cuối](FINAL_ACCEPTANCE_SUMMARY_V1.md) dẫn toàn bộ
tài liệu và bằng chứng; [manifest kỹ thuật cuối](verification/FINAL_TECHNICAL_VERIFICATION.json)
ghi tests/hash/links và trạng thái chưa phê duyệt.
