// Các màn hình của câu chuyện. Mỗi màn: tiêu đề ngắn, một hình, tối đa một dòng chú thích,
// phần chi tiết gập lại. Mọi con số đến từ kết quả /api/run (ctx.run) và kịch bản (ctx.scn).
import { el, html, canvas, plane, reduced, W, H } from './draw.js';
import {
  METHODS, METRICS, nf, method, capacityOf, arrivalsByHour, allocationRow, candidateGrid,
  layeredGraph, compareHeadline, baselineOf, timeAxis, clock, delayedCount,
} from './derive.js';

const X0 = 146, X1 = 930;
const xAt = (min, tmax) => X0 + (min / tmax) * (X1 - X0);
const laneColor = i => (i === 0 ? 'var(--lane-a)' : 'var(--lane-b)');
const laneName = i => 'Luồng ' + String.fromCharCode(65 + i);
const later = (fn, ms, timers) => { const t = setTimeout(fn, reduced() ? 0 : ms); timers.push(t); };

function laneChip(svg, i, y) {
  svg.appendChild(el('rect', { x: 20, y: y - 15, width: 92, height: 30, rx: 15, fill: laneColor(i), opacity: .16 }));
  svg.appendChild(el('rect', { x: 20, y: y - 15, width: 92, height: 30, rx: 15, fill: 'none', stroke: laneColor(i), 'stroke-width': 1.5 }));
  svg.appendChild(el('text', { x: 66, y: y + 5, 'text-anchor': 'middle', class: 't-chip', fill: laneColor(i), text: laneName(i) }));
}

function hourAxis(svg, scn, hours, tmax, y0, y1, opts = {}) {
  for (let p = 0; p < hours; p++) {
    const xa = xAt(p * scn.tau, tmax), xb = xAt((p + 1) * scn.tau, tmax);
    const reducedHour = p < scn.capacities.length;
    svg.appendChild(el('rect', { x: xa, y: y0, width: xb - xa, height: y1 - y0, class: 'band' + (p % 2 ? ' alt' : '') }));
    if (opts.tint !== false && reducedHour)
      svg.appendChild(el('rect', { x: xa, y: y0, width: xb - xa, height: y1 - y0, class: 'tint' + (opts.showTint ? ' show' : ''), 'data-hour': p }));
    svg.appendChild(el('text', { x: xa + 8, y: y1 + 20, class: 't-axis', text: clock(scn, p * scn.tau) }));
  }
  svg.appendChild(el('text', { x: xAt(hours * scn.tau, tmax) - 4, y: y1 + 20, class: 't-axis', 'text-anchor': 'end', text: clock(scn, hours * scn.tau) }));
}

