// Màn "Hai cách chia chạy song song": phát lại đúng giờ yêu cầu và giờ tiếp nhận từng chuyến mà /api/solve trả về.
// Không tính gì mới ngoài cộng dồn chi phí điều tiết (độ chậm × đơn giá) theo thời gian; cuối ngày bằng đúng Cost_ctl của bộ giải.
import { el, html, canvas, reduced } from './draw.js';
import { nf } from './derive.js';

const KEY = { emit: 'EMIT_HUANG_THREE_STAGE_RESTRICTED', rate: 'RATE_HUANG_INTEGERIZED', need: 'NEED_SECTOR_SHARE_TSN_STAR' };
const NAME = { emit: 'E-MIT', rate: 'Rate-based', need: 'Need-based*' };
const GROUPS = ['G1', 'G2', 'G3', 'G4', 'G5'];
// Hình học màn radar: mỗi bảng là một màn radar tối; 5 luồng tỏa ra từ sector (G1–G3 bên trái, G4–G5 bên phải).
const ANG = [215, 180, 145, 35, 325].map(d => d * Math.PI / 180);
const R = 46, FAR = 186, SPEED = 3;              // bán kính sector, đầu luồng (px), tốc độ bay trên màn (px/phút)
const FLY = (FAR - R) / SPEED, INSIDE = 6;        // phút bay từ đầu luồng vào sector, phút mờ dần trong sector
const TAIL = 60, MIN_PER_SEC = 30;                // phút phát thêm sau chuyến cuối, tốc độ phát lại (phút/giây)
const CX = [240, 720], CY = 145, BOX = { w: 456, y0: 4, y1: 286 }, VH = 392;   // radar phía trên, biểu đồ số chuyến đang chờ phía dưới
const CH = { x0: 120, x1: 900, y0: 302, y1: 366 }, GRID = 2, BEAT_MS = 2400;
const HOLD_MAX = 6, PLANE = 18, PLANE_HOLD = 12;

const clockText = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

// Phương án đối chứng tốt hơn theo Cost_ctl (hòa thì lấy Rate-based)
function rivalKey(sol) {
  const r = sol.methods[KEY.rate].metrics.Cost_ctl, n = sol.methods[KEY.need].metrics.Cost_ctl;
  return n < r - 1e-6 ? 'need' : 'rate';
}

export function raceData(sol) {
  const info = sol.scenario_info, tau = info.tau_min;
  const side = key => {
    const m = sol.methods[KEY[key]];
    const fl = m.flights.map(f => ({ id: f.id, g: GROUPS.indexOf(f.group), req: f.requested, sch: f.scheduled, rate: f.rate_per_min, ctl: f.in_ctl }))
      .sort((a, b) => a.req - b.req || (a.id < b.id ? -1 : 1));
    const quota = (m.quota_plan || []).map(r => GROUPS.map(g => r[g]));   // hạn ngạch từng kỳ, theo thứ tự G1–G5
    return { key, name: NAME[key], fl, total: m.metrics.Cost_ctl, quota };
  };
  const rk = rivalKey(sol), a = side('emit'), b = side(rk);
  const same = Math.abs(sol.methods[KEY.rate].metrics.Cost_ctl - sol.methods[KEY.need].metrics.Cost_ctl) < 1e-6;
  const last = Math.max(...a.fl.concat(b.fl).map(f => f.sch));
  return { tau, red: info.reduced_periods, caps: info.capacities, P: info.periods, scenario: sol.request.scenario,
    end: Math.min(info.periods * tau, last + TAIL), sides: [a, b], same, gain: 1 - a.total / b.total };
}

// Chi phí điều tiết cộng dồn tới phút t, chỉ trên tập tính chi phí (như Cost_ctl)
export function costAt(side, t) {
  let s = 0;
  for (const f of side.fl) if (f.ctl) s += f.rate * Math.max(0, Math.min(t, f.sch) - f.req);
  return s;
}

const rivalName = d => d.sides[1].name + (d.same ? ' (= Need-based*)' : '');

