// Chặng "Chứng minh": bốn màn kiểm tra E-MIT làm đúng. Mọi con số đến từ bộ giải (ctx.proof.*.run),
// bảng của paper (ctx.proof.paper) hoặc file vét cạn (ctx.proof.oracle). Không có số nào viết sẵn trong hình.
import { el, html, canvas, reduced, W, H } from './draw.js';
import { METHODS, nf, method, enumerateSplits, oracleOf, emptyCandidatePhase, paperCompare, oracleRows, huangSim, clock } from './derive.js';

const laneColor = i => (i === 0 ? 'var(--lane-a)' : 'var(--lane-b)');
const laneName = i => 'Luồng ' + String.fromCharCode(65 + i);
const later = (fn, ms, timers) => { const t = setTimeout(fn, reduced() ? 0 : ms); timers.push(t); };
const pctText = (v, d = 1) => nf(v * 100, d) + '%';
const gapText = v => pctText(v, v < 0.01 ? 2 : v < 0.1 ? 1 : 0);

function text(svg, x, y, s, cls, extra = {}) {
  return svg.appendChild(el('text', { x, y, class: cls, text: s, ...extra }));
}

function missing(stage, what) {
  stage.appendChild(html('div', { class: 'note error' }, html('p', { text: 'Chưa tải được ' + what + '. Có thể bạn đang mở một cửa sổ lệnh cũ: hãy đóng nó rồi mở lại bằng MO_WEB_E_MIT.cmd và dùng đúng địa chỉ nó in ra.' })));
}

/* ───────── Màn 7 · Kiểm bằng tay ───────── */
const s7 = {
  id: 'proof-hand', ask: 'Bộ giải có làm đúng thuật toán không?', src: 'live',
  title: ({ proof }) => {
    const sp = proof && proof.hand && enumerateSplits(proof.hand.run);
    if (!sp) return 'Kiểm bằng tay trên ví dụ nhỏ';
    return sp.chosenIsBest
      ? `Thử hết ${sp.rows.length} cách chia ${sp.SC} lượt: E-MIT chọn đúng cách rẻ nhất theo chi phí pha 1`
      : `Thử hết ${sp.rows.length} cách chia ${sp.SC} lượt: E-MIT không chọn cách rẻ nhất theo chi phí pha 1`;
  },
  caption: ({ proof }) => {
    const f = proof && proof.hand && proof.hand.scn.flights.length;
    return f ? `Ví dụ ${f} chuyến, hai luồng, một giờ suy giảm. Đủ nhỏ để tự cộng lại bằng tay.` : '';
  },
  detail: ({ proof }) => {
    const sp = proof && proof.hand && enumerateSplits(proof.hand.run);
    if (!sp) return '';
    return 'Mỗi dòng là một cách chia lượt. Chi phí của từng luồng lấy từ bảng giá trị của quy hoạch động (pha 1); cộng hai luồng ra tổng ở cuối dòng. '
      + 'Đây là chi phí thay thế của pha 1, không phải chi phí cuối cùng của lịch.'
      + (sp.consistent ? ' Tổng của cách được chọn trùng chi phí thay thế bộ giải báo.' : ' Cảnh báo: tổng của cách được chọn không trùng chi phí thay thế bộ giải báo.');
  },
  mount({ proof }, stage, controls, timers) {
    const hand = proof && proof.hand;
    const sp = hand && enumerateSplits(hand.run);
    if (!sp) return missing(stage, 'ví dụ kiểm bằng tay');
    const svg = canvas('Các cách chia lượt cho hai luồng và chi phí của từng cách');
    // chú giải
    [0, 1].forEach(i => {
      svg.appendChild(el('circle', { cx: 52 + i * 130, cy: 36, r: 9, fill: laneColor(i) }));
      text(svg, 68 + i * 130, 41, sp.names[i] ? laneName(i) : laneName(i), 't-sub');
    });
    text(svg, 330, 41, 'Chi phí (pha 1)', 't-sub');
    const rows = [...sp.rows].sort((a, b) => b.alloc[0] - a.alloc[0]);
    const maxTotal = Math.max(...rows.map(r => r.total));
    const rowH = 84, y0 = 64, bx = 330, bw = 330;
    const gap = Math.min(30, 230 / Math.max(1, sp.SC));
    const bars = [];
    rows.forEach((r, k) => {
      const cy = y0 + k * rowH + 30;
      const g = el('g', { class: 'split-row' + (r.chosen ? ' chosen' : '') });
      g.appendChild(el('rect', { x: 20, y: cy - 36, width: 920, height: 72, rx: 14, class: 'row-box' }));
      for (let s = 0; s < sp.SC; s++)
        g.appendChild(el('circle', { cx: 56 + s * gap, cy, r: 11, fill: laneColor(s < r.alloc[0] ? 0 : 1) }));
      const w = Math.max(6, (r.total / maxTotal) * bw);
      const bar = el('rect', { x: bx, y: cy - 15, width: w, height: 30, rx: 8, class: 'bar ' + (r.chosen ? 'emit best' : 'neutral') });
      bar.style.transformOrigin = `${bx}px ${cy}px`;
      bar.style.transform = 'scaleX(0)'; bar.style.transition = 'transform .6s ease ' + (reduced() ? 0 : k * 120) + 'ms';
      bars.push(bar); g.appendChild(bar);
      text(g, bx + w + 12, cy - 4, nf(r.total, 1), 't-metric');
      text(g, bx + w + 12, cy + 16, `${nf(r.parts[0], 1)} + ${nf(r.parts[1], 1)}`, 't-sub');
      if (r.chosen) {
        g.appendChild(el('rect', { x: 800, y: cy - 14, width: 124, height: 28, rx: 14, class: 'pill-emit' }));
        text(g, 862, cy + 5, '✓ E-MIT chọn', 't-pilltext', { 'text-anchor': 'middle' });
      }
      svg.appendChild(g);
    });
    // Máy kiểm độc lập
    const o = oracleOf(hand.run);
    const yv = y0 + rows.length * rowH + 14;
    let msg, ok = null;
    if (o && o.status === 'pass' && o.optimal === true) { msg = `Máy kiểm độc lập liệt kê đủ ${o.matrices} cách: E-MIT bằng tối ưu.`; ok = true; }
    else if (o && o.status === 'pass' && o.optimal === false) { msg = `Máy kiểm độc lập liệt kê đủ ${o.matrices} cách: E-MIT lệch tối ưu ${nf(o.gap, 2)}.`; ok = false; }
    else msg = 'Máy kiểm độc lập chưa đủ chứng cứ tối ưu toàn cục cho ví dụ này.';
    const vy = Math.min(yv, H - 34);
    svg.appendChild(el('rect', { x: 20, y: vy - 22, width: 920, height: 40, rx: 20, class: 'verdict' + (ok === true ? ' pass' : ok === false ? ' fail' : '') }));
    text(svg, 480, vy + 5, (ok === true ? '✓ ' : ok === false ? '✕ ' : '') + msg, 't-verdict', { 'text-anchor': 'middle' });
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleX(1)'; }), 150, timers);
  },
};