/* ───────── Màn 1 · Bài toán ───────── */
const s1 = {
  ask: 'Bài toán là gì?', src: 'live',
  title: ({ scn }) => `Thời tiết xấu: phân khu chỉ nhận ${capacityOf(scn, 0)} chuyến mỗi giờ thay vì ${scn.normal_capacity}`,
  caption: ({ scn }) => {
    const h = arrivalsByHour(scn, true)[0];
    return `Giờ đầu có ${h.flights.length} chuyến muốn cất cánh nhưng chỉ còn ${h.cap} lượt.`;
  },
  detail: ({ scn }) => `Ví dụ tự tạo: ${scn.flights.length} chuyến, ${scn.corridors.length} luồng, năng lực thường ${scn.normal_capacity} chuyến/giờ; `
    + `${scn.capacities.length} giờ đầu giảm còn ${scn.capacities.join(' và ')}. Chuyến đến sau khi hết lượt trong giờ của nó (theo thứ tự đến) được tô màu hổ phách.`,
  mount({ scn }, stage, controls, timers) {
    const svg = canvas('Năng lực phân khu giảm: số chuyến muốn bay và số lượt từng giờ');
    const n = scn.data_periods, tmax = n * scn.tau, yTop = 24, yBot = 372;
    hourAxis(svg, scn, n, tmax, yTop, yBot);
    const laneY = [200, 300];
    scn.corridors.forEach((c, i) => {
      svg.appendChild(el('line', { x1: X0, x2: X1, y1: laneY[i], y2: laneY[i], class: 'lane-line' }));
      laneChip(svg, i, laneY[i]);
    });
    // Ô slot từng giờ
    const cells = [], nums = [], counts = [];
    for (let p = 0; p < n; p++) {
      const xa = xAt(p * scn.tau, tmax);
      const num = el('text', { x: xa + 16, y: yTop + 46, class: 't-big' });
      nums.push(num); svg.appendChild(num);
      const row = [];
      for (let k = 0; k < scn.normal_capacity; k++) {
        const c = el('rect', { x: xa + 16 + k * 25, y: yTop + 62, width: 19, height: 19, rx: 4, class: 'slot' });
        row.push(c); svg.appendChild(c);
      }
      cells.push(row);
      const cnt = el('text', { x: xa + (xAt(scn.tau, tmax) - X0) / 2, y: yBot - 12, 'text-anchor': 'middle', class: 't-count' });
      counts.push(cnt); svg.appendChild(cnt);
    }
    // Máy bay
    const planes = [];
    scn.flights.forEach(f => {
      const i = scn.corridors.findIndex(c => c.id === f.corridor);
      const g = plane(xAt(f.etot, tmax), laneY[i], 30, 'ghost-free', f.id + ' · ' + clock(scn, f.etot));
      planes.push({ f, g }); svg.appendChild(g);
    });
    stage.appendChild(svg);

    let bad = false;
    function apply(isBad, animate) {
      bad = isBad;
      const hrs = arrivalsByHour(scn, isBad);
      hrs.forEach(h => {
        nums[h.p].textContent = h.cap;
        nums[h.p].setAttribute('class', 't-big' + (isBad && h.cap < h.normal ? ' warn' : ''));
        cells[h.p].forEach((c, k) => c.setAttribute('class', 'slot' + (k < h.cap ? ' on' : ' off')));
        const over = h.flights.filter(f => f.over).length;
        counts[h.p].textContent = `${h.flights.length} chuyến · ${h.cap} lượt`;
        counts[h.p].setAttribute('class', 't-count' + (over ? ' warn' : ''));
      });
      svg.querySelectorAll('.tint').forEach(t => t.classList.toggle('show', isBad));
      const over = new Set(hrs.flatMap(h => h.flights.filter(f => f.over).map(f => f.id)));
      planes.forEach(({ f, g }) => g.setAttribute('class', 'plane ' + (over.has(f.id) ? 'is-over' : 'ok')));
    }
    apply(false);
    const seg = html('div', { class: 'seg', role: 'group', 'aria-label': 'Thời tiết' },
      html('button', { type: 'button', 'aria-pressed': 'false', onclick: () => set(false) }, 'Trời tốt'),
      html('button', { type: 'button', 'aria-pressed': 'true', onclick: () => set(true) }, 'Thời tiết xấu'));
    function set(isBad) {
      apply(isBad);
      seg.children[0].setAttribute('aria-pressed', String(!isBad));
      seg.children[1].setAttribute('aria-pressed', String(isBad));
    }
    controls.appendChild(seg);
    later(() => set(true), 900, timers);
  },
};

