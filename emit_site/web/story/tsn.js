// Chặng "Tân Sơn Nhất": cùng quy trình với chặng Tái lập Huang (đầu vào → chạy theo kỳ → so sánh), áp dụng cho kịch bản tổng hợp ARR TSN.
// Mọi con số đến từ /api/solve (engine tsn_live, chạy lại khi mở trang) và /api/sensitivity (bảng đã lưu). Không có số nào viết sẵn trong hình.
import { el, html, canvas, reduced } from './draw.js';
import { nf, tsnSim, tsnCompare, tsnSweep, tsnGroups, inputLedger } from './derive.js';
import { raceScene } from './race.js';

const later = (fn, ms, timers) => { const t = setTimeout(fn, reduced() ? 0 : ms); timers.push(t); };
const pct = (v, d = 1) => (v > 0 ? '+' : v < 0 ? '−' : '') + nf(Math.abs(v) * 100, d) + '%';
const grpCls = i => 'cor-' + (i % 5);
const SCEN = { E1: 'E1 · cầu cân bằng', E2: 'E2 · cầu lệch về G1–G3' };

function text(svg, x, y, s, cls, extra = {}) { return svg.appendChild(el('text', { x, y, class: cls, text: s, ...extra })); }
function missing(stage, what) {
  stage.appendChild(html('div', { class: 'note error' }, html('p', { text: 'Chưa tải được ' + what + '. Có thể bạn đang mở một cửa sổ lệnh cũ: hãy đóng nó rồi mở lại bằng MO_WEB_E_MIT.cmd và dùng đúng địa chỉ nó in ra.' })));
}
const periodLabel = p => 'Kỳ ' + (p + 1);
const rangeText = a => (a.length === 1 ? 'kỳ ' + (a[0] + 1) : 'kỳ ' + a.map(p => p + 1).join(' và kỳ '));

/* ───────── T0 · Giữ gì, đổi gì so với Huang ───────── */
const t0 = {
  ask: 'Áp dụng cho Tân Sơn Nhất thì giữ gì, đổi gì?', src: 'live',
  title: () => 'Áp dụng E-MIT cho Tân Sơn Nhất: giữ cách làm của Huang, đổi cấu hình theo giả định của nhóm',
  caption: () => 'Mục đích: xem E-MIT có hiệu quả ở Tân Sơn Nhất hay không, so với hai cách chia hạn ngạch đơn giản.',
  detail: () => 'Mọi chỗ khác bài báo đều được ghi trong hồ sơ quyết định của nhóm và ở mục 5 "Hồ sơ kiểm chứng và giới hạn" của trang mô phỏng Tân Sơn Nhất.',
  mount({ proof }, stage) {
    const sol = proof && proof.tsn;
    if (!sol) return missing(stage, 'kết quả Tân Sơn Nhất');
    const s = tsnSim(sol);
    const li = (...kids) => html('li', {}, ...kids);
    const keep = [
      'Thuật toán E-MIT ba pha: quy hoạch động, liệt kê tổ hợp, tìm kiếm theo lớp có quay lui.',
      `Mục tiêu gộp chi phí điều tiết với mức dao động hạn ngạch L, trọng số ${nf(s.alpha, 0)} : ${nf(s.beta, 0)}.`,
      'Hai phương án đối chứng: Rate-based và Need-based* (cùng cách chia theo nhu cầu như ở ca Huang).',
      'Cách chạy: chia hạn ngạch cho từng nhóm ở mỗi kỳ, đo chi phí điều tiết tích lũy.',
    ];
    const change = [
      `${s.groups.length} nhóm luồng (${s.groups[0]}–${s.groups[s.groups.length - 1]}) thay cho 4 hành lang của Bắc Kinh.`,
      `${s.allP} kỳ, mỗi kỳ 60 phút; ${rangeText(s.reduced)} chỉ nhận ${s.capacityReduced} chuyến thay vì ${s.normal}.`,
      'Các mốc trong kỳ chia đều; mỗi nhóm được tối đa K lượt (bài báo ghi nhỏ hơn K).',
      `Chi phí và J chỉ tính trên nhóm ${s.cohort} chuyến cố định, trong tổng ${s.flights} chuyến.`,
    ];
    stage.appendChild(html('div', { class: 'cmp' },
      html('section', { class: 'cmp-col keep' }, html('h3', { text: '✓ Giữ như Huang' }), html('ul', {}, keep.map(x => li(x)))),
      html('section', { class: 'cmp-col change' }, html('h3', { text: '↔ Đổi cho hợp Tân Sơn Nhất' }), html('ul', {}, change.map(x => li(x))))));
  },
};

