# Thống nhất thuật ngữ web mô phỏng theo báo cáo final (chỉ chữ hiển thị / chú thích). Không đụng engine.
import re, sys, pathlib
ROOT = pathlib.Path(sys.argv[1])
S = 'emit_site/web/story/'
FILES = {n: ROOT / p for n, p in {
  'scenes': S+'scenes.js', 'proof': S+'proof.js', 'tsn': S+'tsn.js', 'race': S+'race.js', 'derive': S+'derive.js',
  'app': S+'app.js', 'summary': S+'summary.js', 'live_js': 'tsn_live/web/app.js', 'live_html': 'tsn_live/web/index.html',
  'server': 'emit_site/server.py', 't_story': 'tests/test_emit_story.py', 't_sweep': 'tests/test_tsn_sweep_browser.py'}.items()}
txt = {n: p.read_text(encoding='utf-8') for n, p in FILES.items()}

# (file or '*' for mọi file web, cũ, mới) — áp theo thứ tự; '*' bỏ qua test
R = [
 # nhóm cụm dài trước
 ('*', 'nhóm chuyến tính chi phí', 'tập tính chi phí'),
 ('*', 'nhóm tính chi phí', 'tập tính chi phí'),
 ('*', 'chi phí chờ ước lượng', 'chi phí ước lượng'),
 ('*', 'Chi phí chờ', 'Chi phí điều tiết'),
 ('*', 'chi phí chờ', 'chi phí điều tiết'),
 # độ chậm
 ('*', 'phút chờ × đơn giá', 'độ chậm × đơn giá'),
 ('*', 'Phút chờ trung bình', 'Độ chậm trung bình'),
 ('*', 'phút chờ trung bình mỗi chuyến', 'độ chậm trung bình mỗi chuyến (phút)'),
 ('*', 'phút chờ trung bình', 'độ chậm trung bình (phút)'),
 ('*', '${w.g} chờ trung bình', '${w.g} có độ chậm trung bình'),
 ('*', 'chờ trung bình với E-MIT ở E2', 'độ chậm trung bình với E-MIT ở E2'),
 ('*', 'Chậm vượt so với ngày không có sự cố', 'Độ chậm vượt so với lịch tham chiếu'),
 ('*', 'Chậm vượt = chậm của phương án trừ chậm của lịch bình thường (23 lượt/kỳ mọi kỳ)', 'Độ chậm vượt = độ chậm của phương án trừ độ chậm của lịch tham chiếu (23 lượt/kỳ ở mọi kỳ)'),
 ('*', 'so ba phương án với ngày không có sự cố.', 'so ba phương án với lịch tham chiếu (không suy giảm).'),
 ('app', 'phút chờ', 'phút chờ'),   # giữ (chuyến lâu nhất chờ N phút) – xem dưới
 # chuyến còn chờ / tồn đọng
 ('*', 'hàng chờ còn lại cuối giờ', 'chuyến còn chờ cuối giờ'),
 ('*', 'hàng chờ cuối giờ', 'chuyến còn chờ cuối giờ'),
 ('*', 'hàng chờ cuối kỳ', 'chuyến còn chờ cuối kỳ'),
 ('*', 'hàng chờ còn lại cuối kỳ', 'chuyến còn chờ cuối kỳ'),
 ('*', 'hàng chờ dồn ở', 'chuyến chờ dồn ở'),
 ('*', 'hàng chờ dồn lại ở', 'chuyến chờ dồn lại ở'),
 ('*', 'hàng chờ diễn biến thế nào', 'chuyến chờ diễn biến thế nào'),
 ('*', "'Hàng chờ lớn nhất'", "'Số chuyến còn chờ lớn nhất'"),
 ('*', "'Hết hàng chờ ở'", "'Hết tồn đọng ở'"),
 ('*', 'hàng chờ dài nhất', 'chuyến còn chờ nhiều nhất'),
 ('*', 'kỳ đầu tiên hết hàng chờ', 'kỳ đầu tiên hết tồn đọng'),
 ('*', 'chuyến được xả hoặc hàng chờ', 'chuyến được xả hoặc chuyến còn chờ'),
 ('*', 'hàng chờ cuối giờ', 'chuyến còn chờ cuối giờ'),
 ('*', 'ít ảnh hưởng đến chi phí điều tiết', 'ít ảnh hưởng đến chi phí điều tiết'),
 # tàu bị giữ
 ('*', 'Số tàu đang bị giữ', 'Số chuyến đang chờ'),
 ('*', 'số tàu đang bị giữ', 'số chuyến đang chờ'),
 ('*', 'số tàu bị giữ', 'số chuyến đang chờ'),
 ('*', 'tàu bị giữ', 'chuyến đang chờ'),
 ('*', 'bị giữ ở điểm định nhịp', 'chờ ở cổng tiếp nhận giả định'),
 ('*', 'điểm định nhịp', 'cổng tiếp nhận giả định'),
 # pha
 ('*', 'Bước 1', 'Pha 1'), ('*', 'Bước 2', 'Pha 2'), ('*', 'Bước 3', 'Pha 3'),
 ('*', 'Giai đoạn 1', 'Pha 1'), ('*', 'Giai đoạn 2', 'Pha 2'), ('*', 'Giai đoạn 3', 'Pha 3'),
 ('*', 'Giải 3 giai đoạn', 'Giải ba pha'),
 ('*', 'ba giai đoạn (', 'ba pha ('),
 ('*', 'với số slot mỗi luồng đã nhận ở bước 1', 'với số lượt mỗi luồng đã nhận ở Pha 1'),
 ('*', 'Chọn đường ngắn nhất', 'Chọn theo lớp, quay lui'),
 ('*', 'liệt kê tổ hợp, đường ngắn nhất.', 'liệt kê tổ hợp, tìm kiếm theo lớp có quay lui.'),
 # tham chiếu báo cáo
 ('*', 'như mục 4.3 của báo cáo', 'như mục 4.2.1 của báo cáo'),
 ('*', '(Bảng 4.6)', '(Bảng 4.8)'),
 ('*', 'β lớn: mục 4.5', 'β lớn: mục 4.3.1'),
 # lượt (đơn vị hạn ngạch)
 ('scenes', 'chỉ còn ${h.cap} slot', 'chỉ còn ${h.cap} lượt'),
 ('scenes', 'hết slot trong giờ', 'hết lượt trong giờ'),
 ('scenes', 'số slot từng giờ', 'số lượt từng giờ'),
 ('scenes', '${h.cap} slot`', '${h.cap} lượt`'),
 ('scenes', 'Màn 2 · Pha 1: chia slot cho từng luồng', 'Màn 2 · Pha 1: chia lượt cho từng luồng'),
 ('scenes', 'Chia ${run.results[0].trace[0].SC} slot của', 'Chia ${run.results[0].trace[0].SC} lượt của'),
 ('scenes', 'chọn cách chia tổng số slot sao cho', 'chọn cách chia tổng số lượt sao cho'),
 ('scenes', 'Hai cách chia tổng số slot cho hai luồng', 'Hai cách chia tổng số lượt cho hai luồng'),
 ('scenes', 'liệt kê các cách chia slot qua từng giờ', 'liệt kê các cách chia lượt qua từng giờ'),
 ('scenes', 'Các cách chia slot của từng luồng', 'Các cách chia lượt của từng luồng'),
 ('scenes', '${c.A_w} slot`', '${c.A_w} lượt`'),
 ('scenes', 'Mỗi ô: số slot giờ 1', 'Mỗi ô: số lượt giờ 1'),
 ('scenes', '/${c} slot`', '/${c} lượt`'),
 ('scenes', '${scn.capacities[t]} slot`', '${scn.capacities[t]} lượt`'),
 ('scenes', "text: 'Slot mỗi giờ'", "text: 'Lượt mỗi giờ'"),
 ('proof', 'cách chia ${sp.SC} slot', 'cách chia ${sp.SC} lượt'),
 ('proof', 'Mỗi dòng là một cách chia slot', 'Mỗi dòng là một cách chia lượt'),
 ('proof', 'Các cách chia slot cho hai luồng', 'Các cách chia lượt cho hai luồng'),
 ('proof', "sub: 'Chia slot cho từng luồng'", "sub: 'Chia lượt cho từng luồng'"),
 ('proof', '${t1.SC} slot cần chia', '${t1.SC} lượt cần chia'),
 ('proof', 'không tự đổi số slot', 'không tự đổi số lượt'),
 ('proof', 'tổng slot mỗi giờ', 'tổng số lượt mỗi giờ'),
 ('proof', 'Tổng slot mỗi giờ', 'Tổng số lượt mỗi giờ'),
 ('proof', 'kế hoạch chia slot', 'kế hoạch chia lượt'),
 ('tsn', 'Slot trong kỳ chia đều; mỗi nhóm được tối đa K slot', 'Các mốc trong kỳ chia đều; mỗi nhóm được tối đa K lượt'),
 ('tsn', 'không được slot nào', 'không được lượt nào'),
 ('app', 'bảng slot theo từng nhóm', 'bảng mốc tiếp nhận theo từng nhóm'),
 # mốc tiếp nhận (điểm thời gian)
 ('scenes', 'mỗi chuyến vào đúng một slot', 'mỗi chuyến vào đúng một mốc tiếp nhận'),
 ('scenes', 'là các slot, mỗi slot rộng τ/q phút', 'là các mốc tiếp nhận, hai mốc liền nhau cách τ/q phút'),
 ('scenes', 'cách xếp chuyến vào slot', 'cách xếp chuyến vào mốc'),
 ('scenes', 'chuyến vào slot theo thứ tự đến', 'chuyến vào mốc theo thứ tự đến'),
 ('scenes', '// Vạch slot (Eq.8: τ/q phút một slot)', '// Vạch mốc tiếp nhận (Eq.8: τ/q phút một mốc)'),
 ('race', 'khoảng cách thời gian giữa hai slot', 'khoảng cách thời gian giữa hai mốc tiếp nhận'),
 ('race', 'theo từng slot;', 'theo từng mốc;'),
 ('live_html', 'cách nhau đúng khoảng giữa hai slot', 'cách nhau đúng khoảng giữa hai mốc tiếp nhận'),
 ('live_html', '>Slot</button>', '>Mốc</button>'),
 ('live_html', 'Bảng slot theo từng nhóm', 'Bảng mốc tiếp nhận theo từng nhóm'),
 ('live_html', 'slot hết hạn không ai dùng', 'mốc hết hạn không ai dùng'),
 ('live_html', 'Mỗi vạch là một slot do', 'Mỗi vạch là một mốc tiếp nhận do'),
 ('live_html', 'Bảng slot theo nhóm và thời gian', 'Bảng mốc tiếp nhận theo nhóm và thời gian'),
 ('live_html', 'Chưa chọn slot.', 'Chưa chọn mốc.'),
 ('live_js', 'Chưa chọn slot.', 'Chưa chọn mốc.'),
 ('live_js', "'slot cấp / năng lực của kỳ '", "'lượt cấp / năng lực của kỳ '"),
 ('live_js', 'cách nhau đúng khoảng giữa hai slot', 'cách nhau đúng khoảng giữa hai mốc tiếp nhận'),
 ('live_js', '/* ---------- slot board ---------- */', '/* ---------- bảng mốc tiếp nhận ---------- */'),
 ('live_js', '· slot ${s.k + 1}/${q} của kỳ', '· mốc ${s.k + 1}/${q} của kỳ'),
 ('live_js', 'Slot không dùng sẽ mất', 'Mốc không dùng sẽ mất'),
 ('live_js', 'Chia tổng slot cho từng nhóm', 'Chia tổng số lượt cho từng nhóm'),
 ('live_js', 'có ${tot} slot (${X} + ${X})', 'có ${tot} lượt (${X} + ${X})'),
 ('live_js', 'không vượt ${X} slot', 'không vượt ${X} lượt'),
 ('live_js', 'tổng slot ở Pha 1', 'tổng số lượt ở Pha 1'),
 ('live_js', 'cấp 0 slot cho', 'cấp 0 lượt cho'),
 ('live_js', 'quy hoạch động chia tổng slot,', 'quy hoạch động chia tổng số lượt,'),
 ('live_js', 'slot Eq.(8),', 'mốc tiếp nhận Eq.(8),'),
 ('live_js', 'MIT (Eq.5) và độ dài slot (Eq.8)', 'MIT (Eq.5) và khoảng cách giữa hai mốc (Eq.8)'),
 ('live_js', '<th>Slot, phút</th>', '<th>Khoảng cách hai mốc, phút</th>'),
 ('server', 'Chi phí mỗi phút chờ của từng chuyến', 'Đơn giá chi phí chậm chuyến mỗi phút của từng chuyến'),
 # test
 ('t_story', 'giảm chi phí chờ', 'giảm chi phí điều tiết'),
 ('t_story', 'Chi phí mỗi phút chờ của từng chuyến', 'Đơn giá chi phí chậm chuyến mỗi phút của từng chuyến'),
 ('t_story', 'tổng slot mỗi giờ', 'tổng số lượt mỗi giờ'),
 ('t_story', 'như mục 4.3 của báo cáo', 'như mục 4.2.1 của báo cáo'),
 ('t_story', 'về chi phí chờ', 'về chi phí điều tiết'),
 ('t_story', 'kỳ hết hàng chờ', 'kỳ hết tồn đọng'),
 ('t_sweep', 'G4 chờ trung bình', 'G4 có độ chậm trung bình'),
]
WEB = [k for k in FILES if not k.startswith('t_') and k != 'server']
log = []
for who, old, new in R:
    if old == new: continue
    tg = WEB if who == '*' else [who]
    n = 0
    for k in tg:
        c = txt[k].count(old)
        if c: txt[k] = txt[k].replace(old, new); n += c
    log.append((n, who, old))
miss = [(w, o) for n, w, o in log if n == 0]
for n, w, o in log: print(f'{n:3d}  {w:9s}  {o}')
print('KHÔNG KHỚP:', len(miss))
for m in miss: print('   ', m)
if '--write' in sys.argv:
    for k, p in FILES.items(): p.write_text(txt[k], encoding='utf-8')
    print('đã ghi')