/* ───────── Màn 2 · Pha 1: chia lượt cho từng luồng ───────── */
const s2 = {
  ask: 'E-MIT xử lý thế nào? (Pha 1/3)', src: 'live',
  title: ({ run }) => `Pha 1 · Chia ${run.results[0].trace[0].SC} lượt của các giờ suy giảm cho từng luồng`,
  caption: () => 'E-MIT chia theo chi phí điều tiết; Rate-based chia theo tỷ lệ năng lực thường.',
  detail: () => 'Quy hoạch động (Thuật toán 1, §4.1 của bài báo) chọn cách chia tổng số lượt sao cho chi phí ước lượng nhỏ nhất. '
    + 'Rate-based chia theo tỷ lệ năng lực thường của các luồng.',
  mount({ scn, run }, stage, controls, timers) {
    const svg = canvas('Hai cách chia tổng số lượt cho hai luồng');
    const E = method(run, 'E-MIT'), R = method(run, 'Rate-based');
    const SC = E.trace[0].SC;
    const rows = [{ m: R, name: 'Rate-based', cls: 'rate', y: 110, alloc: allocationRow(R) },
                  { m: E, name: 'E-MIT', cls: 'emit', y: 270, alloc: E.trace[0].allocations }]
      .filter(r => r.alloc.reduce((a, b) => a + b, 0) === SC);
    const cw = 62, gap = 8, x0 = (W - (SC * (cw + gap) - gap)) / 2 + 40;
    rows.forEach((r, ri) => {
      svg.appendChild(el('text', { x: 24, y: r.y + 6, class: 't-method ' + r.cls, text: r.name }));
      let k = 0;
      r.alloc.forEach((cnt, li) => {
        const gx = x0 + k * (cw + gap);
        for (let c = 0; c < cnt; c++) {
          const rect = el('rect', { x: x0 + k * (cw + gap), y: r.y - 30, width: cw, height: 60, rx: 10, class: 'cell-in', fill: laneColor(li) });
          rect.style.transitionDelay = (reduced() ? 0 : (ri * 1300 + k * 110)) + 'ms';
          svg.appendChild(rect);
          k++;
        }
        if (cnt > 0) {
          const mid = gx + (cnt * (cw + gap) - gap) / 2;
          const t = el('text', { x: mid, y: r.y + 62, 'text-anchor': 'middle', class: 't-group cell-in', fill: laneColor(li), text: `${laneName(li)} · ${cnt}` });
          t.style.transitionDelay = (reduced() ? 0 : (ri * 1300 + k * 110)) + 'ms';
          svg.appendChild(t);
        }
      });
    });
    stage.appendChild(svg);
    later(() => svg.querySelectorAll('.cell-in').forEach(c => c.classList.add('in')), 150, timers);
  },
};

/* ───────── Màn 3 · Pha 2: liệt kê các cách chia theo giờ ───────── */
const s3 = {
  ask: 'E-MIT xử lý thế nào? (Pha 2/3)', src: 'live',
  title: () => 'Pha 2 · Mỗi luồng liệt kê các cách chia lượt qua từng giờ',
  caption: ({ run }) => {
    const t = run.results[0].trace[1];
    return t.corridors.map((c, i) => `${laneName(i)}: ${c.feasible_candidates} trong ${c.raw_combinations} cách dùng được`).join(' · ') + '.';
  },
  detail: () => 'Tổ hợp 0–1 (Thuật toán 2, Hình 6 của bài báo): với số lượt mỗi luồng đã nhận ở Pha 1, liệt kê mọi cách chia cho hai giờ; '
    + 'chỉ những cách thoả điều kiện của thuật toán được giữ làm ứng viên cho Pha 3.',
  mount({ scn, run }, stage, controls, timers) {
    const svg = canvas('Các cách chia lượt của từng luồng qua hai giờ; chỉ một số cách hợp lệ');
    const t2 = run.results[0].trace[1];
    const panelW = 430;
    t2.corridors.forEach((c, i) => {
      const px = 40 + i * (panelW + 20);
      svg.appendChild(el('rect', { x: px, y: 40, width: panelW, height: 340, rx: 16, class: 'panel' }));
      svg.appendChild(el('text', { x: px + 22, y: 82, class: 't-panel', fill: laneColor(i), text: `${laneName(i)} · ${c.A_w} lượt` }));
      const grid = candidateGrid(c, scn.capacities.length);
      const list = grid || c.candidates.map(k => ({ quota: k.quota, feasible: true }));
      const cw = Math.min(50, (panelW - 44) / list.length - 8), step = cw + 8;
      list.forEach((cand, k) => {
        const cx = px + 22 + k * step, cy = 130, ch = 150;
        const g = el('g', { class: 'chip ' + (cand.feasible ? 'ok' : 'no') });
        g.appendChild(el('rect', { x: cx, y: cy, width: cw, height: ch, rx: 10, class: 'chip-box', style: `--c:${laneColor(i)}` }));
        const bw = (cw - 14) / 2, scale = (ch - 44) / Math.max(1, c.A_w);
        cand.quota.forEach((q, t) => {
          const bh = Math.max(q > 0 ? 3 : 0, q * scale);
          g.appendChild(el('rect', { x: cx + 5 + t * (bw + 4), y: cy + ch - 10 - bh, width: bw, height: bh, rx: 3, class: 'chip-bar', style: `--c:${laneColor(i)}` }));
          g.appendChild(el('text', { x: cx + 5 + t * (bw + 4) + bw / 2, y: cy + ch - 14 - bh, 'text-anchor': 'middle', class: 't-num', text: q }));
        });
        if (!cand.feasible) g.appendChild(el('path', { d: `M${cx + cw / 2 - 7} ${cy - 22} l14 14 m0 -14 l-14 14`, class: 'x-mark' }));
        g.style.transitionDelay = (reduced() ? 0 : k * 70) + 'ms';
        svg.appendChild(g);
      });
      svg.appendChild(el('text', { x: px + 22, y: 330, class: 't-sub', text: 'Mỗi ô: số lượt giờ 1 (trái) và giờ 2 (phải)' }));
      svg.appendChild(el('text', { x: px + 22, y: 358, class: 't-count ' + 'ok', text: `${c.feasible_candidates}/${c.raw_combinations} hợp lệ` }));
    });
    stage.appendChild(svg);
    later(() => svg.querySelectorAll('.chip').forEach(g => g.classList.add('in')), 150, timers);
    later(() => svg.querySelectorAll('.chip.no').forEach(g => g.classList.add('dim')), 1300, timers);
  },
};

