# Kiểm toán E1–E2

**EXPLORATORY_NOT_FINAL**. Đọc [báo cáo](docs/E1_E2_AUDIT_REPORT.md).

Đây là lớp phân tích bổ sung; E1/E2, E-MIT, scheduler và đối chứng giữ nguyên.
E1 dùng chi phí balanced V2/cohort113; E2 dùng dữ liệu đã khóa/cohort112.

```powershell
python -B -m tsn_sim.research_audit --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
```

Kết quả ở `results/e1_e2_audit/`: 13 CSV, một JSON, bốn biểu đồ PNG+SVG,
logs và oracle kiểm chứng. Runner đối chiếu byte của E1/E2 trong bộ nhớ;
không ghi đè các kết quả cũ. Giữ các frozen reports khi sao chép dự án để
chạy audit; chúng là bằng chứng nguồn, không phải cache tùy ý xóa.

189/189 tests PASS;133 tệp trước audit nguyên SHA256. Beta chỉ thay cách
chia quota giữa hai kỳ sau khi tổng pha1 đã cố định. Vì vậy G4/G5 E2 giữ0
ở beta0/1/100/1000; đây không phải bằng chứng fairness hoặc global optimum.