// Số chuyến đang chờ (đã tới giờ yêu cầu, chưa tới giờ được nhận) tại phút t
export const heldAt = (side, t) => side.fl.reduce((n, f) => n + (f.req <= t && t < f.sch ? 1 : 0), 0);
const meanWait = (side, g) => { const a = side.fl.filter(f => f.g === g); return a.reduce((s, f) => s + f.sch - f.req, 0) / a.length; };
const qText = q => q.join('·');

// Các nhịp dừng: mỗi nhịp một câu, mọi con số lấy từ kết quả bộ giải
export function raceBeats(d) {
  const [A, B] = d.sides, r0 = Math.min(...d.red), r1 = Math.max(...d.red) + 1;
  const normal = Math.max(...d.caps), cut = d.caps[r0];
  const qa = A.quota[r0] || [], qb = B.quota[r0] || [];
  const zeroA = GROUPS.filter((g, k) => qa[k] === 0), zeroB = GROUPS.filter((g, k) => qb[k] === 0);
  const keepA = GROUPS.filter((g, k) => qa[k] > 0);
  const rv = B.name;
  const beats = [{ t: r0 * d.tau + 1, text: `Thời tiết xấu: phân khu chỉ nhận ${cut} thay vì ${normal} lượt mỗi kỳ.`, hl: 'storm' }];
  const how = zeroA.length && !zeroB.length
    ? `E‑MIT dồn ${cut} lượt cho ${keepA.join(', ')} và cắt ${zeroA.join(', ')} về 0; ${rv} chia cho cả 5 luồng (${qText(qb)}).`
    : `Hai cách chia ${cut} lượt khác nhau: E‑MIT ${qText(qa)}, ${rv} ${qText(qb)} (G1→G5).`;
  beats.push({ t: r0 * d.tau + 22, text: how, hl: 'quota' });
  // sau thời tiết xấu: cuối kỳ nào hai bên chênh số chuyến còn chờ nhiều nhất (cùng cách đếm với Bảng 4.4 của báo cáo)
  let best = null;
  for (let k = r1; k <= r1 + 4; k++) {
    const t = k * d.tau - 1;   // một phút trước mốc cuối kỳ k: chuyến còn chờ là chuyến đã yêu cầu mà chưa được tiếp nhận hết kỳ k
    if (t > d.end) break;
    const a = heldAt(A, t), b = heldAt(B, t);
    if (!best || b - a > best.b - best.a) best = { t, k, a, b };
  }
  if (best && best.b - best.a >= 3) beats.push({ t: best.t, text: `Cuối kỳ ${best.k}: E‑MIT còn ${best.a} chuyến chờ, ${rv} còn ${best.b}. Tồn đọng của E‑MIT được xử lý nhanh hơn.`, hl: 'chart' });
  else beats.push({ t: (r1 + 1) * d.tau, text: `Hết thời tiết xấu: hai bên còn số chuyến chờ gần như nhau; chênh lệch chi phí đến từ việc chuyến nào phải chờ.`, hl: 'chart' });
  const w = GROUPS.map((g, k) => ({ g, a: meanWait(A, k), b: meanWait(B, k) })).sort((x, y) => (y.a - y.b) - (x.a - x.b))[0];
  beats.push({ t: d.end, text: `Cuối ngày: chi phí điều tiết của E‑MIT thấp hơn ${nf(d.gain * 100, 1)}%. Cái giá: ${w.g} có độ chậm trung bình ${nf(w.a, 0)} phút (${rv}: ${nf(w.b, 0)}).`, hl: 'end' });
  return beats;
}

