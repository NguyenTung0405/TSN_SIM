// Màn "Hai cách chia chạy song song": phát lại đúng giờ yêu cầu và giờ tiếp nhận từng chuyến mà /api/solve trả về.
// Không tính gì mới ngoài cộng dồn chi phí chờ (phút chờ × đơn giá) theo thời gian; cuối ngày bằng đúng Cost_ctl của bộ giải.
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
const CX = [240, 720], CY = 160, BOX = { w: 456, y0: 4, y1: 316 }, VH = 362;   // khung vẽ thấp hơn các màn khác để radar to hơn
const HOLD_MAX = 6, PLANE = 18, PLANE_HOLD = 12;

const clockText = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

// Cách đối chứng tốt hơn theo Cost_ctl (hòa thì lấy Rate-based)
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

// Chi phí chờ cộng dồn tới phút t, chỉ trên nhóm tính chi phí (như Cost_ctl)
export function costAt(side, t) {
  let s = 0;
  for (const f of side.fl) if (f.ctl) s += f.rate * Math.max(0, Math.min(t, f.sch) - f.req);
  return s;
}

const rivalName = d => d.sides[1].name + (d.same ? ' (= Need-based*)' : '');

export const raceScene = {
  id: 'tsn-race', ask: 'Cùng 144 chuyến, cùng thời tiết: hai cách chia khác nhau thế nào?', src: 'live',
  title: ({ proof }) => {
    const sol = proof && (proof.tsnE2 || proof.tsn);   // mở sẵn E2: kịch bản thấy rõ khác biệt
    if (!sol) return 'Hai cách chia hạn ngạch chạy song song';
    const d = raceData(sol);
    return `Chạy song song: E-MIT rẻ hơn ${d.sides[1].name} ${nf(d.gain * 100, 1)}% (${d.scenario})`;
  },
  caption: () => 'Tàu nối đuôi vào sector theo giờ bộ giải cấp. Thời tiết xấu: số cạnh luồng là hạn ngạch (đỏ = 0); chấm cam là số tàu bị giữ.',
  detail: () => 'Phát lại đúng giờ yêu cầu và giờ tiếp nhận của từng chuyến mà bộ giải trả về khi mở trang (năng lực kỳ suy giảm 12 lượt, α = β = 1). '
    + 'Tàu được giữ ở đầu luồng từ giờ yêu cầu tới giờ được nhận, rồi bay vào; khoảng cách giữa hai tàu trên một luồng là khoảng cách thời gian giữa hai slot (Minute-in-Trail). '
    + 'Đồng hồ chi phí cộng phút chờ × đơn giá của các chuyến trong nhóm tính chi phí; cuối ngày bằng đúng chi phí chờ bộ giải báo. '
    + 'Bên phải là cách đối chứng tốt hơn trong Rate-based và Need-based*. Màn radar, mây dông và đường bay chỉ để minh họa thứ tự và nhịp tiếp nhận, không phải quỹ đạo hay thời tiết thật.',
  mount(ctx, stage, controls) {
    const proof = ctx.proof || {};
    const sols = { E1: proof.tsn, E2: proof.tsnE2 };
    if (!sols.E1) { stage.appendChild(html('div', { class: 'note error' }, html('p', { text: 'Chưa tải được kết quả Tân Sơn Nhất.' }))); return; }
    let scn = sols.E2 ? 'E2' : 'E1', d = null, t = 0, playing = false, lastNow = 0, view = null;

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
        const cx = CX[i], cy = CY, x0 = cx - BOX.w / 2, g = el('g', {});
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
          // nhãn tên luồng lệch ra phía xa trục ngang; số tàu bị giữ ở phía còn lại của đầu luồng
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
        // tên phương pháp, đồng hồ chi phí và số tàu bị giữ: ở khoảng trống phía trên sector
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
      // trục thời gian chung, dải hổ phách là các kỳ suy giảm
      const X0 = 70, X1 = 890, ty = 336, xs = v => X0 + (v / (d.P * d.tau)) * (X1 - X0);
      const red0 = Math.min(...d.red) * d.tau, red1 = (Math.max(...d.red) + 1) * d.tau;
      svg.appendChild(el('rect', { x: xs(red0), y: ty - 8, width: xs(red1) - xs(red0), height: 16, rx: 4, class: 'race-band' }));
      svg.appendChild(el('line', { x1: X0, x2: X1, y1: ty, y2: ty, class: 'race-axis' }));
      for (let p = 0; p <= d.P; p += 2) svg.appendChild(el('text', { x: xs(p * d.tau), y: ty + 22, class: 't-axis', 'text-anchor': 'middle', text: 'kỳ ' + (p + 1) }));
      const cursor = el('line', { x1: X0, x2: X0, y1: ty - 12, y2: ty + 12, class: 'race-cursor' });
      svg.appendChild(cursor);
      // kết quả cuối ngày: một nhãn lớn đặt giữa hai màn radar
      const gainBox = el('g', { class: 'race-gainbox', opacity: 0 });
      gainBox.appendChild(el('rect', { x: 370, y: CY - 44, width: 220, height: 88, rx: 14 }));
      const gain = el('text', { x: 480, y: CY + 6, class: 't-race-gain', 'text-anchor': 'middle', text: '' });
      const gainSub = el('text', { x: 480, y: CY + 30, class: 't-sub', 'text-anchor': 'middle', text: '' });
      gainBox.append(gain, gainSub);
      svg.append(gainBox);
      stage.replaceChildren(svg);
      view = { svg, panels, cursor, xs, gain, gainSub, gainBox };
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
        pn.cap.textContent = bad ? `Thời tiết xấu · ${d.caps[per]} lượt/kỳ` : `Sector nhận ${d.caps[per]} lượt/kỳ`;
        pn.cap.classList.toggle('cut', bad);
        pn.cost.textContent = nf(costAt(pn.side, t), 0);
        const hold = GROUPS.map(() => []);
        pn.side.fl.forEach((f, i) => { if (f.req <= t && t < f.sch) hold[f.g].push(i); });
        const slot = new Map(); hold.forEach(h => h.forEach((i, j) => slot.set(i, j)));
        pn.side.fl.forEach((f, i) => {
          const p = pn.planes[i], L = pn.lanes[f.g], inward = L.ang + 180;
          if (t < f.req || t >= f.sch + FLY + INSIDE) { p.setAttribute('opacity', 0); p.classList.remove('hold'); return; }
          if (t < f.sch) {                       // bị giữ ở đầu luồng: xếp hàng 3 chiếc một hàng, hàng sau lùi ra ngoài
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
        pn.wait.textContent = waiting ? `${waiting} chuyến đang bị giữ` : 'không chuyến nào bị giữ';
        pn.wait.classList.toggle('warn', waiting > 0);
      });
      view.cursor.setAttribute('x1', view.xs(t)); view.cursor.setAttribute('x2', view.xs(t));
      const done = t >= d.end;
      view.gain.textContent = `−${nf(d.gain * 100, 1)}%`;
      view.gainSub.textContent = 'E-MIT so với ' + d.sides[1].name;
      view.gainBox.setAttribute('opacity', done ? 1 : 0);
      btnPlay.textContent = playing ? '❚❚ Dừng' : done ? '↺ Chạy lại' : '▶ Chạy';
    }

    function frame(now) {
      if (!playing || !view || !view.svg.isConnected) { playing = false; return; }
      t = Math.min(d.end, t + (now - lastNow) / 1000 * MIN_PER_SEC); lastNow = now;
      if (t >= d.end) playing = false;
      draw();
      if (playing) requestAnimationFrame(frame);
    }
    function play() { if (t >= d.end) t = 0; playing = true; lastNow = performance.now(); draw(); requestAnimationFrame(frame); }

    btnPlay.addEventListener('click', () => { if (playing) { playing = false; draw(); } else play(); });
    btnAgain.addEventListener('click', () => { t = 0; play(); });
    segBtns.forEach((b, k) => b.addEventListener('click', () => {
      scn = scns[k];
      segBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      playing = false; t = 0; build(); draw(); if (!reduced()) play();
    }));

    build();
    if (reduced()) { t = d.end; draw(); } else { draw(); setTimeout(() => { if (view.svg.isConnected) play(); }, 500); }
  },
};