/* ───────── Màn 4 · Pha 3: chọn tổ hợp ───────── */
const s4 = {
  ask: 'E-MIT xử lý thế nào? (Pha 3/3)', src: 'live',
  title: () => 'Pha 3 · Chọn một cách cho mỗi luồng sao cho khớp năng lực từng giờ',
  caption: ({ scn, run }) => {
    const E = method(run, 'E-MIT');
    return `Kết quả: ${scn.capacities.map((c, t) => `giờ ${t + 1} dùng đủ ${E.quotas.reduce((a, r) => a + r[t], 0)}/${c} lượt`).join(' · ')}.`;
  },
  detail: () => 'Tìm kiếm theo lớp có quay lui (đường ngắn nhất cải biên, §4.3 và Hình 7 của bài báo) chọn một ứng viên cho mỗi luồng, '
    + 'sao cho tổng hạn ngạch từng giờ không vượt năng lực và mục tiêu J nhỏ nhất trong tập ứng viên đã có. '
    + 'Đây là tối ưu trong tập ứng viên, không phải tuyên bố tối ưu toàn cục.',
  mount({ scn, run }, stage, controls, timers) {
    const svg = canvas('Đồ thị phân lớp: chọn một cách chia cho mỗi luồng');
    const E = method(run, 'E-MIT');
    const g = layeredGraph(scn, E.trace[1], E.trace[2]);
    if (!g) { stage.appendChild(html('p', { class: 'note', text: 'Đồ thị chỉ vẽ cho ví dụ hai luồng.' })); return; }
    const colX = [250, 470], nodeW = 110, nodeH = 64;
    const posY = (layer, idx, n) => 70 + ((idx + .5) * (300 / Math.max(n, 1)));
    const pos = (layer, idx) => ({ x: colX[layer], y: posY(layer, idx, g.nodes[layer].length) });
    svg.appendChild(el('text', { x: colX[0] + nodeW / 2, y: 36, 'text-anchor': 'middle', class: 't-panel', fill: laneColor(0), text: laneName(0) }));
    svg.appendChild(el('text', { x: colX[1] + nodeW / 2, y: 36, 'text-anchor': 'middle', class: 't-panel', fill: laneColor(1), text: laneName(1) }));
    const edgeEls = [];
    const startPt = { x: 60, y: 220 };
    const curve = (a, b) => `M${a.x} ${a.y} C ${(a.x + b.x) / 2} ${a.y}, ${(a.x + b.x) / 2} ${b.y}, ${b.x} ${b.y}`;
    // Cạnh từ điểm đầu vào lớp 1
    g.nodes[0].forEach((n, i) => {
      const a = startPt, b = { x: pos(0, i).x, y: pos(0, i).y };
      const chosen = g.chosen[0] === i;
      const e = el('path', { d: curve(a, b), class: 'edge ' + (chosen ? 'chosen' : 'faint') });
      edgeEls.push(e); svg.appendChild(e);
    });
    g.edges.forEach(ed => {
      const a = { x: pos(0, ed.from).x + nodeW, y: pos(0, ed.from).y }, b = { x: pos(1, ed.to).x, y: pos(1, ed.to).y };
      const chosen = g.chosen[0] === ed.from && g.chosen[1] === ed.to;
      const cls = 'edge ' + (chosen ? 'chosen' : ed.over && g.pruneCountMatches ? 'pruned' : 'faint');
      const e = el('path', { d: curve(a, b), class: cls });
      edgeEls.push(e); svg.appendChild(e);
      if (ed.over && g.pruneCountMatches && !chosen) {
        const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        svg.appendChild(el('path', { d: `M${mx - 7} ${my - 7} l14 14 m0 -14 l-14 14`, class: 'x-mark' }));
        const t = ed.cum.findIndex((q, k) => q > scn.capacities[k]);
        svg.appendChild(el('text', { x: mx, y: my - 13, 'text-anchor': 'middle', class: 't-prune', text: `giờ ${t + 1}: ${ed.cum[t]} > ${scn.capacities[t]} lượt` }));
      }
    });
    svg.appendChild(el('circle', { cx: startPt.x, cy: startPt.y, r: 10, class: 'node-dot' }));
    // Nút
    g.nodes.forEach((layer, li) => layer.forEach((n, i) => {
      const { x, y } = pos(li, i);
      const chosen = g.chosen[li] === i;
      const grp = el('g', { class: 'gnode' + (chosen ? ' chosen' : '') });
      grp.appendChild(el('rect', { x, y: y - nodeH / 2, width: nodeW, height: nodeH, rx: 12, class: 'gnode-box', style: `--c:${laneColor(li)}` }));
      const bw = 26, base = y + nodeH / 2 - 10, sc = 36 / Math.max(1, Math.max(...n.quota, 1));
      n.quota.forEach((q, t) => {
        const bh = Math.max(q > 0 ? 3 : 0, q * sc);
        grp.appendChild(el('rect', { x: x + 20 + t * 40, y: base - bh, width: bw, height: bh, rx: 3, class: 'chip-bar', style: `--c:${laneColor(li)}` }));
        grp.appendChild(el('text', { x: x + 20 + t * 40 + bw / 2, y: base - bh - 4, 'text-anchor': 'middle', class: 't-num', text: q }));
      });
      svg.appendChild(grp);
    }));
    // Kết quả theo giờ
    const rx = 690;
    svg.appendChild(el('text', { x: rx, y: 36, class: 't-panel', fill: 'var(--ink)', text: 'Lượt mỗi giờ' }));
    scn.capacities.forEach((cap, t) => {
      const cx = rx + t * 130;
      svg.appendChild(el('text', { x: cx, y: 76, class: 't-axis', text: clock(scn, t * scn.tau) }));
      let k = 0;
      E.quotas.forEach((row, li) => {
        for (let c = 0; c < row[t]; c++) {
          svg.appendChild(el('rect', { x: cx, y: 88 + k * 30, width: 100, height: 24, rx: 6, class: 'res-cell', fill: laneColor(li) }));
          k++;
        }
      });
      for (; k < cap; k++) svg.appendChild(el('rect', { x: cx, y: 88 + k * 30, width: 100, height: 24, rx: 6, class: 'slot off', style: 'stroke-dasharray:4 3' }));
    });
    stage.appendChild(svg);
    // Hiện dần
    svg.querySelectorAll('.edge').forEach(e => { const L = e.getTotalLength(); e.style.strokeDasharray = L; e.style.strokeDashoffset = reduced() ? 0 : L; });
    later(() => svg.querySelectorAll('.edge').forEach(e => { e.classList.add('draw'); e.style.strokeDashoffset = 0; }), 200, timers);
    later(() => svg.classList.add('picked'), 1500, timers);
  },
};