/* ───────── T1 · Đầu vào Tân Sơn Nhất ───────── */
const t1 = {
  ask: 'Kịch bản Tân Sơn Nhất gồm những gì?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return 'Kịch bản Tân Sơn Nhất';
    const s = tsnSim(sol);
    return `Kịch bản Tân Sơn Nhất: ${s.flights} chuyến, ${rangeText(s.reduced)} chỉ nhận ${s.capacityReduced} chuyến mỗi kỳ`;
  },
  caption: () => 'Kịch bản tổng hợp, không phải dữ liệu vận hành thực tế của Tân Sơn Nhất.',
  detail: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return '';
    const s = tsnSim(sol);
    return `Cột là số chuyến muốn cất cánh mỗi kỳ, chia theo ${s.groups.length} nhóm luồng. Vạch đứt là số chuyến phân khu nhận được mỗi kỳ (${s.normal} bình thường). `
      + `Hạn ngạch tối đa mỗi kỳ của từng nhóm (K): ${s.groups.map(g => g + ' ' + s.groupCaps[g]).join(', ')}. `
      + 'Đây là cầu cân bằng (E1); cầu lệch về G1–G3 (E2) xem ở màn độ nhạy.';
  },
  mount({ proof }, stage, controls, timers) {
    const sol = proof && proof.tsn;
    if (!sol) return missing(stage, 'kết quả Tân Sơn Nhất');
    const s = tsnSim(sol);
    const svg = canvas('Số chuyến muốn cất cánh theo kỳ và nhóm luồng, so với năng lực của phân khu');
    const x0 = 70, step = 820 / s.P, bw = Math.min(70, step * 0.52), yb = 330;
    const vmax = Math.max(30, ...s.arrivals.map(a => a.reduce((x, y) => x + y, 0)), s.normal);
    const sc = v => (v / vmax) * 250;
    [0, 10, 20, 30].filter(v => v <= vmax).forEach(v => {
      svg.appendChild(el('line', { x1: x0 - 8, x2: x0 + step * s.P, y1: yb - sc(v), y2: yb - sc(v), class: 'grid' }));
      text(svg, x0 - 14, yb - sc(v) + 5, String(v), 't-axis', { 'text-anchor': 'end' });
    });
    const bars = [];
    s.arrivals.forEach((a, p) => {
      const cx = x0 + step * p + step / 2;
      let acc = 0;
      a.forEach((n, k) => {
        if (!n) return;
        const r = el('rect', { x: cx - bw / 2, y: yb - sc(acc + n), width: bw, height: sc(n), class: 'seg ' + grpCls(k) });
        r.style.transformOrigin = `${cx}px ${yb}px`; r.style.transform = 'scaleY(0)';
        r.style.transition = 'transform .5s ease ' + (reduced() ? 0 : p * 70) + 'ms';
        bars.push(r); svg.appendChild(r); acc += n;
      });
      const tot = a.reduce((x, y) => x + y, 0);
      if (tot) text(svg, cx, yb - sc(tot) - 8, String(tot), 't-num', { 'text-anchor': 'middle' });
      text(svg, cx, yb + 22, periodLabel(p), 't-axis', { 'text-anchor': 'middle' });
      const cut = s.cap[p] < s.normal, yc = yb - sc(s.cap[p]);
      svg.appendChild(el('line', { x1: x0 + step * p + 4, x2: x0 + step * (p + 1) - 4, y1: yc, y2: yc, class: 'capline' + (cut ? ' cut' : '') }));
      if (cut || p === 0) text(svg, cx + bw / 2 + 4, yc - 7, String(s.cap[p]), 't-cap' + (cut ? ' cut' : ''), { 'text-anchor': 'start' });   // chỉ số, đặt bên phải cột; ý nghĩa nằm ở chú giải
    });
    s.groups.forEach((g, k) => {
      const x = 70 + k * 110;
      svg.appendChild(el('rect', { x, y: 396, width: 18, height: 18, rx: 4, class: 'seg ' + grpCls(k) }));
      text(svg, x + 26, 411, g, 't-sub');
    });
    text(svg, 70 + 5 * 110, 411, '- - vạch đứt và số cạnh nó: phân khu nhận mỗi kỳ', 't-sub');
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

/* ───────── T2 · Chạy theo từng kỳ ───────── */
const t2 = {
  ask: 'Khi phân khu suy giảm, chuyến chờ diễn biến thế nào?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return 'Chạy kịch bản Tân Sơn Nhất theo từng kỳ';
    const s = tsnSim(sol);
    return `Chạy Tân Sơn Nhất theo từng kỳ: chuyến chờ dồn lại ở ${rangeText(s.reduced)}`;
  },
  caption: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return '';
    const s = tsnSim(sol);
    const same = s.methods[1].metrics.Cost_ctl === s.methods[2].metrics.Cost_ctl;
    return `Chi phí điều tiết: ${s.methods.map(m => `${m.key} ${nf(m.metrics.Cost_ctl, 0)}`).join(' · ')}`
      + (same ? ' (hai phương án đối chứng ra cùng lịch).' : '.');
  },
  detail: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return '';
    const s = tsnSim(sol);
    const bad = s.methods.filter(m => !m.costMatches).map(m => m.key);
    return 'Mỗi ô là một kỳ của một phương án. Cột đặc: số chuyến được cất cánh trong kỳ, xếp theo nhóm. Cột xám: chuyến còn chờ cuối kỳ. Vạch đứt: số chuyến phân khu nhận mỗi kỳ. '
      + 'Chi phí tích lũy cộng chi phí từng chuyến của tập tính chi phí theo kỳ cất cánh. '
      + (bad.length ? 'Cảnh báo: tổng theo kỳ của ' + bad.join(', ') + ' không trùng chi phí của engine.' : 'Tổng theo kỳ trùng đúng chi phí của engine cho cả ba phương án.');
  },
  mount({ proof }, stage, controls, timers) {
    const sol = proof && proof.tsn;
    if (!sol) return missing(stage, 'kết quả Tân Sơn Nhất');
    const s = tsnSim(sol);
    const svg = canvas('Mô phỏng kịch bản Tân Sơn Nhất theo từng kỳ cho ba phương án');
    const x0 = 140, step = 810 / s.P, rowY = [50, 160, 270], rowH = 108, base = 96;
    const vmax = Math.max(30, ...s.methods.flatMap(m => m.rows.slice(0, s.P).flatMap(r => [r.total, r.backlog])));
    const sc = v => (v / vmax) * 84;
    const bw = Math.min(40, step * 0.42), qw = Math.min(26, step * 0.26);
    const cols = Array.from({ length: s.P }, () => []);
    for (let p = 0; p < s.P; p++) {
      const cx = x0 + step * p;
      svg.appendChild(el('rect', { x: cx + 2, y: 24, width: step - 4, height: 336, rx: 10, class: 'col-hi' }));
      text(svg, cx + step / 2, 18, periodLabel(p), 't-axis', { 'text-anchor': 'middle' });
    }
    const costEls = [];
    s.methods.forEach((m, mi) => {
      const y = rowY[mi];
      text(svg, 12, y + 28, m.key, 't-method ' + m.cls);
      costEls.push(text(svg, 12, y + 56, '0', 't-metric'));
      text(svg, 12, y + 76, 'chi phí cộng dồn', 't-sub');
      svg.appendChild(el('line', { x1: x0, x2: x0 + step * s.P, y1: y + rowH - 6, y2: y + rowH - 6, class: 'sep' }));
      m.rows.slice(0, s.P).forEach((r, p) => {
        const cx = x0 + step * p, g = el('g', { class: 'cell' }), by = y + base;
        let acc = 0;
        r.admittedBy.forEach((n, k) => {
          if (!n) return;
          g.appendChild(el('rect', { x: cx + 8, y: by - sc(acc + n), width: bw, height: sc(n), class: 'seg ' + grpCls(k) })); acc += n;
        });
        g.appendChild(el('rect', { x: cx + 12 + bw, y: by - sc(r.backlog), width: qw, height: Math.max(0, sc(r.backlog)), class: 'seg queue' }));
        if (r.total) text(g, cx + 8 + bw / 2, by - sc(r.total) - 6, String(r.total), 't-num', { 'text-anchor': 'middle' });
        if (r.backlog) text(g, cx + 12 + bw + qw / 2, by - sc(r.backlog) - 6, String(r.backlog), 't-num dim', { 'text-anchor': 'middle' });
        svg.appendChild(g); cols[p].push(g);
        const yc = by - sc(r.cap), ln = el('line', { x1: cx + 4, x2: cx + step - 6, y1: yc, y2: yc, class: 'capline cell' + (r.cap < s.normal ? ' cut' : '') });
        svg.appendChild(ln); cols[p].push(ln);
      });
    });
    s.groups.forEach((g, k) => {
      const x = 12 + k * 80;
      svg.appendChild(el('rect', { x, y: 396, width: 16, height: 16, rx: 4, class: 'seg ' + grpCls(k) }));
      text(svg, x + 22, 410, g, 't-sub');
    });
    svg.appendChild(el('rect', { x: 430, y: 396, width: 16, height: 16, rx: 4, class: 'seg queue' }));
    text(svg, 452, 410, 'chuyến còn chờ cuối kỳ', 't-sub');
    svg.appendChild(el('line', { x1: 610, x2: 640, y1: 404, y2: 404, class: 'capline' }));
    text(svg, 648, 410, 'phân khu nhận mỗi kỳ (cam: kỳ suy giảm)', 't-sub');
    stage.appendChild(svg);

    let k = -1, playing = false;
    const hi = [...svg.querySelectorAll('.col-hi')];
    const btnPlay = html('button', { class: 'btn', type: 'button', text: '▶ Chạy' });
    const btnStep = html('button', { class: 'btn ghost', type: 'button', text: 'Kỳ tiếp →' });
    function render() {
      cols.forEach((els, p) => els.forEach(e => e.classList.toggle('in', p <= k)));
      hi.forEach((r, p) => r.classList.toggle('now', p === k));
      s.methods.forEach((m, mi) => { costEls[mi].textContent = k < 0 ? '0' : nf(m.cum[k], 0); });
      btnPlay.textContent = playing ? '❚❚ Dừng' : (k >= s.P - 1 ? '↺ Chạy lại' : '▶ Chạy');
      btnStep.disabled = k >= s.P - 1;
      const l = document.getElementById('live'); if (l) l.textContent = k < 0 ? 'Chưa chạy' : 'Đã chạy tới ' + periodLabel(k);
    }
    function tick() {
      if (!playing) return;
      if (k >= s.P - 1) { playing = false; render(); return; }
      k++; render(); later(tick, 900, timers);
    }
    btnPlay.addEventListener('click', () => {
      if (playing) { playing = false; render(); return; }
      if (k >= s.P - 1) k = -1;
      playing = true; render(); tick();
    });
    btnStep.addEventListener('click', () => { playing = false; if (k < s.P - 1) k++; render(); });
    controls.append(btnPlay, btnStep);
    if (reduced()) { k = s.P - 1; render(); } else { playing = true; render(); later(tick, 500, timers); }
  },
};

