# Kiểm chứng khoa học E1–E2

**EXPLORATORY_NOT_FINAL**. Đọc
[báo cáo](docs/SCIENTIFIC_REVIEW_REPORT.md) và
[danh sách cần nghiệm thu](docs/SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md).

223/223 tests PASS;185 tệp cũ giữ nguyên hash. Không sửa dữ liệu E1/E2,
E-MIT, scheduler, baseline hoặc S06. Không có E3 hoặc fairness constraint mới.

```powershell
python -B -m tsn_sim.research_scientific --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
```

Output riêng `results/scientific_review/`:13CSV,1JSON,4PNG+4SVG, hai oracle,
logs và manifest kiểm chứng. Sáu bộ chi phí chỉ là shadow economic diagnostics;
không thay physical inputs. Giữ frozen E1/E2/audit reports khi sao chép dự án.

Oracle pha1: E2 duy nhất(8,8,8,0,0), E1 có hai aggregate minima.
Bốn slot trống suy giảm đều xảy ra trước request ở E2/G5, khớp chính sách.
Cost assignment còn nhạy; chưa đủ khóa kết luận ưu thế hoặc global optimum.