export const raceScene = {
  id: 'tsn-race', ask: 'Cùng 144 chuyến, cùng thời tiết: hai cách chia khác nhau thế nào?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && (proof.tsnE2 || proof.tsn);   // mở sẵn E2: kịch bản thấy rõ khác biệt
    if (!sol) return 'Hai cách chia hạn ngạch chạy song song';
    const d = raceData(sol);
    return `Chạy song song: E-MIT rẻ hơn ${d.sides[1].name} ${nf(d.gain * 100, 1)}% (${d.scenario})`;
  },
  caption: () => 'Tàu nối đuôi vào phân khu theo giờ bộ giải cấp. Thời tiết xấu: số cạnh luồng là hạn ngạch (đỏ = 0); chấm cam là số chuyến đang chờ.',
  detail: () => 'Phát lại đúng giờ yêu cầu và giờ tiếp nhận của từng chuyến mà bộ giải trả về khi mở trang (năng lực kỳ suy giảm 12 lượt, α = β = 1). '
    + 'Chuyến chờ ở đầu luồng từ giờ yêu cầu tới giờ được tiếp nhận, rồi bay vào; khoảng cách giữa hai tàu trên một luồng là khoảng cách thời gian giữa hai mốc tiếp nhận (Minute-in-Trail). '
    + 'Đồng hồ chi phí cộng độ chậm × đơn giá của các chuyến trong tập tính chi phí; cuối ngày bằng đúng chi phí điều tiết bộ giải báo. '
    + 'Bên phải là phương án đối chứng tốt hơn trong Rate-based và Need-based*. Màn radar, mây dông và đường bay chỉ để minh họa thứ tự và nhịp tiếp nhận, không phải quỹ đạo hay thời tiết thật.',
  mount(ctx, stage, controls) {
    const proof = ctx.proof || {};
    const sols = { E1: proof.tsn, E2: proof.tsnE2 };
    if (!sols.E1) { stage.appendChild(html('div', { class: 'note error' }, html('p', { text: 'Chưa tải được kết quả Tân Sơn Nhất.' }))); return; }
    let scn = sols.E2 ? 'E2' : 'E1', d = null, t = 0, playing = false, lastNow = 0, view = null;
    let beats = [], nextBeat = 0, holdUntil = 0;
    const captionEl = document.getElementById('caption'), baseCaption = captionEl ? captionEl.textContent : '';

    const btnPlay = html('button', { class: 'btn', type: 'button', text: '▶ Chạy' });
    const btnAgain = html('button', { class: 'btn ghost', type: 'button', text: '↺ Xem lại' });
    const scns = ['E1', 'E2'].filter(k => sols[k]);
    const segBtns = scns.map(k => html('button', { type: 'button', 'aria-pressed': String(k === scn), text: k === 'E1' ? 'E1 cân bằng' : 'E2 lệch' }));
    const seg = html('div', { class: 'seg', role: 'group', 'aria-label': 'Kịch bản' }, ...segBtns);
    controls.append(seg, btnPlay, btnAgain, html('a', { class: 'btn ghost', href: '/tsn/' }, 'Mở radar đầy đủ →'));

    function stormDefs(svg) {
      const defs = svg.querySelector('defs');
      const rg = el('radialGradient', { id: 'race-storm-g' },
        el('stop', { offset: '0%', 'stop-color': '#f59e0b', 'stop-opacity': '.62' }),
        el('stop', { offset: '55%', 'stop-color': '#d97706', 'stop-opacity': '.28' }),
        el('stop', { offset: '100%', 'stop-color': '#b45309', 'stop-opacity': '0' }));
      const sg = el('linearGradient', { id: 'race-sweep-g', x1: '0', y1: '0', x2: '1', y2: '0' },
        el('stop', { offset: '0%', 'stop-color': '#5eead4', 'stop-opacity': '0' }),
        el('stop', { offset: '100%', 'stop-color': '#5eead4', 'stop-opacity': '.22' }));
      defs.append(rg, sg);
    }

    function build() {
      d = raceData(sols[scn]);
      const svg = canvas(`Hai màn radar chạy song song: E-MIT và ${rivalName(d)}, kịch bản ${scn}`);
      svg.classList.add('race-svg'); svg.setAttribute('viewBox', `0 0 960 ${VH}`);
      stormDefs(svg);
      const panels = d.sides.map((side, i) => {
        const cx = CX[i], cy = CY, x0 = cx - BOX.w / 2, g = el('g', { class: 'race-panel' });
        // màn radar
        const clipId = 'race-clip-' + i;
        g.appendChild(el('clipPath', { id: clipId }, el('rect', { x: x0, y: BOX.y0, width: BOX.w, height: BOX.y1 - BOX.y0, rx: 16 })));
        g.appendChild(el('rect', { x: x0, y: BOX.y0, width: BOX.w, height: BOX.y1 - BOX.y0, rx: 16, class: 'race-scope' }));
        const sc = el('g', { 'clip-path': `url(#${clipId})` });
        [70, 120, 170, 220].forEach(r => sc.appendChild(el('circle', { cx, cy, r, class: 'race-range' })));
        const sweep = el('g', { class: 'race-sweep', style: `transform-origin:${cx}px ${cy}px` });
        const a2 = 30 * Math.PI / 180, RR = 260;
        sweep.appendChild(el('path', { d: `M${cx} ${cy}L${cx + RR} ${cy}A${RR} ${RR} 0 0 0 ${(cx + RR * Math.cos(-a2)).toFixed(1)} ${(cy + RR * Math.sin(-a2)).toFixed(1)}Z`, fill: 'url(#race-sweep-g)', transform: `rotate(30 ${cx} ${cy})` }));
        sweep.appendChild(el('line', { x1: cx, y1: cy, x2: cx + RR, y2: cy, class: 'race-sweep-line', transform: `rotate(30 ${cx} ${cy})` }));
        sc.appendChild(sweep);
        // mây dông: chỉ hiện trong các kỳ suy giảm
        const storm = el('g', { class: 'race-storm' });
        const spin = el('g', { class: 'race-storm-spin', style: `transform-origin:${cx}px ${cy}px` });
        [[-18, -10, 92, 64], [22, 14, 78, 58], [-4, 26, 70, 50], [30, -24, 60, 44]].forEach(([dx, dy, rx, ry]) =>
          spin.appendChild(el('ellipse', { cx: cx + dx, cy: cy + dy, rx, ry, fill: 'url(#race-storm-g)' })));
        storm.appendChild(spin);
        sc.appendChild(storm);
        const lanes = GROUPS.map((name, k) => {
          const ux = Math.cos(ANG[k]), uy = Math.sin(ANG[k]), px = -uy, py = ux;   // hướng luồng và hướng vuông góc
          const line = el('line', { x1: cx + ux * R, y1: cy + uy * R, x2: cx + ux * FAR, y2: cy + uy * FAR, class: 'race-lane rc' + k });
          sc.appendChild(line);
          const ex = cx + ux * (FAR + 8), ey = cy + uy * (FAR + 8);
          // nhãn tên luồng lệch ra phía xa trục ngang; số chuyến đang chờ ở phía còn lại của đầu luồng
          const sg = uy > 0.01 ? (py > 0 ? 1 : -1) : (py < 0 ? 1 : -1);
          const label = el('text', { x: ex + px * 30 * sg, y: ey + py * 30 * sg + 5, class: 'race-label rc' + k, 'text-anchor': 'middle', text: name });
          const badge = el('g', { class: 'race-badge', opacity: 0 });
          const bx = ex - px * 27 * sg, by = ey - py * 27 * sg;
          badge.append(el('circle', { cx: bx, cy: by, r: 12 }), el('text', { x: bx, y: by + 5, 'text-anchor': 'middle', text: '' }));
          sc.append(label, badge);
          return { ux, uy, px, py, line, label, badge, name, ang: ANG[k] * 180 / Math.PI };
        });
        const core = el('circle', { cx, cy, r: R, class: 'race-core' });
        sc.appendChild(core);
        const planesG = el('g', {});
        sc.appendChild(planesG);
        const clock = el('text', { x: cx, y: cy + 3, class: 'race-clock', 'text-anchor': 'middle', text: '0:00' });
        const per = el('text', { x: cx, y: cy + 21, class: 'race-per', 'text-anchor': 'middle', text: '' });
        const cap = el('text', { x: cx, y: BOX.y1 - 14, class: 'race-capline', 'text-anchor': 'middle', text: '' });
        // tên phương án, đồng hồ chi phí và số chuyến đang chờ: ở khoảng trống phía trên sector
        const mname = el('text', { x: cx, y: BOX.y0 + 24, class: 'race-mname ' + side.key, 'text-anchor': 'middle', text: side.name + (i === 1 && d.same ? ' = Need-based*' : '') });
        const cost = el('text', { x: cx, y: BOX.y0 + 56, class: 'race-cost', 'text-anchor': 'middle', text: '0' });
        const wait = el('text', { x: cx, y: BOX.y0 + 76, class: 'race-wait', 'text-anchor': 'middle', text: '' });
        sc.append(clock, per, cap, mname, cost, wait);
        g.appendChild(sc);
        const planes = side.fl.map(f => {
          const p = el('g', { class: 'rp rc' + f.g, opacity: 0 });
          p.appendChild(el('use', { href: '#plane', width: PLANE, height: PLANE, x: -PLANE / 2, y: -PLANE / 2 }));
          planesG.appendChild(p); return p;
        });
        svg.appendChild(g);
        return { side, cx, cy, lanes, core, storm, cost, wait, clock, per, cap, planes };
      });
      // biểu đồ số chuyến đang chờ theo thời gian, vẽ dần theo đồng hồ; dải hổ phách là các kỳ suy giảm
      const span = d.P * d.tau, xs = v => CH.x0 + (v / span) * (CH.x1 - CH.x0);
      const red0 = Math.min(...d.red) * d.tau, red1 = (Math.max(...d.red) + 1) * d.tau;
      const grid = []; for (let v = 0; v <= d.end; v += GRID) grid.push(v);
      // số chuyến đang chờ nhảy lên xuống theo từng mốc; vẽ trung bình trượt ±10 phút cho dễ so hai đường
      const raw = d.sides.map(sd => grid.map(v => heldAt(sd, v))), W_ = 5;
      const ser = raw.map(r => r.map((_, i) => { const a = r.slice(Math.max(0, i - W_), i + W_ + 1); return a.reduce((x, y) => x + y, 0) / a.length; }));
      const ymax = Math.max(4, Math.ceil(Math.max(...ser.flat()))), ys = n => CH.y1 - (n / ymax) * (CH.y1 - CH.y0);
      const chart = el('g', { class: 'race-chart' });
      const gapFill = el('path', { class: 'race-gap ' + d.sides[1].key });           // vùng dưới đường đối chứng
      const gapMask = el('path', { class: 'race-gapmask' });                          // che vùng dưới đường E-MIT: còn lại = phần hở
      const lineB = el('path', { class: 'race-line ' + d.sides[1].key });
      const lineA = el('path', { class: 'race-line emit' });
      chart.append(gapFill, gapMask, el('rect', { x: xs(red0), y: CH.y0 - 6, width: xs(red1) - xs(red0), height: CH.y1 - CH.y0 + 6, rx: 4, class: 'race-band ch' }), lineB, lineA);
      chart.appendChild(el('line', { x1: CH.x0, x2: CH.x1, y1: CH.y1, y2: CH.y1, class: 'race-axis' }));
      for (let p = 0; p <= d.P; p += 2) chart.appendChild(el('text', { x: xs(p * d.tau), y: CH.y1 + 18, class: 't-axis', 'text-anchor': 'middle', text: 'kỳ ' + (p + 1) }));
      chart.appendChild(el('text', { x: 8, y: CH.y0 + 4, class: 'race-ch-title', text: 'Chuyến đang chờ' }));
      chart.appendChild(el('text', { x: 8, y: CH.y0 + 26, class: 'race-ch-lab emit', text: '— E‑MIT' }));
      chart.appendChild(el('text', { x: 8, y: CH.y0 + 46, class: 'race-ch-lab ' + d.sides[1].key, text: '— ' + d.sides[1].name }));
      chart.appendChild(el('text', { x: CH.x0 - 6, y: ys(ymax) + 4, class: 't-axis', 'text-anchor': 'end', text: String(ymax) }));
      const cursor = el('line', { x1: CH.x0, x2: CH.x0, y1: CH.y0 - 8, y2: CH.y1 + 4, class: 'race-cursor' });
      chart.appendChild(cursor);
      svg.appendChild(chart);
      const chartView = { grid, ser, xs, ys, gapFill, gapMask, lineA, lineB, chart };
      // kết quả cuối ngày: một nhãn lớn đặt giữa hai màn radar
      const gainBox = el('g', { class: 'race-gainbox', opacity: 0 });
      gainBox.appendChild(el('rect', { x: 370, y: CY - 44, width: 220, height: 88, rx: 14 }));
      const gain = el('text', { x: 480, y: CY + 6, class: 't-race-gain', 'text-anchor': 'middle', text: '' });
      const gainSub = el('text', { x: 480, y: CY + 30, class: 't-sub', 'text-anchor': 'middle', text: '' });
      gainBox.append(gain, gainSub);
      svg.append(gainBox);
      stage.replaceChildren(svg);
      view = { svg, panels, cursor, xs, gain, gainSub, gainBox, ch: chartView };
      beats = raceBeats(d); nextBeat = 0; holdUntil = 0;
      const tl = document.getElementById('title');
      if (tl) tl.textContent = `Chạy song song: E‑MIT rẻ hơn ${d.sides[1].name} ${nf(d.gain * 100, 1)}% (${scn})`;
    }

    const place = (p, x, y, deg, s, op) => {
      p.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${deg.toFixed(0)}) scale(${s.toFixed(2)})`);
      p.setAttribute('opacity', op.toFixed(2));
    };

    function draw() {
      const per = Math.min(d.P - 1, Math.floor(t / d.tau)), bad = d.red.includes(per);
      view.panels.forEach(pn => {
        pn.core.classList.toggle('bad', bad);
        pn.storm.classList.toggle('on', bad);
        pn.clock.textContent = clockText(t);
        pn.per.textContent = `kỳ ${per + 1}/${d.P}`;
        pn.cap.textContent = bad ? `Thời tiết xấu · ${d.caps[per]} lượt/kỳ` : `Phân khu nhận ${d.caps[per]} lượt/kỳ`;
        pn.cap.classList.toggle('cut', bad);
        pn.cost.textContent = nf(costAt(pn.side, t), 0);
        const hold = GROUPS.map(() => []);
        pn.side.fl.forEach((f, i) => { if (f.req <= t && t < f.sch) hold[f.g].push(i); });
        const slot = new Map(); hold.forEach(h => h.forEach((i, j) => slot.set(i, j)));
        pn.side.fl.forEach((f, i) => {
          const p = pn.planes[i], L = pn.lanes[f.g], inward = L.ang + 180;
          if (t < f.req || t >= f.sch + FLY + INSIDE) { p.setAttribute('opacity', 0); p.classList.remove('hold'); return; }
          if (t < f.sch) {                       // chờ ở đầu luồng: xếp hàng 3 chiếc một hàng, hàng sau lùi ra ngoài
            const j = slot.get(i), row = Math.floor(j / 3), col = (j % 3) - 1;
            const dist = FAR + 6 + row * 13;
            p.classList.add('hold');
            place(p, pn.cx + L.ux * dist + L.px * col * 13, pn.cy + L.uy * dist + L.py * col * 13, inward, PLANE_HOLD / PLANE, j < HOLD_MAX ? 1 : 0);
            return;
          }
          p.classList.remove('hold');
          const u = t - f.sch;
          if (u < FLY) {                         // bay nối đuôi vào sector
            const dist = FAR - u * SPEED;
            place(p, pn.cx + L.ux * dist, pn.cy + L.uy * dist, inward, 1, Math.min(1, 0.35 + u / 4));
          } else {                               // trong sector: tiến về tâm, nhỏ và mờ dần
            const v = (u - FLY) / INSIDE, dist = R * (1 - v);
            place(p, pn.cx + L.ux * dist, pn.cy + L.uy * dist, inward, 1 - 0.5 * v, 1 - v);
          }
        });
        const q = bad && pn.side.quota[per] ? pn.side.quota[per] : null;   // hạn ngạch chỉ hiện trong kỳ suy giảm
        let waiting = 0;
        pn.lanes.forEach((L, k) => {
          const n = hold[k].length, zero = q !== null && q[k] === 0; waiting += n;
          L.label.textContent = L.name + (q !== null ? ' · ' + q[k] : '');
          L.label.classList.toggle('zero', zero); L.line.classList.toggle('zero', zero);
          L.badge.setAttribute('opacity', n ? 1 : 0); L.badge.lastChild.textContent = String(n);
        });
        pn.wait.textContent = waiting ? `${waiting} chuyến đang chờ` : 'không chuyến nào đang chờ';
        pn.wait.classList.toggle('warn', waiting > 0);
      });
      const C_ = view.ch, n = Math.max(0, Math.min(C_.grid.length - 1, Math.floor(t / GRID)));
      const pts = k => C_.grid.slice(0, n + 1).map((v, i) => `${C_.xs(v).toFixed(1)} ${C_.ys(C_.ser[k][i]).toFixed(1)}`);
      const line = k => 'M' + pts(k).join('L'), area = k => line(k) + `L${C_.xs(C_.grid[n]).toFixed(1)} ${CH.y1}L${CH.x0} ${CH.y1}Z`;
      C_.lineA.setAttribute('d', line(0)); C_.lineB.setAttribute('d', line(1));
      C_.gapFill.setAttribute('d', area(1)); C_.gapMask.setAttribute('d', area(0));
      view.cursor.setAttribute('x1', C_.xs(t)); view.cursor.setAttribute('x2', C_.xs(t));
      const done = t >= d.end;
      view.gain.textContent = `−${nf(d.gain * 100, 1)}%`;
      view.gainSub.textContent = 'E-MIT so với ' + d.sides[1].name;
      view.gainBox.setAttribute('opacity', done ? 1 : 0);
      btnPlay.textContent = playing ? '❚❚ Dừng' : done ? '↺ Chạy lại' : '▶ Chạy';
    }

    // chú thích theo nhịp: thay dòng chú thích dưới hình, nhấn phần hình mà câu đang nói tới
    function showBeat(b) {
      if (captionEl) {
        const i = beats.indexOf(b);
        captionEl.replaceChildren(html('span', { class: 'race-beat' }, html('b', { text: `${i + 1}/${beats.length}` }), ' ' + b.text));
      }
      view.svg.dataset.hl = b ? b.hl : '';
    }
    function resetBeats() {
      nextBeat = beats.findIndex(b => b.t > t); if (nextBeat < 0) nextBeat = beats.length;
      holdUntil = 0; view.svg.dataset.hl = '';
      if (captionEl) captionEl.textContent = baseCaption;
    }
    function frame(now) {
      if (!playing || !view || !view.svg.isConnected) { playing = false; return; }
      if (now < holdUntil) { lastNow = now; requestAnimationFrame(frame); return; }   // đang dừng ở một nhịp
      let nt = Math.min(d.end, t + (now - lastNow) / 1000 * MIN_PER_SEC); lastNow = now;
      const b = beats[nextBeat];
      if (b && nt >= b.t) { nt = b.t; nextBeat++; t = nt; draw(); showBeat(b); holdUntil = now + BEAT_MS; }
      t = nt;
      if (t >= d.end && nextBeat >= beats.length) playing = false;
      draw();
      if (playing) requestAnimationFrame(frame);
    }
    function play() { if (t >= d.end) { t = 0; resetBeats(); } playing = true; lastNow = performance.now(); draw(); requestAnimationFrame(frame); }

    btnPlay.addEventListener('click', () => { if (playing) { playing = false; draw(); } else play(); });
    btnAgain.addEventListener('click', () => { t = 0; resetBeats(); play(); });
    segBtns.forEach((b, k) => b.addEventListener('click', () => {
      scn = scns[k];
      segBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      playing = false; t = 0; build(); resetBeats(); draw(); if (!reduced()) play(); else { t = d.end; draw(); showBeat(beats[beats.length - 1]); }
    }));

    build();
    if (reduced()) { t = d.end; draw(); showBeat(beats[beats.length - 1]); } else { draw(); setTimeout(() => { if (view.svg.isConnected) play(); }, 500); }
  },
};