/* ───────── T3 · Kết quả và cái giá phải trả ───────── */
const t3 = {
  id: 'tsn-result', ask: 'E-MIT tốt hơn hai phương án đối chứng bao nhiêu?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return 'Kết quả E-MIT ở Tân Sơn Nhất';
    const c = tsnCompare(sol);
    const vs = c.tie ? 'hai phương án đối chứng' : c.best.key;
    return c.costChange < 0
      ? `E-MIT giảm ${nf(-c.costChange * 100, 1)}% chi phí điều tiết so với ${vs}, đổi lại L tăng từ ${c.lBest} lên ${c.lEmit}`
      : `E-MIT không giảm chi phí điều tiết so với ${vs} ở cấu hình này (${pct(c.costChange)}), L ${c.lEmit} so với ${c.lBest}`;
  },
  caption: () => 'Kết quả của kịch bản tổng hợp này, với các giả định và thông tin đầu vào như đã nêu.',
  detail: ({ proof }) => {
    const sol = proof && proof.tsn;
    if (!sol) return '';
    const c = tsnCompare(sol);
    return `Mức giảm tính trên chi phí điều tiết của tập tính chi phí cố định. Theo J (gồm cả L) E-MIT chênh ${pct(c.jChange)} so với phương án đối chứng tốt hơn. `
      + 'E-MIT biết thông tin từng chuyến, còn Rate-based và Need-based* chỉ dùng số đếm theo nhóm, nên so sánh này chưa hoàn toàn cân. '
      + (c.sameSchedule ? 'Rate-based và Need-based* ra cùng một lịch ở cấu hình này.' : '');
  },
  mount({ proof }, stage, controls, timers) {
    const sol = proof && proof.tsn;
    if (!sol) return missing(stage, 'kết quả Tân Sơn Nhất');
    controls.append(html('a', { class: 'btn ghost', href: '/tsn/' }, '▶ Xem chuyển động trên radar →'));
    const s = tsnSim(sol), c = tsnCompare(sol);
    const svg = canvas('Chi phí điều tiết, L và J của ba phương án ở cấu hình mặc định');
    const ms = s.methods, vmax = Math.max(...ms.map(m => m.metrics.Cost_ctl));
    const base = 300, maxH = 220, bx = [30, 160, 290], bw = 90;
    const bars = [];
    ms.forEach((m, i) => {
      const h = Math.max(4, (m.metrics.Cost_ctl / vmax) * maxH);
      const r = el('rect', { x: bx[i], y: base - h, width: bw, height: h, rx: 8, class: 'bar ' + m.cls + (i === 0 ? ' best' : '') });
      r.style.transformOrigin = `${bx[i] + bw / 2}px ${base}px`; r.style.transform = 'scaleY(0)';
      r.style.transition = 'transform .6s ease ' + (reduced() ? 0 : i * 120) + 'ms';
      bars.push(r); svg.appendChild(r);
      text(svg, bx[i] + bw / 2, base - h - 8, nf(m.metrics.Cost_ctl, 0), 't-num', { 'text-anchor': 'middle' });
      text(svg, bx[i] + bw / 2, base + 24, m.key, 't-method mh ' + m.cls, { 'text-anchor': 'middle' });
    });
    text(svg, 30, 30, 'Chi phí điều tiết (nhóm ' + s.cohort + ' chuyến)', 't-metric');
    // bảng bên phải
    const cx = [660, 780, 900];
    text(svg, 440, 30, 'Chỉ tiêu', 't-sub');
    ms.forEach((m, i) => text(svg, cx[i], 30, m.key, 't-method mh ' + m.cls, { 'text-anchor': 'middle' }));
    const rows = [
      ['L (dao động hạn ngạch)', m => nf(m.metrics.L, 0)],
      ['Mục tiêu gộp (chi phí + L)', m => nf(m.metrics.J, 0)],
      ['Số chuyến còn chờ lớn nhất', m => nf(m.metrics.max_backlog, 0) + ' chuyến'],
      ['Hết tồn đọng ở', m => 'kỳ ' + nf(m.zeroAt + 1, 0)],
    ];
    rows.forEach(([label, f], r) => {
      const y = 80 + r * 52;
      svg.appendChild(el('line', { x1: 440, x2: 940, y1: y - 26, y2: y - 26, class: 'sep' }));
      text(svg, 440, y, label, 't-sub');
      ms.forEach((m, i) => text(svg, cx[i], y, f(m), 't-num', { 'text-anchor': 'middle' }));
    });
    // giới hạn luôn hiện cạnh kết quả
    ['Dữ liệu tổng hợp', 'Chi phí tính trên ' + s.cohort + ' chuyến cố định', 'E-MIT biết thông tin từng chuyến'].forEach((label, i) => {
      const x = 30 + i * 310;
      svg.appendChild(el('rect', { x, y: 366, width: 296, height: 40, rx: 12, class: 'tick-box warn' }));
      text(svg, x + 148, 392, label, 't-tick', { 'text-anchor': 'middle' });
    });
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

/* ───────── T4 · Độ nhạy theo năng lực ───────── */
const t4 = {
  id: 'tsn-sweep', ask: 'Đổi mức suy giảm thì E-MIT có còn thắng không?', src: 'stored',
  title: ({ proof }) => {
    if (!proof || !proof.sens) return 'E-MIT ở các mức năng lực suy giảm khác nhau';
    const w = tsnSweep(proof.sens);
    return `Trên ${w.n} cấu hình năng lực, E-MIT có chi phí điều tiết thấp hơn ở ${w.lower}, bằng ở ${w.equal}, cao hơn ở ${w.higher}`;
  },
  caption: ({ proof }) => {
    if (!proof || !proof.sens) return '';
    const w = tsnSweep(proof.sens);
    return `Cao hơn nhiều nhất ${pct(w.maxHigher)}, thấp hơn nhiều nhất ${pct(w.maxLower)}. L của E-MIT cao hơn ở ${w.lHigher} trong ${w.n} cấu hình.`;
  },
  detail: ({ proof }) => {
    if (!proof || !proof.sens) return '';
    const w = tsnSweep(proof.sens);
    return 'Mỗi cột là một mức năng lực trong hai kỳ suy giảm (4 đến 22 chuyến/kỳ), β = 1. Cột xuống: E-MIT rẻ hơn phương án đối chứng tốt hơn trong Rate-based và Need-based*; cột lên: đắt hơn. '
      + `Theo J (gồm cả L), E-MIT thấp hơn ở ${w.jLower} cấu hình và cao hơn ở ${w.jHigher} (nhiều nhất ${pct(w.maxJHigher)}). `
      + (w.skipped ? `${w.skipped} cấu hình bị bỏ vì thiếu kết quả hợp lệ. ` : '')
      + (w.stale ? 'Bảng này được tính bằng mã khác mã hiện tại.' : 'Bảng được tính bằng đúng mã hiện tại.');
  },
  mount({ proof }, stage, controls, timers) {
    if (!proof || !proof.sens) return missing(stage, 'bảng độ nhạy');
    const w = tsnSweep(proof.sens);
    const svg = canvas('Chênh lệch chi phí điều tiết của E-MIT so với phương án đối chứng tốt hơn theo mức năng lực');
    const bars = [];
    w.scenarios.forEach((sc, pi) => {
      const rows = w.rows.filter(r => r.scenario === sc);
      const px = 30 + pi * 470, pw = 430, zy = 190, half = 126;
      const amax = Math.max(1e-9, ...rows.map(r => Math.abs(r.costChange)));
      const scale = v => (v / amax) * (half - 36);
      text(svg, px, 24, SCEN[sc] || sc, 't-method');
      text(svg, px, 46, 'trục ±' + nf(amax * 100, amax < 0.1 ? 1 : 0) + '%', 't-sub');
      svg.appendChild(el('line', { x1: px, x2: px + pw, y1: zy, y2: zy, class: 'sep' }));
      const step = pw / rows.length, bw = Math.min(18, step - 5);
      const maxUp = rows.reduce((a, r) => (r.costChange > a.costChange ? r : a), rows[0]);
      const maxDown = rows.reduce((a, r) => (r.costChange < a.costChange ? r : a), rows[0]);
      rows.forEach((r, i) => {
        const cx = px + step * i + step / 2, v = r.costChange, h = Math.abs(scale(v));
        const up = v > 1e-9;
        if (Math.abs(v) <= 1e-9) svg.appendChild(el('circle', { cx, cy: zy, r: 3.5, class: 'zero-dot emit' }));
        else {
          const rect = el('rect', { x: cx - bw / 2, y: up ? zy - Math.max(2, h) : zy, width: bw, height: Math.max(2, h), rx: 3, class: 'bar ' + (up ? 'worse' : 'emit best') });
          rect.style.transformOrigin = `${cx}px ${zy}px`; rect.style.transform = 'scaleY(0)';
          rect.style.transition = 'transform .5s ease ' + (reduced() ? 0 : i * 25) + 'ms';
          bars.push(rect); svg.appendChild(rect);
        }
        text(svg, cx, zy + half + 12, String(r.capacity), 't-axis', { 'text-anchor': 'middle' });
        if (r.capacity === 12) text(svg, cx, zy + half + 34, '▲ mặc định', 't-sub', { 'text-anchor': 'middle' });
        if (r === maxUp && up || r === maxDown && v < -1e-9) {
          const ty = v > 1e-9 ? zy - Math.max(2, h) - 6 : zy + Math.max(2, h) + 16;
          text(svg, cx, ty, pct(v, Math.abs(v) < 0.1 ? 1 : 0), 't-num', { 'text-anchor': 'middle' });
        }
      });
      text(svg, px + pw / 2, zy + half + 56, 'năng lực hai kỳ suy giảm (chuyến/kỳ)', 't-sub', { 'text-anchor': 'middle' });
    });
    const sw = (x, cls) => { const r = el('rect', { x, y: 410, width: 16, height: 16, rx: 4, class: 'bar ' + cls }); r.style.transform = 'none'; svg.appendChild(r); };
    sw(30, 'emit best');
    text(svg, 52, 424, 'E-MIT rẻ hơn', 't-sub');
    sw(200, 'worse');
    text(svg, 222, 424, 'E-MIT đắt hơn', 't-sub');
    text(svg, 400, 424, 'so với phương án đối chứng tốt hơn của Rate-based và Need-based*', 't-sub');
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};


/* ───────── T1b · Số đầu vào lấy từ đâu ───────── */
const fmtV = v => (Number.isInteger(v) ? nf(v, 0) : nf(v, 1));
const tIn = {
  id: 'tsn-inputs', ask: 'Các con số đầu vào lấy từ đâu?', src: 'files',
  title: ({ proof }) => {
    if (!proof || !proof.inputs) return 'Nguồn gốc đầu vào của kịch bản Tân Sơn Nhất';
    const L = inputLedger(proof.inputs), paper = L.cols.find(c => c.kind === 'paper').items;
    return paper.every(i => /Chi phí/.test(i.what))
      ? 'Chỉ đơn giá chi phí lấy từ bài báo; còn lại là giả định của nhóm'
      : 'Nguồn gốc từng đầu vào của kịch bản Tân Sơn Nhất';
  },
  caption: () => 'Năng lực, cầu và cơ cấu tàu bay do nhóm chọn để tạo một ca suy giảm kiểm soát được. Mỗi ô đọc thẳng từ file đầu vào.',
  detail: ({ proof }) => {
    if (!proof || !proof.inputs) return '';
    const L = inputLedger(proof.inputs);
    return 'Kịch bản tổng hợp: năng lực, số chuyến và cơ cấu tàu bay không phải số liệu công bố của Tân Sơn Nhất; chúng được chọn để tạo một tình huống suy giảm có thể kiểm soát. '
      + (L.formulaOk ? 'Chi phí mỗi phút của từng chuyến đã được kiểm lại đúng công thức trên chính file chi phí.' : 'Cảnh báo: chi phí mỗi phút trong file không khớp công thức.');
  },
  mount({ proof }, stage) {
    if (!proof || !proof.inputs) return missing(stage, 'bảng nguồn gốc đầu vào');
    const L = inputLedger(proof.inputs);
    const vals = it => it.values.map(v => html('span', { class: 'lv' }, html('i', { text: v.label }), html('b', { text: fmtV(v.value) }), v.note ? html('small', { text: v.note }) : null));
    stage.appendChild(html('div', { class: 'ledger' }, L.cols.map(c => html('section', { class: 'lcol ' + c.cls },
      html('h3', {}, html('span', { class: 'ldot' }), c.name, html('em', { text: String(c.items.length) })),
      c.items.map(it => html('div', { class: 'litem', title: it.file + ' · ' + it.tag },
        html('p', { class: 'lwhat' }, it.what, it.unit ? html('span', { class: 'lunit', text: ' · ' + it.unit }) : null),
        html('div', { class: 'lvals' }, vals(it)),
        it.basis ? html('p', { class: 'lbasis', text: it.basis }) : null))))));
  },
};

/* ───────── T3b · Ai chịu cái giá: độ trễ theo nhóm ───────── */
const tG = {
  id: 'tsn-groups', ask: 'Tổng chi phí giảm, vậy ai chịu cái giá?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && proof.tsnE2;
    if (!sol) return 'Độ trễ theo từng nhóm luồng';
    const w = tsnGroups(sol).worst;
    const cmp = Math.round(w.cmpMin) === Math.round(w.cmpMax) ? nf(w.cmpMin, 0) : nf(w.cmpMin, 0) + '–' + nf(w.cmpMax, 0);
    return w.excess > 0
      ? `Cái giá dồn về nhóm nhỏ: ở E2, ${w.g} có độ chậm trung bình ${nf(w.emitMean, 0)} phút với E-MIT, ${cmp} phút với hai phương án đối chứng`
      : 'Ở E2, E-MIT không làm nhóm nào chậm hơn hai phương án đối chứng';
  },
  caption: ({ proof }) => {
    const sol = proof && proof.tsnE2;
    if (!sol) return '';
    const g = tsnGroups(sol);
    return `Tổng chi phí điều tiết của E-MIT ở E2 vẫn ${g.costChange < 0 ? 'thấp hơn' : 'cao hơn'} ${nf(Math.abs(g.costChange) * 100, 0)}% so với phương án đối chứng tốt hơn. `
      + (g.zeroGroups.length ? `Lý do: E-MIT cho ${g.zeroGroups.join(' và ')} hạn ngạch 0 ở cả hai kỳ suy giảm.` : '');
  },
  detail: ({ proof }) => {
    const sol = proof && proof.tsnE2;
    if (!sol) return '';
    const g = tsnGroups(sol), w = g.worst;
    return `Cột là độ chậm trung bình (phút) của mọi chuyến trong nhóm luồng. Dòng dưới mỗi nhóm là hạn ngạch E-MIT cấp ở ${rangeText(g.reduced)}. `
      + `Độ chậm lớn nhất của ${w.g}: ${nf(w.emitMax, 0)} phút với E-MIT, ${nf(w.cmpMaxDelay, 0)} phút với phương án đối chứng tệ nhất. `
      + 'E-MIT chỉ tối thiểu tổng chi phí điều tiết cộng dao động hạn ngạch; mô hình không có ràng buộc công bằng giữa các nhóm, nên phần chờ có thể dồn về nhóm ít chuyến. Đây là cách phân bổ ảnh hưởng, không phải lỗi tính toán.';
  },
  mount({ proof }, stage, controls, timers) {
    if (!proof || !proof.tsn || !proof.tsnE2) return missing(stage, 'kết quả theo nhóm');
    const panels = [tsnGroups(proof.tsn), tsnGroups(proof.tsnE2)];
    const vmax = Math.ceil(Math.max(...panels.map(p => p.vmax), 10) / 20) * 20;   // trục chung cho hai kịch bản, tròn 20 phút
    const svg = canvas('Độ chậm trung bình theo nhóm luồng của ba phương án, kịch bản E1 và E2');
    const bars = [];
    const top = 70, base = 300, sc = v => (v / vmax) * (base - top);
    panels.forEach((P, pi) => {
      const px = 30 + pi * 470, pw = 430, gw = pw / P.groups.length, bw = Math.min(22, (gw - 18) / 3);
      text(svg, px, 24, SCEN[P.scenario] || P.scenario, 't-method');
      text(svg, px, 46, 'độ chậm trung bình mỗi chuyến (phút)', 't-sub');
      Array.from({ length: vmax / 20 + 1 }, (_, k) => k * 20).forEach(v => {
        svg.appendChild(el('line', { x1: px, x2: px + pw, y1: base - sc(v), y2: base - sc(v), class: 'grid' }));
        text(svg, px - 6, base - sc(v) + 5, String(v), 't-axis', { 'text-anchor': 'end' });
      });
      P.groups.forEach((g, gi) => {
        const gx = px + gw * gi + (gw - 3 * bw - 8) / 2, row = P.rows[gi];
        P.methods.forEach((m, mi) => {
          const b = m.by[gi], h = Math.max(2, sc(b.mean)), x = gx + mi * (bw + 4);
          const r = el('rect', { x, y: base - h, width: bw, height: h, rx: 3, class: 'bar ' + m.cls + (mi === 0 ? ' best' : '') });
          r.appendChild(el('title', { text: `${m.key} · ${g}: trung bình ${nf(b.mean, 1)} phút, lâu nhất ${nf(b.max, 0)} phút (${b.n} chuyến)` }));
          r.style.transformOrigin = `${x + bw / 2}px ${base}px`; r.style.transform = 'scaleY(0)';
          r.style.transition = 'transform .5s ease ' + (reduced() ? 0 : (pi * 5 + gi) * 50) + 'ms';
          bars.push(r); svg.appendChild(r);
        });
        if (P === panels[1] && row === P.worst && row.excess > 0)
          text(svg, gx + bw / 2, base - sc(row.emitMean) - 8, nf(row.emitMean, 0) + ' phút', 't-num', { 'text-anchor': 'middle' });
        const cx = px + gw * gi + gw / 2;
        text(svg, cx, base + 24, g, 't-group', { 'text-anchor': 'middle' });
        const q = P.methods[0].by[gi].quota;
        text(svg, cx, base + 48, q.join(' · '), 't-quota' + (row.zeroQuota ? ' zero' : ''), { 'text-anchor': 'middle' });
      });
      text(svg, px, base + 72, 'hạn ngạch E-MIT ở ' + rangeText(P.reduced), 't-sub');
    });
    const sw = (x, cls, label) => { const r = el('rect', { x, y: 404, width: 16, height: 16, rx: 4, class: 'bar ' + cls }); r.style.transform = 'none'; svg.appendChild(r); text(svg, x + 22, 418, label, 't-sub'); };
    sw(30, 'emit best', 'E-MIT'); sw(130, 'rate best', 'Rate-based'); sw(270, 'need best', 'Need-based*');
    text(svg, 440, 418, 'đỏ: nhóm không được lượt nào trong kỳ suy giảm', 't-sub');
    stage.appendChild(svg);
    later(() => bars.forEach(b => { b.style.transform = 'scaleY(1)'; }), 150, timers);
  },
};

export const TSN_SCENES = [t0, t1, tIn, t2, raceScene, t3, tG, t4];