/* ───────── Màn 8 · Ca biên (Hình 6) ───────── */
const s8 = {
  ask: 'Ca đặc biệt có được xử lý đúng không?', src: 'live',
  title: ({ proof }) => {
    const e = proof && proof.baffle && emptyCandidatePhase(proof.baffle.run);
    return e ? 'Khi tập ứng viên của thuật toán rỗng, E-MIT dừng lại thay vì tự nghĩ ra lời giải'
      : 'Ca biên: tập ứng viên của thuật toán rỗng';
  },
  caption: () => 'Ca cố ý tạo, phân khu đóng cửa suốt 3 giờ, để kiểm tra trường hợp tập ứng viên rỗng ở Hình 6 của bài báo.',
  detail: ({ proof }) => {
    const s = proof && proof.baffle && proof.baffle.scn;
    return s && s.note ? 'Ghi chú của kịch bản: ' + s.note : '';
  },
  mount({ proof }, stage, controls, timers) {
    const b = proof && proof.baffle;
    const e = b && emptyCandidatePhase(b.run);
    if (!b || !e) return missing(stage, 'ca biên');
    const em = method(b.run, 'E-MIT');
    const t1 = em.trace.find(t => t.phase === 1), t2 = em.trace.find(t => t.phase === 2);
    const svg = canvas('Ba pha của E-MIT, pha hai không có ứng viên nên dừng');
    const bx = [30, 350, 670], bw = 260, by = 40, bh = 150;
    const boxes = [
      { name: 'Pha 1', sub: 'Chia lượt cho từng luồng', state: 'ok', big: `${t1.SC} lượt cần chia`, note: 'quy hoạch động chạy xong' },
      { name: 'Pha 2', sub: 'Liệt kê các cách chia', state: 'bad', big: '0 cách hợp lệ', note: t2.corridors.map(c => c.corridor).join(', ') + ' đều rỗng' },
      { name: 'Pha 3', sub: 'Chọn theo lớp, quay lui', state: 'idle', big: 'không chạy', note: 'không có gì để chọn' },
    ];
    boxes.forEach((B, i) => {
      const g = el('g', { class: 'phase ' + B.state });
      g.appendChild(el('rect', { x: bx[i], y: by, width: bw, height: bh, rx: 16, class: 'phase-box' }));
      text(g, bx[i] + 18, by + 32, B.name, 't-group');
      text(g, bx[i] + 18, by + 54, B.sub, 't-sub');
      text(g, bx[i] + 18, by + 100, (B.state === 'ok' ? '✓ ' : B.state === 'bad' ? '✕ ' : '— ') + B.big, 't-phase-big');
      text(g, bx[i] + 18, by + 128, B.note, 't-sub');
      svg.appendChild(g);
      if (i < 2) svg.appendChild(el('path', { d: `M ${bx[i] + bw + 8} ${by + bh / 2} H ${bx[i + 1] - 8}`, class: 'arrow' + (i === 1 ? ' dim' : '') }));
    });
    // Hai phương án còn lại vẫn tạo được lịch
    text(svg, 30, 244, 'Hai phương án còn lại vẫn tính ra một lịch:', 't-group');
    [['Rate-based', 'rate'], ['Need-based', 'need']].forEach(([key, cls], i) => {
      const m = method(b.run, key), x = 30 + i * 450;
      const ok = m.status === 'ok' && m.metrics;
      svg.appendChild(el('rect', { x, y: 262, width: 430, height: 96, rx: 14, class: 'card-box' }));
      text(svg, x + 18, 292, key === 'Need-based' ? 'Need-based*' : key, 't-method ' + cls);
      text(svg, x + 18, 324, ok ? `Chi phí điều tiết ${nf(m.metrics.cost, 0)}` : 'không có lịch', 't-metric');
      text(svg, x + 18, 346, ok ? 'nhưng lịch này nằm ngoài tập lời giải của bài báo' : '', 't-sub');
    });
    text(svg, 30, 396, 'E-MIT báo "tập ứng viên rỗng", không tự đổi số lượt. Điều này không có nghĩa bài toán vô nghiệm.', 't-sub');
    stage.appendChild(svg);
  },
};