/* ───────── Màn 5 · Lịch cất cánh ───────── */
function laneLayout(scn, top) { return scn.corridors.map((c, i) => top + i * 110); }

function schedulePicture(scn, run, m, opts) {
  const { hours, tmax } = timeAxis(scn, run);
  const compact = !!opts.compact;
  const svg = opts.svg || canvas('Lịch cất cánh');
  const yTop = opts.yTop, yBot = opts.yBot;
  hourAxis(svg, scn, hours, tmax, yTop, yBot, { tint: true, showTint: true });
  const laneY = scn.corridors.map((c, i) => yTop + (yBot - yTop) * (i + 1) / (scn.corridors.length + 1));
  scn.corridors.forEach((c, i) => {
    svg.appendChild(el('line', { x1: X0, x2: X1, y1: laneY[i], y2: laneY[i], class: 'lane-line' }));
    laneChip(svg, i, laneY[i]);
  });
  // Vạch mốc tiếp nhận (Eq.8: τ/q phút một mốc)
  m.periods.forEach(per => per.corridors.forEach((pc, i) => {
    if (!pc.quota || !pc.slot_span) return;
    for (let k = 0; k < pc.quota; k++) {
      const x = xAt(per.period * scn.tau + k * pc.slot_span, tmax);
      svg.appendChild(el('line', { x1: x, x2: x, y1: laneY[i] - 16, y2: laneY[i] + 16, class: 'slot-tick' }));
    }
  }));
  const size = compact ? 22 : 30;
  const movers = [];
  m.flights.forEach(f => {
    const i = scn.corridors.findIndex(c => c.id === f.corridor);
    const xe = xAt(f.etot, tmax), xc = xAt(f.ctot, tmax);
    if (f.delay > 0) svg.appendChild(el('line', { x1: xe, x2: xc, y1: laneY[i], y2: laneY[i], class: 'delay-line ' + (opts.cls || 'emit') }));
    svg.appendChild(el('circle', { cx: xe, cy: laneY[i], r: 3.5, class: 'etot-dot' }));
    const g = plane(opts.animate ? xe : xc, laneY[i], size, 'sched ' + (opts.cls || 'emit'), `${f.id}: dự kiến ${clock(scn, f.etot)}, cất cánh ${clock(scn, f.ctot)}${f.delay > 0 ? ` (chờ ${nf(f.delay, 0)} phút)` : ''}`);
    g.style.transition = 'transform 900ms cubic-bezier(.3,.7,.2,1)';
    movers.push({ g, xc, y: laneY[i] });
    svg.appendChild(g);
  });
  return { svg, movers, size };
}

