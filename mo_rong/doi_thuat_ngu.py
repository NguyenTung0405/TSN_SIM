"""Đổi thuật ngữ hiển thị trên web cho khớp báo cáo (16/11/2026): sector → phân khu, phương pháp/cách đối chứng → phương án,
quota → hạn ngạch, paper → bài báo. Chỉ đổi chữ trong chuỗi hiển thị; không đụng tên biến, class, id. Chạy một lần."""
import io, re, sys
JS = ['emit_site/web/story/app.js','emit_site/web/story/derive.js','emit_site/web/story/proof.js','emit_site/web/story/race.js',
      'emit_site/web/story/s06.js','emit_site/web/story/scenes.js','emit_site/web/story/summary.js','emit_site/web/story/tsn.js','tsn_live/web/app.js']
HTML = ['emit_site/web/index.html','emit_site/web/s06.html','tsn_live/web/index.html']
PHRASES = [('Hai cách đối chứng','Hai phương án đối chứng'),('hai cách đối chứng','hai phương án đối chứng'),
           ('Cách đối chứng','Phương án đối chứng'),('cách đối chứng','phương án đối chứng'),
           ('Phương pháp','Phương án'),('phương pháp','phương án'),('các cách khác','các phương án khác'),
           ('nhóm đối chứng','nhóm tính chi phí'),('Cách còn lại','Đối chứng tốt hơn'),('cách còn lại','đối chứng tốt hơn'),
           ('Ta tính','Nhóm tính'),('ta tính','nhóm tính'),('Ta dựng','Nhóm dựng'),('của ta ','của nhóm ')]
WORDS = [('Sector','Phân khu'),('sector','phân khu'),('Quota','Hạn ngạch'),('quota','hạn ngạch'),('paper','bài báo')]
LIT = re.compile(r"'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"|`(?:\\.|[^`\\])*`")
def words(text):
    for a, b in WORDS:
        text = re.sub(r"(?<![\w.#$\-/'\"=])" + a + r"(?![\w\-=(\[])", b, text)
    return text
def in_literal(m):
    s = m.group(0)
    if not re.search(r'[^\x00-\x7f]', s): return s          # chỉ chuỗi có chữ tiếng Việt
    q, body = s[0], s[1:-1]
    if q != '`': return q + words(' ' + body)[1:] + q if body else s
    parts = body.split('${'); out = [words(' ' + parts[0])[1:] if parts[0] else parts[0]]
    for p in parts[1:]:
        i = p.find('}')
        out.append(p if i < 0 else p[:i + 1] + words(p[i + 1:]))
    return q + '${'.join(out) + q
n = 0
for f in JS + HTML:
    s = io.open(f, encoding='utf-8').read(); o = s
    for a, b in PHRASES: s = s.replace(a, b)
    if f.endswith('.js'): s = LIT.sub(in_literal, s)
    else: s = re.sub(r'>([^<]+)<', lambda m: '>' + words(m.group(1)) + '<', s)
    if s != o:
        ol, nl = o.split('\n'), s.split('\n')
        for x, y in zip(ol, nl):
            if x != y: n += 1
        if '--ghi' in sys.argv: io.open(f, 'w', encoding='utf-8', newline='').write(s)
        else:
            for x, y in zip(ol, nl):
                if x != y and re.search(r'[Ss]ector|[Qq]uota|paper', x):
                    for m in re.finditer(r'.{0,28}(?:hạn ngạch|phân khu|Phân khu|Hạn ngạch|bài báo).{0,22}', y):
                        if m.group(0) not in x: print(f.split('/')[-1], '|', m.group(0))
print('dòng đổi:', n)