/* ───────── Chặng "Tái lập Huang" · đầu vào của tác giả ───────── */
const corCls = i => 'cor-' + (i % 4);
const hours = n => nf(n, 0) + ' giờ';

const h1 = {
  ask: 'Đầu vào trong bài báo của Huang là gì?', src: 'live',
  title: ({ proof }) => {
    const h = proof && proof.huang;
    if (!h) return 'Tái lập: ca Bắc Kinh của Huang';
    const s = huangSim(h.scn, h.run);
    const first = s.arrivals[0].reduce((a, b) => a + b, 0);
    return `Ca của Huang: ${s.total} chuyến, giờ đầu đến ${first} chuyến mà phân khu chỉ nhận ${s.cap[0]}`;
  },
  caption: () => 'Số chuyến mỗi hành lang theo Bảng 4 của bài báo. Từng chuyến là dữ liệu tổng hợp dựng theo số đếm đó.',
  detail: ({ proof }) => {
    const h = proof && proof.huang;
    if (!h) return '';
    const s = huangSim(h.scn, h.run);
    return `Cột là số chuyến đến mỗi giờ, chia theo hành lang. Vạch đứt là số chuyến phân khu nhận được mỗi giờ (năng lực Cₜ): ${s.cap.map(c => nf(c, 0)).join(', ')} chuyến/giờ. `
      + `Hai giờ đầu bị giảm (so với ${nf(s.normal, 0)} bình thường), các chuyến dư phải chờ. Bốn hành lang có tốc độ bình thường ${h.scn.corridors.map(c => `${c.id} ${nf(c.normal, 0)}`).join(', ')} chuyến/giờ.`;
  },
  mount({ proof }, stage, controls, timers) {
    const h = proof && proof.huang;
    if (!h) return missing(stage, 'ca Huang');
    const s = huangSim(h.scn, h.run);
    const svg = canvas('Số chuyến đến theo giờ và hành lang, so với năng lực của phân khu');
    const x0 = 70, step = 140, bw = 60, yb = 330, vmax = Math.max(60, ...s.arrivals.map(a => a.reduce((x, y) => x + y, 0)), s.normal);
    const sc = v => (v / vmax) * 250;
    [0, 20, 40, 60].filter(v => v <= vmax).forEach(v => {
      svg.appendChild(el('line', { x1: x0 - 8, x2: x0 + step * s.P, y1: yb - sc(v), y2: yb - sc(v), class: 'grid' }));
      text(svg, x0 - 14, yb - sc(v) + 5, String(v), 't-axis', { 'text-anchor': 'end' });
    });
    const bars = [];
    s.arrivals.forEach((a, p) => {
      const cx = x0 + step * p + step / 2;
      let acc = 0;
      a.forEach((n, k) => {
        if (!n) return;
        const r = el('rect', { x: cx - bw / 2, y: yb - sc(acc + n), width: bw, height: sc(n), class: 'seg ' + corCls(k) });
        r.style.transformOrigin = `${cx}px ${yb}px`; r.style.transform = 'scaleY(0)';
        r.style.transition = 'transform .5s ease ' + (reduced() ? 0 : p * 90) + 'ms';
        bars.push(r); svg.appendChild(r); acc += n;
      });
      const tot = a.reduce((x, y) => x + y, 0);
      text(svg, cx, yb - sc(tot) - 8, String(tot), 't-num', { 'text-anchor': 'middle' });
      text(svg, cx, yb + 22, clock(h.scn, p * 60), 't-axis', { 'text-anchor': 'middle' });
      const reducedHour = s.cap[p] < s.normal;
      const yc = yb - sc(s.cap[p]);
      svg.appendChild(el('line', { x1: x0 + step * p + 8, x2: x0 + step * (p + 1) - 8, y1: yc, y2: yc, class: 'capline' + (reducedHour ? ' cut' : '') }));
      text(svg, cx + bw / 2 + 6, yc - 7, 'nhận ' + s.cap[p], 't-cap' + (reducedHour ? ' cut' : ''), { 'text-anchor': 'start' });   // bên phải cột, không đè lên cột
    });
    // chú giải
    s.corridors.forEach((id, k) => {
      const x = 70 + k * 150;
      svg.appendChild(el('rect', { x, y: 396, width: 18, height: 18, rx: 4, class: 'seg ' + corCls(k) }));
      text(svg, x + 26, 411, id, 't-sub');
    });
    text(svg, 70 + 4 * 150, 411, '- - vạch đứt: phân khu nhận mỗi giờ', 't-sub');
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

/* ───────── Chặng "Tái lập Huang" · chạy mô phỏng theo từng giờ ───────── */
const h2 = {
  ask: 'Chạy lại ca của Huang thì ra sao?', src: 'live',
  title: ({ proof }) => {
    const h = proof && proof.huang;
    if (!h) return 'Chạy mô phỏng ca Huang theo từng giờ';
    const s = huangSim(h.scn, h.run);
    return `Chạy ca Huang theo từng giờ: chuyến chờ dồn ở ${s.methods[0].peakHour + 1 <= 2 ? 'hai giờ đầu' : 'giờ ' + (s.methods[0].peakHour + 1)}, rồi tan dần`;
  },
  caption: ({ proof }) => {
    const h = proof && proof.huang;
    if (!h) return '';
    const s = huangSim(h.scn, h.run);
    const e = s.methods[0];
    return `Cả ba phương án phục vụ đủ ${e.served} chuyến. Chi phí điều tiết: ${s.methods.map(m => `${m.key}${m.key === 'Need-based' ? '*' : ''} ${nf(m.finalCost, 0)}`).join(' · ')}.`;
  },
  detail: ({ proof }) => {
    const h = proof && proof.huang;
    if (!h) return '';
    const s = huangSim(h.scn, h.run);
    const bad = s.methods.filter(m => !m.costMatches).map(m => m.key);
    return 'Mỗi ô là một giờ của một phương án. Cột đặc: số chuyến cất cánh trong giờ, xếp theo hành lang. Cột xám: chuyến còn chờ cuối giờ. Vạch đứt: số chuyến phân khu nhận mỗi giờ (năng lực Cₜ). '
      + 'Chi phí tích lũy cộng chi phí từng chuyến theo giờ cất cánh. '
      + (bad.length ? 'Cảnh báo: tổng theo giờ của ' + bad.join(', ') + ' không trùng chi phí bộ giải báo.' : 'Tổng theo giờ trùng đúng chi phí bộ giải báo cho cả ba phương án.');
  },
  mount({ proof }, stage, controls, timers) {
    const h = proof && proof.huang;
    if (!h) return missing(stage, 'ca Huang');
    const s = huangSim(h.scn, h.run);
    const svg = canvas('Mô phỏng ca Huang theo từng giờ cho ba phương án');
    const x0 = 140, step = 135, rowY = [60, 170, 280], rowH = 108, base = 96;
    const vmax = Math.max(60, ...s.methods.flatMap(m => m.rows.flatMap(r => [r.total, r.backlog])));
    const sc = v => (v / vmax) * 84;
    const cols = [];   // mỗi giờ: các phần tử cần hiện khi giờ đó đã chạy
    for (let p = 0; p < s.P; p++) cols.push([]);
    // đầu cột: giờ và năng lực
    for (let p = 0; p < s.P; p++) {
      const cx = x0 + step * p;
      svg.appendChild(el('rect', { x: cx + 2, y: 26, width: step - 4, height: 340, rx: 10, class: 'col-hi', 'data-p': p }));
      text(svg, cx + step / 2, 20, clock(h.scn, p * 60), 't-axis', { 'text-anchor': 'middle' });
    }
    const costEls = [];
    s.methods.forEach((m, mi) => {
      const y = rowY[mi];
      text(svg, 12, y + 28, m.key + (m.key === 'Need-based' ? '*' : ''), 't-method ' + m.cls);
      const cost = text(svg, 12, y + 56, '0', 't-metric');
      costEls.push(cost);
      text(svg, 12, y + 76, 'chi phí cộng dồn', 't-sub');
      svg.appendChild(el('line', { x1: x0, x2: x0 + step * s.P, y1: y + rowH - 6, y2: y + rowH - 6, class: 'sep' }));
      m.rows.forEach((r, p) => {
        const cx = x0 + step * p, g = el('g', { class: 'cell' });
        const by = y + base;
        let acc = 0;
        r.released.forEach((n, k) => {
          if (!n) return;
          g.appendChild(el('rect', { x: cx + 22, y: by - sc(acc + n), width: 40, height: sc(n), class: 'seg ' + corCls(k) }));
          acc += n;
        });
        g.appendChild(el('rect', { x: cx + 72, y: by - sc(r.backlog), width: 28, height: Math.max(0, sc(r.backlog)), class: 'seg queue' }));
        text(g, cx + 42, by - sc(r.total) - 6, String(r.total), 't-num', { 'text-anchor': 'middle' });
        text(g, cx + 86, by - sc(r.backlog) - 6, String(r.backlog), 't-num dim', { 'text-anchor': 'middle' });
        g.setAttribute('data-p', p);
        svg.appendChild(g);
        cols[p].push(g);
      });
      // vạch năng lực theo giờ (hiện cùng ô)
      m.rows.forEach((r, p) => {
        const cx = x0 + step * p, yc = y + base - sc(r.cap);
        const ln = el('line', { x1: cx + 14, x2: cx + 108, y1: yc, y2: yc, class: 'capline cell' + (r.cap < s.normal ? ' cut' : '') });
        ln.setAttribute('data-p', p);
        svg.appendChild(ln); cols[p].push(ln);
      });
    });
    // chú giải
    s.corridors.forEach((id, k) => {
      const x = 12 + k * 100;
      svg.appendChild(el('rect', { x, y: 396, width: 16, height: 16, rx: 4, class: 'seg ' + corCls(k) }));
      text(svg, x + 22, 410, id, 't-sub');
    });
    svg.appendChild(el('rect', { x: 430, y: 396, width: 16, height: 16, rx: 4, class: 'seg queue' }));
    text(svg, 452, 410, 'chuyến còn chờ cuối giờ', 't-sub');
    svg.appendChild(el('line', { x1: 610, x2: 640, y1: 404, y2: 404, class: 'capline' }));
    text(svg, 648, 410, 'số chuyến phân khu nhận (cam: giờ bị giảm)', 't-sub');
    stage.appendChild(svg);

    let hour = -1, playing = false;
    const hi = [...svg.querySelectorAll('.col-hi')];
    function render() {
      cols.forEach((els, p) => els.forEach(e => e.classList.toggle('in', p <= hour)));
      hi.forEach((r, p) => r.classList.toggle('now', p === hour));
      s.methods.forEach((m, mi) => { costEls[mi].textContent = hour < 0 ? '0' : nf(m.cum[hour], 0); });
      btnPlay.textContent = playing ? '❚❚ Dừng' : (hour >= s.P - 1 ? '↺ Chạy lại' : '▶ Chạy');
      btnStep.disabled = hour >= s.P - 1;
      live_(hour < 0 ? 'Chưa chạy' : `Đã chạy tới ${clock(h.scn, hour * 60)}`);
    }
    function tick() {
      if (!playing) return;
      if (hour >= s.P - 1) { playing = false; render(); return; }
      hour++; render();
      later(tick, 1000, timers);
    }
    const btnPlay = html('button', { class: 'btn', type: 'button', text: '▶ Chạy' });
    const btnStep = html('button', { class: 'btn ghost', type: 'button', text: 'Giờ tiếp →' });
    btnPlay.addEventListener('click', () => {
      if (playing) { playing = false; render(); return; }
      if (hour >= s.P - 1) hour = -1;
      playing = true; render(); tick();
    });
    btnStep.addEventListener('click', () => { playing = false; if (hour < s.P - 1) hour++; render(); });
    controls.append(btnPlay, btnStep);
    if (reduced()) { hour = s.P - 1; render(); }
    else { playing = true; render(); later(tick, 500, timers); }
  },
};
function live_(msg) { const l = document.getElementById('live'); if (l) l.textContent = msg; }

/* ───────── Màn 9 · Đối chiếu bài báo ───────── */
const s9 = {
  ask: 'Có ra đúng số của bài báo không?', src: 'live',
  title: ({ proof }) => {
    if (!proof || !proof.huang || !proof.paper) return 'Đối chiếu với Bảng 5 của bài báo';
    const c = paperCompare(proof.paper, proof.huang.run);
    return c.matches ? 'Số của E-MIT khớp Bảng 5 của bài báo'
      : c.emitFirstBoth ? `Như Bảng 5, E-MIT rẻ nhất; nhưng số tuyệt đối lệch tới ${pctText(c.maxAbsDiff, 0)}`
      : `Chưa tái lập được Bảng 5: chi phí lệch tới ${pctText(c.maxAbsDiff, 0)}`;
  },
  caption: () => 'Hai bộ dữ liệu khác nhau (bài báo không công bố từng chuyến), nên chưa thể kết luận sai số tái lập; đây chỉ là so sánh tham khảo.',
  detail: ({ proof }) => {
    if (!proof || !proof.huang || !proof.paper) return '';
    const c = paperCompare(proof.paper, proof.huang.run);
    return `Độ lệch = |chi phí nhóm tính − chi phí Bảng 5| ÷ chi phí Bảng 5, lấy phương án lệch nhiều nhất (${c.maxAbsKey}). `
      + 'Bài báo chỉ công bố số đếm chuyến theo hành lang (Bảng 4), không công bố từng chuyến. Nhóm dựng 184 chuyến có cùng số đếm, nên số tuyệt đối không so được; '
      + 'phần so được là ' + (c.capOk ? 'tổng số lượt mỗi giờ (cùng 24 và 28)' : 'tổng số lượt mỗi giờ (KHÔNG khớp)')
      + (c.emitFirstBoth ? ' và việc E-MIT có chi phí thấp nhất ở cả hai bên. ' : '. ')
      + (c.sameOrder ? 'Thứ tự ba phương án giống bài báo.' : 'Thứ tự giữa Rate-based và Need-based khác bài báo, mà hai số này của nhóm gần nhau.')
      + ' Cột ILP của bài báo không đặt lên đây vì hạn ngạch ILP có luồng vượt mức bình thường, ngoài miền hạn ngạch đang giữ.';
  },
  mount({ proof }, stage, controls, timers) {
    if (!proof || !proof.huang || !proof.paper) return missing(stage, 'ca Huang');
    const c = paperCompare(proof.paper, proof.huang.run);
    const svg = canvas('Chi phí và hạn ngạch của bài báo so với kết quả tính lại trên dữ liệu tổng hợp');
    const base = 296, maxH = 190, gx0 = 28, gw = 176;
    const vmax = Math.max(...c.rows.flatMap(r => [r.paperCost, r.ourCost]));
    const bars = [];
    c.rows.forEach((r, gi) => {
      const M = METHODS.find(m => m.key === r.key);
      const gx = gx0 + gi * gw;
      [['paper', r.paperCost, 44], ['ours', r.ourCost, 128]].forEach(([kind, v, cx], k) => {
        const h = Math.max(3, (v / vmax) * maxH);
        const rect = el('rect', { x: gx + cx - 28, y: base - h, width: 56, height: h, rx: 7, class: 'pbar ' + M.cls + (kind === 'paper' ? ' paper' : ' ours') });
        rect.style.transformOrigin = `${gx + cx}px ${base}px`;
        rect.style.transform = 'scaleY(0)'; rect.style.transition = 'transform .6s ease ' + (reduced() ? 0 : gi * 100 + k * 60) + 'ms';
        bars.push(rect); svg.appendChild(rect);
        text(svg, gx + cx, base + 22, nf(v, 0), 't-num', { 'text-anchor': 'middle' });
      });
      text(svg, gx + 86, base + 50, r.key === 'Need-based' ? 'Need-based*' : r.key, 't-method ' + M.cls, { 'text-anchor': 'middle' });
    });
    // chú giải kiểu cột
    svg.appendChild(el('rect', { x: 30, y: 22, width: 22, height: 14, rx: 4, class: 'pbar emit paper' }));
    text(svg, 60, 34, 'Bài báo (Bảng 5)', 't-sub');
    svg.appendChild(el('rect', { x: 210, y: 22, width: 22, height: 14, rx: 4, class: 'pbar emit ours' }));
    text(svg, 240, 34, 'Nhóm tính lại', 't-sub');
    text(svg, 30, 62, 'Chi phí điều tiết', 't-metric');
    // Bảng quota của E-MIT
    const em = c.rows[0];
    const qx = [610, 790], cw = 52, rh = 38, qy = 92;
    text(svg, 600, 62, 'Hạn ngạch E-MIT mỗi luồng', 't-metric');
    ['Bài báo', 'Nhóm tính'].forEach((h, t) => text(svg, qx[t] + cw, qy - 12, h, 't-sub', { 'text-anchor': 'middle' }));
    em.paperQuota.forEach((_, ri) => {
      text(svg, 600, qy + ri * rh + 25, 'COR' + (ri + 1), 't-sub', { 'text-anchor': 'end' });
    });
    [em.paperQuota, em.ourQuota].forEach((q, t) => q.forEach((row, ri) => row.forEach((v, ci) => {
      svg.appendChild(el('rect', { x: qx[t] + ci * cw, y: qy + ri * rh, width: cw - 4, height: rh - 4, rx: 6, class: 'qcell' + (em.paperQuota[ri][ci] === em.ourQuota[ri][ci] ? ' same' : '') }));
      text(svg, qx[t] + ci * cw + (cw - 4) / 2, qy + ri * rh + 24, String(v), 't-num', { 'text-anchor': 'middle' });
    })));
    const colSum = q => q[0].map((_, ci) => q.reduce((s, r) => s + r[ci], 0));
    [em.paperQuota, em.ourQuota].forEach((q, t) => colSum(q).forEach((v, ci) => {
      text(svg, qx[t] + ci * cw + (cw - 4) / 2, qy + em.paperQuota.length * rh + 20, 'Σ ' + v, 't-sub', { 'text-anchor': 'middle' });
    }));
    text(svg, 600, qy + em.paperQuota.length * rh + 44, 'Ô viền xanh: hai bên cùng giá trị', 't-sub');
    // Dải kết luận trung thực
    const items = [
      c.capOk ? '✓ Cùng tổng số lượt mỗi giờ' : '✕ Tổng số lượt mỗi giờ khác nhau',
      c.emitFirstBoth ? '✓ E-MIT thấp nhất cả hai' : '✕ E-MIT không thấp nhất',
      c.sameOrder ? '✓ Cùng thứ tự ba cách' : '≠ Rate, Need đổi chỗ',
      c.matches ? '✓ Chi phí khớp' : '✕ Chi phí chưa khớp',
    ];
    items.forEach((s, i) => {
      const x = 30 + i * 232;
      svg.appendChild(el('rect', { x, y: 372, width: 220, height: 44, rx: 12, class: 'tick-box ' + (s.startsWith('✓') ? 'good' : 'warn') }));
      text(svg, x + 110, 399, s, 't-tick', { 'text-anchor': 'middle' });
    });
    stage.appendChild(svg);
    controls.appendChild(html('a', { class: 'btn ghost', href: '/s06', text: 'Đổi năng lực, thời gian và chạy lại (S06) →' }));
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

/* ───────── Màn 10 · Vét cạn các ca Tân Sơn Nhất ───────── */
const s10 = {
  id: 'tsn-oracle', ask: 'E-MIT gần lời giải tối ưu đến đâu?', src: 'stored',
  title: ({ proof }) => {
    if (!proof || !proof.oracle) return 'Vét cạn các ca Tân Sơn Nhất';
    const o = oracleRows(proof.oracle);
    if (o.coreN && o.coreExact === o.coreN)
      return `Vét cạn ${o.rows.length} ca: E-MIT đúng tối ưu ở cả ${o.coreN} ca C = ${o.core[0]}–${o.core[1]}, ngoài dải này lệch tối đa ${pctText(o.outerMax)}`;
    return `Vét cạn ${o.rows.length} ca Tân Sơn Nhất: E-MIT đúng tối ưu ở ${o.exact} ca, lệch tối đa ${pctText(o.maxEmit)}`;
  },
  caption: ({ proof }) => {
    if (!proof || !proof.oracle) return '';
    const o = oracleRows(proof.oracle);
    return `Mỗi ca đã liệt kê ${o.allComplete ? 'đủ' : 'chưa đủ'} từ ${nf(o.minPlans, 0)} đến ${nf(o.maxPlans, 0)} kế hoạch chia lượt, không lấy mẫu.`;
  },
  detail: ({ proof }) => {
    if (!proof || !proof.oracle) return '';
    const o = oracleRows(proof.oracle);
    const parts = [];
    parts.push(`E-MIT là heuristic nên không bảo đảm tối ưu; hình này đo xem nó lệch tối ưu bao nhiêu trên ${o.rows.length} ca đã vét cạn; nền nhạt là dải năng lực của báo cáo. `
      + '"Đối chứng tốt hơn" là phương án có J nhỏ hơn trong Rate-based và Need-based*.');
    if (o.emitWorse.length) parts.push(`Ở ${o.emitWorse.join(', ')}, đối chứng tốt hơn lại gần tối ưu hơn E-MIT.`);
    if (o.staleCount) parts.push(o.recheckOk
      ? `${o.staleCount} ca được vét cạn bằng mã cũ chỉ khác ở chuỗi chữ; đã tính lại E-MIT và nghiệm tối ưu lưu sẵn bằng mã hiện tại, đều khớp.`
      : `${o.staleCount} ca được vét cạn bằng mã khác mã hiện tại và chưa có bản tính lại khớp.`);
    return parts.join(' ');
  },
  mount({ proof }, stage, controls, timers) {
    if (!proof || !proof.oracle) return missing(stage, 'kết quả vét cạn');
    const o = oracleRows(proof.oracle);
    const n = o.rows.length;
    const svg = canvas('Độ lệch so với phương án tối ưu của E-MIT và của đối chứng tốt hơn trong từng ca vét cạn');
    const x0 = 150, x1 = 936, cw = (x1 - x0) / n, bw = Math.min(40, cw - 14);
    const tops = [{ y: 40, h: 120, key: 'emitGap', cls: 'emit', label: 'E-MIT', sub: 'lệch so với tối ưu' },
                  { y: 214, h: 120, key: 'baseGap', cls: 'other', label: 'Đối chứng tốt hơn', sub: 'lệch so với tối ưu' }];
    const bars = [];
    // nền nhạt: dải năng lực trình bày trong báo cáo
    o.rows.forEach((r, i) => { if (r.capacity >= o.core[0] && r.capacity <= o.core[1])
      svg.appendChild(el('rect', { x: x0 + cw * i + 2, y: 34, width: cw - 4, height: 356, rx: 8, class: 'core-band' })); });
    tops.forEach((T, ti) => {
      const vmax = Math.max(...o.rows.map(r => Math.max(0, r[T.key])), 1e-9) * 1.12;
      text(svg, 20, T.y + 24, T.label, 't-method ' + T.cls);
      text(svg, 20, T.y + 46, T.sub, 't-sub');
      text(svg, 20, T.y + 68, 'trục 0 – ' + gapText(vmax), 't-sub');
      svg.appendChild(el('line', { x1: x0, x2: x1, y1: T.y + T.h, y2: T.y + T.h, class: 'sep' }));
      o.rows.forEach((r, i) => {
        const v = Math.max(0, r[T.key]), h = v < 1e-9 ? 0 : Math.max(3, (v / vmax) * (T.h - 22));
        const cx = x0 + cw * i + cw / 2;
        if (h) {
          const rect = el('rect', { x: cx - bw / 2, y: T.y + T.h - h, width: bw, height: h, rx: 5, class: 'bar ' + T.cls + ' best' });
          rect.style.transformOrigin = `${cx}px ${T.y + T.h}px`;
          rect.style.transform = 'scaleY(0)'; rect.style.transition = 'transform .6s ease ' + (reduced() ? 0 : i * 40) + 'ms';
          bars.push(rect); svg.appendChild(rect);
        } else {
          svg.appendChild(el('circle', { cx, cy: T.y + T.h - 5, r: 5, class: 'zero-dot ' + T.cls }));
        }
        text(svg, cx, T.y + T.h - h - (h ? 8 : 20), v < 1e-9 ? '0' : gapText(v), 't-num', { 'text-anchor': 'middle' });
      });
    });
    // nhãn ca và dấu ◆ ở ca mà đối chứng tốt hơn tốt hơn E-MIT
    o.rows.forEach((r, i) => {
      const cx = x0 + cw * i + cw / 2;
      text(svg, cx, 362, r.scenario, 't-axis t-axis-lg', { 'text-anchor': 'middle' });
      text(svg, cx, 382, String(r.capacity), 't-axis t-axis-lg', { 'text-anchor': 'middle' });
      if (o.emitWorse.includes(r.id)) text(svg, cx, 402, '◆', 't-diamond', { 'text-anchor': 'middle' });
    });
    text(svg, 20, 362, 'Kịch bản', 't-sub');
    text(svg, 20, 382, 'Năng lực', 't-sub');
    if (o.emitWorse.length) text(svg, 20, 428, '◆ ở ca này, đối chứng tốt hơn gần tối ưu hơn E-MIT', 't-sub');
    stage.appendChild(svg);
    // Đường truy vết: bảng số từng ca (cùng dữ liệu với hình)
    const crit = o.rows[0];
    const tbl = html('div', { class: 'otable-wrap', hidden: '' },
      html('p', { class: 'otable-note', text: `Tối ưu = J = ${nf(crit.alpha, 0)}·Chi phí + ${nf(crit.beta, 0)}·L nhỏ nhất trong mọi kế hoạch đã liệt kê. Lệch = J ÷ J tối ưu − 1. "Đối chứng tốt hơn" = J nhỏ hơn của Rate-based, Need-based*.` }));
    const table = html('table', { class: 'otable' });
    const head = html('tr');
    ['Ca', 'Số kế hoạch', 'J tối ưu', 'J E-MIT', 'Lệch E-MIT', 'J đối chứng tốt hơn', 'Lệch'].forEach(h => head.appendChild(html('th', { text: h })));
    table.appendChild(html('thead', {}, head));
    const tb = html('tbody');
    o.rows.forEach(r => {
      const tr = html('tr');
      [r.id, nf(r.plans, 0), nf(r.optJ, 2), nf(r.emitJ, 2), gapText(r.emitGap), nf(Math.min(r.rateJ, r.needJ), 2), gapText(r.baseGap)]
        .forEach((v, i) => tr.appendChild(html('td', { text: v, class: i ? 'num' : '' })));
      tb.appendChild(tr);
    });
    table.appendChild(tb); tbl.appendChild(table); stage.appendChild(tbl);
    const toggle = html('button', { class: 'btn ghost', type: 'button', text: 'Xem bảng số 12 ca' });
    let showTable = false;
    toggle.addEventListener('click', () => {
      showTable = !showTable;
      svg.style.display = showTable ? 'none' : ''; tbl.hidden = !showTable;
      const cap = document.getElementById('caption'); if (cap) cap.style.display = showTable ? 'none' : '';
      toggle.textContent = showTable ? 'Quay lại biểu đồ' : 'Xem bảng số ' + n + ' ca';
    });
    toggle.textContent = 'Xem bảng số ' + n + ' ca';
    controls.appendChild(toggle);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

export const PROOF_SCENES = [s7, s8, h1, h2, s9];
export const ORACLE_SCENE = s10;      // vét cạn 12 ca TSN, nằm cuối chặng Tân Sơn Nhất