const s5 = {
  ask: 'Kết quả của E-MIT trông ra sao?', src: 'live',
  title: () => 'Lịch cất cánh của E-MIT: mỗi chuyến vào đúng một mốc tiếp nhận',
  caption: ({ run }) => {
    const E = method(run, 'E-MIT'), n = E.flights.length, d = delayedCount(E);
    const worst = Math.max(...E.flights.map(f => f.delay));
    return `${n} chuyến, ${d} chuyến bị chậm, chậm nhất ${nf(worst, 0)} phút.`;
  },
  detail: ({ run }) => 'Các vạch trên đường bay là các mốc tiếp nhận, hai mốc liền nhau cách τ/q phút (Eq. 8 của bài báo); chuyến vào mốc theo thứ tự đến. '
    + 'Chấm nhỏ là giờ dự kiến cất cánh, đoạn nối là thời gian chờ.',
  mount({ scn, run }, stage, controls, timers) {
    const E = method(run, 'E-MIT');
    const { movers } = (() => {
      const r = schedulePicture(scn, run, E, { yTop: 24, yBot: 372, animate: true, cls: 'emit' });
      stage.appendChild(r.svg); return { movers: r.movers, svg: r.svg };
    })();
    // Vị trí xuất phát = giờ dự kiến; chạy tới giờ cất cánh
    const starts = E.flights.map(f => xAt(f.etot, timeAxis(scn, run).tmax));
    const run1 = () => {
      movers.forEach(({ g, y }, k) => {
        g.style.transition = 'none';
        g.style.transform = `translate(${starts[k] - 15}px, ${y - 15}px)`;
      });
      void stage.offsetWidth;
      movers.forEach(({ g, xc, y }, k) => {
        g.style.transition = reduced() ? 'none' : `transform 1000ms cubic-bezier(.3,.7,.2,1) ${k * 140}ms`;
        g.style.transform = `translate(${xc - 15}px, ${y - 15}px)`;
      });
    };
    controls.appendChild(html('button', { type: 'button', class: 'btn ghost', onclick: run1 }, '↻ Xem lại'));
    later(run1, 500, timers);
  },
};

/* ───────── Màn 6 · So sánh ───────── */
const s6 = {
  ask: 'So với các phương án khác thì sao?', src: 'live',
  title: ({ run }) => compareHeadline(run),
  caption: ({ run }) => {
    const b = baselineOf(run);
    return `So với ${b.name}, cùng ví dụ, cùng cách xếp chuyến vào mốc. Cột thấp hơn là tốt hơn.`;
  },
  detail: () => 'Cả ba phương án dùng cùng đầu vào, cùng cách xếp chuyến vào mốc và cùng cách tính chi phí; chỉ khác cách chia hạn ngạch. '
    + 'Ví dụ này chỉ có 10 chuyến, nên chỉ cho thấy cách các phương án khác nhau chứ chưa chứng minh phương án nào tốt hơn nói chung. '
    + 'Dấu * ở Need-based*: chia năng lực kỳ suy giảm theo tỷ lệ số chuyến mới của từng luồng. Công thức in trong bài nhân tỷ lệ này với năng lực thường K nên tổng không khớp năng lực kỳ suy giảm; nhóm dùng cách chia này cho cả ca Huang lẫn Tân Sơn Nhất.',
  mount({ scn, run }, stage, controls, timers) {
    const svg = canvas('So sánh ba phương án trên bốn chỉ số');
    const groups = METRICS.length, gw = 215, gx0 = 40, base = 215, maxH = 130;
    const bars = [];
    METRICS.forEach((mt, gi) => {
      const vals = METHODS.map(M => method(run, M.key).metrics[mt.key]);
      const vmax = Math.max(...vals, 1e-9), vmin = Math.min(...vals);
      const gx = gx0 + gi * (gw + 15);
      METHODS.forEach((M, mi) => {
        const v = vals[mi], h = Math.max(2, (v / vmax) * maxH), bx = gx + 20 + mi * 58;
        const best = v === vmin;
        const r = el('rect', { x: bx, y: base - h, width: 46, height: h, rx: 6, class: 'bar ' + M.cls + (best ? ' best' : ''), 'data-m': M.key });
        r.style.transformOrigin = `${bx}px ${base}px`;
        r.style.transitionDelay = (reduced() ? 0 : mi * 90 + gi * 60) + 'ms';
        bars.push(r); svg.appendChild(r);
        svg.appendChild(el('text', { x: bx + 23, y: base - h - 8, 'text-anchor': 'middle', class: 't-num' + (best ? ' best' : ''), text: mt.fmt(v) }));
      });
      svg.appendChild(el('text', { x: gx + 20 + 87, y: base + 24, 'text-anchor': 'middle', class: 't-metric', text: mt.label }));
    });
    // Bảng chú giải phương án, bấm để xem lịch của phương án đó
    let current = 'E-MIT';
    const lane = el('g', {});
    svg.appendChild(el('line', { x1: 40, x2: 920, y1: 262, y2: 262, class: 'sep' }));
    svg.appendChild(lane);
    function drawLane() {
      lane.replaceChildren();
      const M = METHODS.find(x => x.key === current), m = method(run, current);
      const r = schedulePicture(scn, run, m, { svg: lane, yTop: 280, yBot: 410, compact: true, cls: M.cls });
      svg.querySelectorAll('.bar').forEach(b => b.classList.toggle('sel', b.dataset.m === current));
    }
    const seg = html('div', { class: 'seg', role: 'group', 'aria-label': 'Xem lịch của phương án' },
      ...METHODS.map(M => html('button', { type: 'button', class: 'm-' + M.cls, 'aria-pressed': String(M.key === current), onclick: () => {
        current = M.key; [...seg.children].forEach((b, i) => b.setAttribute('aria-pressed', String(METHODS[i].key === current))); drawLane();
      } }, M.label)));
    controls.appendChild(seg);
    stage.appendChild(svg);
    drawLane();
    later(() => bars.forEach(b => b.classList.add('in')), 150, timers);
  },
};

export const SCENES = [s1, s2, s3, s4, s5, s6];
