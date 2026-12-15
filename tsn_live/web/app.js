'use strict';
/* TSN live demo front end. Every number shown comes from GET /api/solve (recomputed by the
   verified tsn_sim engine). This file only draws it; the one derived quantity, accrued waiting
   cost over time, is rate x waiting minutes of the same per-flight records the server returned. */

const NS = 'http://www.w3.org/2000/svg';
const EMIT = 'EMIT_HUANG_THREE_STAGE_RESTRICTED';
const RATE = 'RATE_HUANG_INTEGERIZED';
const NEED = 'NEED_SECTOR_SHARE_TSN_STAR';
const LIT = 'NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC';
const MAIN = [EMIT, RATE, NEED];
const INFO = {
  [EMIT]: { name: 'E-MIT', color: 'var(--emit)', shape: 'mark', dash: '' },
  [RATE]: { name: 'Rate-based', color: 'var(--rate)', shape: 'mark circle', dash: '7 4' },
  [NEED]: { name: 'Need-based*', color: 'var(--need)', shape: 'mark tri', dash: '2 3' },
  [LIT]: { name: 'Need nguyên văn (chẩn đoán)', color: 'var(--normal)', shape: 'mark', dash: '' },
};
const GROUPS = ['G1', 'G2', 'G3', 'G4', 'G5'];
const T_END = 720, GRID = 2, TAU = 60;
const C = 320, R_SECTOR = 74, R_FIX = 214, R_RING = 284;   // sector ở tâm, cổng tiếp nhận giả định (fix) ở đầu mỗi luồng
const SPEED = 3, FLY_MIN = (R_FIX - R_SECTOR) / SPEED, INSIDE_MIN = 8;   // px/phút trên radar; phút bay từ fix vào sector
const PLANE = 20, PLANE_HOLD = 13, HOLD_SHOW = 6;
const PLANE_PATH = 'M31 16 C31 17 30 17.6 28.5 17.9 L21 18.6 L13.5 28.5 C13.2 28.9 12.7 29 12.2 29 L9.6 29 L13.4 18.9 L6.3 19.4 L3.4 22.4 L1.2 22.4 L3 16 L1.2 9.6 L3.4 9.6 L6.3 12.6 L13.4 13.1 L9.6 3 L12.2 3 C12.7 3 13.2 3.1 13.5 3.5 L21 13.4 L28.5 14.1 C30 14.4 31 15 31 16 Z';

const $ = (s) => document.querySelector(s);
const st = { scn: 'E1', cap: 12, beta: 1, view: EMIT, t: 225, playing: false, data: null, prep: null,
  pick: null, sweepCap: null, sweepBeta: null, ctl: null, planes: [], offline: false };

/* ---------- helpers ---------- */
const nf = (n, d = 0) => (n == null || Number.isNaN(n)) ? '–'
  : n.toLocaleString('vi-VN', { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x, d = 1) => (x >= 0 ? '' : '−') + nf(Math.abs(x) * 100, d) + '%';
const sgn = (v, d = 1) => (v > 0 ? '+' : v < 0 ? '−' : '') + nf(Math.abs(v), d) + '%';   // số % có dấu, âm = rẻ hơn
const tfmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
function S(tag, attrs, parent, css) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
  if (css) for (const k in css) e.style.setProperty(k, css[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function H(tag, attrs, html) {
  const e = document.createElement(tag);
  for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
  if (html != null) e.innerHTML = html;
  return e;
}
const clear = (n) => { while (n.firstChild) n.removeChild(n.firstChild); };
const pol = (r, deg) => [C + r * Math.cos(deg * Math.PI / 180), C + r * Math.sin(deg * Math.PI / 180)];
function arc(r, a0, a1) {
  const [x0, y0] = pol(r, a0), [x1, y1] = pol(r, a1);
  return `M${x0.toFixed(2)} ${y0.toFixed(2)} A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
}
const mk = (key) => `<span class="mname"><span class="${INFO[key].shape}" style="--c:${INFO[key].color}"></span>${INFO[key].name}</span>`;
const mkCls = (key) => INFO[key].shape.replace('mark', '').trim();

/* ---------- tooltip ---------- */
const tip = $('#tip');
function showTip(html, ev) {
  tip.innerHTML = html; tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = clamp(ev.clientX + 14, 4, innerWidth - w - 4) + 'px';
  tip.style.top = clamp(ev.clientY + 14, 4, innerHeight - h - 4) + 'px';
}
const hideTip = () => { tip.hidden = true; };

/* ---------- data loading ---------- */
function setBadge(kind, text, title) {
  const b = $('#badge'); b.className = 'badge' + (kind === 'busy' ? ' busy' : kind === 'off' ? ' off' : '');
  b.textContent = text; b.title = title || '';
}
/* ---------- offline snapshot (replay of precomputed solves; never recomputed) ---------- */
function ensureSnapshot() {
  if (window.TSN_SNAPSHOT) return Promise.resolve(true);
  return new Promise((res) => {
    const sc = document.createElement('script'); sc.src = 'snapshot.js';
    sc.onload = () => res(!!window.TSN_SNAPSHOT); sc.onerror = () => res(false);
    document.head.appendChild(sc);
  });
}
function offlineKey(scn, cap, beta) {
  const S0 = window.TSN_SNAPSHOT;
  const b = S0.full_betas.includes(beta) ? beta : 1;
  const caps = b === 1 ? S0.full_caps : [S0.beta_cap];
  const c = caps.reduce((p, q) => (Math.abs(q - cap) < Math.abs(p - cap) ? q : p));
  return { c, b, key: `${scn}|${c}|${b}` };
}
function offlineFull() {
  const k = offlineKey(st.scn, st.cap, st.beta);
  st.cap = k.c; st.beta = k.b;
  return window.TSN_SNAPSHOT.full[k.key];
}
async function load() {
  if (st.ctl) st.ctl.abort();
  st.ctl = new AbortController();
  setBadge('busy', 'Đang tính…');
  $('#recalc').disabled = true;
  try {
    let j;
    if (!st.offline) {
      try {
        const r = await fetch(`/api/solve?scenario=${st.scn}&capacity=${st.cap}&alpha=1&beta=${st.beta}`, { signal: st.ctl.signal });
        j = await r.json();
        if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status));
      } catch (e) {
        if (e.name === 'AbortError') return;
        if (!(e instanceof TypeError)) throw e;      // network failure only; server errors stay errors
        st.offline = true;
      }
    }
    if (st.offline) {
      if (!(await ensureSnapshot())) throw new Error('Không có máy chủ và không tìm thấy snapshot.js. Chạy MO_TSN_LIVE.cmd hoặc xuất snapshot bằng python -B -m tsn_live.export_snapshot.');
      j = offlineFull();
      $('#cap').value = st.cap; $('#cap-val').textContent = st.cap + ' lượt/kỳ'; $('#beta').value = String(st.beta);
    }
    st.data = j; prep(); $('#error').innerHTML = ''; render();
    if (!autoPlayed) {   // lần mở đầu: radar tự chạy từ phút 0 để thấy ngay chuyển động
      autoPlayed = true;
      if (!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) {
        st.t = 0; frame(); setPlaying(true);
        st.stopAt = (Math.max(...j.scenario_info.reduced_periods) + 1) * TAU - 1;   // phút cuối của kỳ suy giảm cuối: chuyến còn chờ nhiều nhất
      }
    }
  } catch (e) {
    if (e.name === 'AbortError') return;
    $('#error').innerHTML = `<div class="err"><b>Không lấy được kết quả.</b> ${String(e.message)}<br>Kiểm tra máy chủ <code>python -B -m tsn_live.server</code> còn chạy.</div>`;
    setBadge('off', 'Mất kết nối máy chủ');
  } finally { $('#recalc').disabled = false; }
}
let debounce = 0, autoPlayed = false;
const reload = (ms = 0) => { clearTimeout(debounce); debounce = setTimeout(load, ms); };

/* ---------- derived series (accrued waiting cost) ---------- */
function prep() {
  const d = st.data, P = { m: {}, grid: [] };
  for (let t = 0; t <= T_END; t += GRID) P.grid.push(t);
  const meta = {};
  for (const f of d.methods[EMIT].flights || []) meta[f.id] = f;
  const accrual = (rows) => P.grid.map((t) => {
    let s = 0;
    for (const f of rows) if (f.in_ctl) s += f.rate * clamp(Math.min(t, f.sched) - f.req, 0, 1e9);
    return s;
  });
  for (const key of [...MAIN, LIT]) {
    const m = d.methods[key];
    if (!m || !m.metrics) { P.m[key] = null; continue; }
    const rows = m.flights.map((f) => ({ id: f.id, g: f.group, req: f.requested, sched: f.scheduled == null ? T_END : f.scheduled,
      delay: f.delay, rate: f.rate_per_min, in_ctl: f.in_ctl, cost: f.cost }))
      .sort((a, b) => a.req - b.req || (a.id < b.id ? -1 : 1));
    const byG = {}; GROUPS.forEach((g) => { byG[g] = []; });
    rows.forEach((r) => byG[r.g].push(r));
    const slots = {}; GROUPS.forEach((g) => { slots[g] = []; });
    const byId = {}; rows.forEach((r) => { byId[r.id] = r; });
    m.slots.forEach((s) => slots[s.group].push({ ...s, fl: s.flight ? byId[s.flight] : null }));
    P.m[key] = { rows, byG, slots, cum: accrual(rows), byId };
  }
  const nrm = d.normal.flights.map((f) => { const b = meta[f.id]; return { rate: b.rate_per_min, in_ctl: b.in_ctl, req: b.requested, sched: f.scheduled }; });
  P.normalCum = accrual(nrm);
  st.prep = P;
}

/* ---------- render all ---------- */
function render() {
  const d = st.data;
  const ref = d.is_reference_case;
  if (st.offline) {
    setBadge('off', 'Ngoài mạng · số đã tính sẵn',
      'Không có máy chủ: trang chỉ phát lại các kết quả đã tính sẵn bằng cùng bộ giải, không tính lại. Điều khiển chỉ chọn được các mức có sẵn.');
    $('#timing').textContent = 'Phát lại snapshot: năng lực chỉ ở các mức 8–20 (bước 2), β chỉ ở năng lực 12. Mở MO_TSN_LIVE.cmd để tính trực tiếp.';
  } else {
    setBadge(ref ? 'ok' : 'off', ref ? 'Tính trực tiếp · cấu hình gốc' : 'Tính trực tiếp · ngoài cấu hình gốc',
      ref ? 'Năng lực 12 lượt/kỳ, β=1: trùng cấu hình của bản đóng băng (tests/test_tsn_live.py đối chiếu từng con số).'
          : 'Cấu hình này không có trong bản đóng băng; số liệu chỉ tồn tại từ lần tính này.');
    $('#timing').textContent = `Giải ba pha ${nf(d.timing_ms.solver_3_stage)} ms · tổng ${nf(d.timing_ms.total)} ms` + (d.cache_hit ? ' · lấy lại từ bộ nhớ đệm của phiên này' : '');
  }
  if (!st.prep.m[st.view]) st.view = EMIT;
  buildViewSeg(); renderHint(); buildDial(); buildBoard(); renderSolve(); renderBenefit(); renderPaper(); renderFoot();
  frame(); drawCum();
}
function buildViewSeg() {
  const seg = $('#seg-view'); clear(seg);
  for (const key of MAIN) {
    if (!st.prep.m[key]) continue;
    const b = H('button', { type: 'button', 'data-v': key, 'aria-pressed': String(st.view === key) },
      `<span class="dot" style="background:${INFO[key].color}"></span>${INFO[key].name}`);
    b.onclick = () => { st.view = key; st.pick = null; $('#slotinfo').textContent = 'Chưa chọn mốc.'; render(); };
    seg.appendChild(b);
  }
}
function renderHint() {
  const si = st.data.scenario_info, dem = si.demand_first_period;
  const total = GROUPS.reduce((a, g) => a + dem[g], 0);
  const cap = st.data.request.reduced_capacity;
  const txt = cap >= total
    ? `Ở mức ${cap} lượt/kỳ, kỳ 3–4 vẫn đủ cho nhu cầu ${total} chuyến/kỳ nên hạn ngạch gần như không tạo khác biệt giữa các phương án.`
    : `Kỳ 3 và 4 chỉ còn ${cap} lượt mỗi kỳ (bình thường ${si.normal_capacity}) trong khi nhu cầu vẫn ${total} chuyến mỗi kỳ (${GROUPS.map((g) => g + ' ' + dem[g]).join(', ')}). Chuyến thừa phải xếp hàng chờ ở cổng của nhóm mình.`;
  $('#problem-hint').textContent = txt;
}

/* ---------- 1. dial ---------- */
const gateAng = (i) => -90 + 36 + 72 * i;
function buildDial() {
  const svg = $('#dial'); clear(svg);
  svg.style.setProperty('--method', INFO[st.view].color);
  const red = st.data.scenario_info.reduced_periods;
  for (let j = 0; j < 12; j++) {
    const a0 = -90 + j * 30 + 0.8, a1 = -90 + (j + 1) * 30 - 0.8;
    S('path', { d: arc(R_RING, a0, a1), class: 'period-ring' + (red.includes(j) ? ' squeeze' : ''), 'data-p': j }, svg);
    const [lx, ly] = pol(R_RING + 21, -90 + j * 30 + 15);
    const tx = S('text', { x: lx, y: ly, class: 'tick', 'text-anchor': 'middle', 'dominant-baseline': 'middle' }, svg);
    tx.textContent = j + 1;
  }
  // màn radar tối bên trong vòng 12 kỳ: vòng cự ly, tia quét, mây dông khi năng lực giảm
  const defs = S('defs', {}, svg);
  const sym = S('symbol', { id: 'tsn-plane', viewBox: '0 0 32 32' }, defs); S('path', { d: PLANE_PATH, fill: 'currentColor' }, sym);
  const rg = S('radialGradient', { id: 'tsn-storm-g' }, defs);
  [['0%', '#f59e0b', .62], ['55%', '#d97706', .28], ['100%', '#b45309', 0]].forEach(([o, c, a]) => S('stop', { offset: o, 'stop-color': c, 'stop-opacity': a }, rg));
  const sg = S('linearGradient', { id: 'tsn-sweep-g', x1: 0, y1: 0, x2: 1, y2: 0 }, defs);
  [['0%', 0], ['100%', .22]].forEach(([o, a]) => S('stop', { offset: o, 'stop-color': '#5eead4', 'stop-opacity': a }, sg));
  S('circle', { cx: C, cy: C, r: R_RING - 12, class: 'scope' }, svg);
  [110, 170, 230].forEach((r) => S('circle', { cx: C, cy: C, r, class: 'range' }, svg));
  const sweep = S('g', { class: 'sweep', style: `transform-origin:${C}px ${C}px` }, svg), RR = R_RING - 12;
  S('path', { d: `M${C} ${C}L${C + RR} ${C}A${RR} ${RR} 0 0 0 ${(C + RR * Math.cos(-Math.PI / 6)).toFixed(1)} ${(C + RR * Math.sin(-Math.PI / 6)).toFixed(1)}Z`, fill: 'url(#tsn-sweep-g)', transform: `rotate(30 ${C} ${C})` }, sweep);
  S('line', { x1: C, y1: C, x2: C + RR, y2: C, class: 'sweep-line', transform: `rotate(30 ${C} ${C})` }, sweep);
  const storm = S('g', { class: 'storm', id: 'storm' }, svg), spin = S('g', { class: 'storm-spin', style: `transform-origin:${C}px ${C}px` }, storm);
  [[-26, -14, 132, 92], [30, 20, 112, 82], [-6, 36, 100, 72], [42, -34, 86, 62]].forEach(([dx, dy, rx, ry]) => S('ellipse', { cx: C + dx, cy: C + dy, rx, ry, fill: 'url(#tsn-storm-g)' }, spin));
  st.lanes = GROUPS.map((g, i) => {
    const a = gateAng(i), ux = Math.cos(a * Math.PI / 180), uy = Math.sin(a * Math.PI / 180), px = -uy, py = ux;
    const [x0, y0] = pol(R_SECTOR, a), [x1, y1] = pol(R_FIX, a);
    const line = S('line', { x1: x0, y1: y0, x2: x1, y2: y1, class: 'lane gc' + i }, svg);
    S('circle', { cx: x1, cy: y1, r: 6, class: 'gate', id: 'gate-' + g }, svg);
    // nhãn luồng một bên cổng tiếp nhận giả định, số chuyến đang chờ bên kia (phía nhãn: xa trục ngang)
    const sg_ = uy > 0.01 ? (py > 0 ? 1 : -1) : (py < 0 ? 1 : -1);
    const t = S('text', { x: x1 + px * 48 * sg_, y: y1 + py * 48 * sg_ + 5, class: 'g-label gc' + i, 'text-anchor': 'middle', id: 'glab-' + g }, svg);
    t.textContent = g;
    const badge = S('g', { class: 'hold-badge', opacity: 0 }, svg);
    const bx = x1 - px * 42 * sg_, by = y1 - py * 42 * sg_;
    S('circle', { cx: bx, cy: by, r: 13 }, badge);
    const bt = S('text', { x: bx, y: by + 5, 'text-anchor': 'middle' }, badge);
    return { ux, uy, px, py, a, line, label: t, badge, bt };
  });
  S('circle', { cx: C, cy: C, r: R_SECTOR, class: 'sector', id: 'sector' }, svg);
  const c1 = S('text', { x: C, y: C - 6, class: 'clock', 'text-anchor': 'middle', id: 'clk' }, svg);
  const c2 = S('text', { x: C, y: C + 16, class: 'clock-sub', 'text-anchor': 'middle', id: 'clk-sub' }, svg);
  const c3 = S('text', { x: C, y: C + 34, class: 'clock-sub', 'text-anchor': 'middle', id: 'clk-sub2' }, svg);
  c1.textContent = ''; c2.textContent = ''; c3.textContent = '';
  { const [hx, hy] = pol(R_SECTOR + 8, -90); S('line', { x1: hx, y1: hy, x2: C, y2: C - R_RING, class: 'hand', id: 'hand' }, svg); }
  const layer = S('g', { id: 'planes' }, svg);
  st.planes = st.prep.m[st.view].rows.map((r) => {
    const g = S('g', { class: 'plane gc' + GROUPS.indexOf(r.g), opacity: 0 }, layer);
    S('use', { href: '#tsn-plane', width: PLANE, height: PLANE, x: -PLANE / 2, y: -PLANE / 2 }, g);
    return g;
  });
}
const gateXY = (gi) => pol(R_SECTOR, gateAng(gi));

function frame() {
  const d = st.data, M = st.prep.m[st.view], t = st.t, col = INFO[st.view].color;
  $('#time').value = t;
  $('#time-val').textContent = `phút ${nf(t, 1)} (${tfmt(t)})`;
  const per = clamp(Math.floor(t / TAU), 0, 11);
  const red = d.scenario_info.reduced_periods;
  document.querySelectorAll('#dial .period-ring').forEach((p) => p.classList.toggle('now', Number(p.dataset.p) === per && !red.includes(per)));
  const hand = pol(R_RING, -90 + t / T_END * 360);
  const h = $('#hand'), h0 = pol(R_SECTOR + 8, -90 + t / T_END * 360);
  h.setAttribute('x1', h0[0]); h.setAttribute('y1', h0[1]); h.setAttribute('x2', hand[0]); h.setAttribute('y2', hand[1]);
  $('#clk').textContent = tfmt(t);
  $('#clk-sub').textContent = `kỳ ${per + 1} / 12`;
  $('#clk-sub2').textContent = red.includes(per) ? `năng lực giảm: ${d.scenario_info.capacities[per]}/kỳ` : `năng lực ${d.scenario_info.capacities[per]}/kỳ`;

  let waiting = 0, inside = 0;
  const waitG = {}; GROUPS.forEach((g) => { waitG[g] = 0; });
  const bad = red.includes(per), qs0 = d.methods[st.view].quota_plan[per];
  $('#sector').classList.toggle('bad', bad); $('#storm').classList.toggle('on', bad);
  // planes are created in M.rows order
  if (!M._idx) { M._idx = new Map(M.rows.map((r, i) => [r.id, i])); }
  const place = (e, x, y, deg, sc, op) => { e.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${deg.toFixed(0)}) scale(${sc.toFixed(2)})`); e.setAttribute('opacity', op.toFixed(2)); };
  GROUPS.forEach((g, gi) => {
    const L = st.lanes[gi], cx0 = C, inward = L.a + 180;
    let rank = 0;
    for (const f of M.byG[g]) {
      const e = st.planes[M._idx.get(f.id)];
      if (t < f.req) { e.setAttribute('opacity', 0); e.classList.remove('hold'); continue; }
      if (t < f.sched) {                      // chờ ở cổng tiếp nhận giả định: 3 chiếc một hàng, hàng sau lùi ra ngoài
        const row = Math.floor(rank / 3), col = rank % 3 - 1, dist = R_FIX + 14 + row * 15;
        e.classList.add('hold');
        place(e, cx0 + L.ux * dist + L.px * col * 15, cx0 + L.uy * dist + L.py * col * 15, inward, PLANE_HOLD / PLANE, rank < HOLD_SHOW ? 1 : 0);
        rank++; waiting++; waitG[g]++;
        continue;
      }
      e.classList.remove('hold'); inside++;
      const u = t - f.sched;
      if (u < FLY_MIN) {                      // bay nối đuôi từ fix vào sector, cách nhau đúng khoảng giữa hai mốc tiếp nhận
        const dist = R_FIX - u * SPEED;
        place(e, cx0 + L.ux * dist, cx0 + L.uy * dist, inward, 1, Math.min(1, .4 + u / 4));
      } else if (u < FLY_MIN + INSIDE_MIN) {  // trong sector: tiến về tâm, nhỏ và mờ dần
        const v = (u - FLY_MIN) / INSIDE_MIN, dist = R_SECTOR * (1 - v);
        place(e, cx0 + L.ux * dist, cx0 + L.uy * dist, inward, 1 - .5 * v, 1 - v);
      } else e.setAttribute('opacity', 0);
    }
    const zero = bad && qs0[g] === 0;
    L.label.textContent = bad ? `${g} · ${qs0[g]}` : g;
    L.label.classList.toggle('zero', zero); L.line.classList.toggle('zero', zero);
    L.badge.setAttribute('opacity', waitG[g] ? 1 : 0); L.bt.textContent = String(waitG[g]);
    const fire = M.slots[g].some((s) => t - s.t >= 0 && t - s.t < 1.6 && s.fl);
    $('#gate-' + g).classList.toggle('fire', fire);
  });
  const total = M.rows.length;
  $('#s-wait').textContent = nf(waiting);
  $('#s-wait-sub').textContent = GROUPS.filter((g) => waitG[g]).map((g) => g + ' ' + waitG[g]).join(' · ') || 'không ai chờ';
  $('#s-in').textContent = nf(inside);
  $('#s-in-sub').textContent = `trong ${total} chuyến`;
  const cap = d.scenario_info.capacities[per], qs = d.methods[st.view].quota_plan[per];
  const qsum = Object.values(qs).reduce((a, b) => a + b, 0);
  $('#s-quota').textContent = `${qsum} / ${cap}`;
  $('#s-quota-sub').textContent = 'lượt cấp / năng lực của kỳ ' + (per + 1);
  const ci = Math.min(Math.round(t / GRID), M.cum.length - 1);
  $('#s-cost').textContent = nf(M.cum[ci]);
  $('#s-cost-sub').textContent = `đến cuối: ${nf(d.methods[st.view].metrics.Cost_ctl)}`;
  drawBoardHead(); drawCumHead();
}

/* ---------- player ---------- */
let last = 0;
function tick(ts) {
  if (!st.playing) return;
  const dt = Math.min(0.1, (ts - last) / 1000); last = ts;
  st.t = Math.min(T_END, st.t + dt * Number($('#speed').value));
  if (st.t >= T_END) { st.playing = false; playLabel(); }
  if (st.stopAt != null && st.t >= st.stopAt) { st.t = st.stopAt; st.stopAt = null; st.playing = false; playLabel(); }
  frame();
  if (st.playing) requestAnimationFrame(tick);
}
function playLabel() { $('#play').textContent = st.playing ? 'Dừng' : 'Chạy'; }
function setPlaying(on) {
  if (on && st.t >= T_END) st.t = 0;
  st.playing = on; playLabel();
  if (!on) st.stopAt = null;
  if (on) { last = performance.now(); requestAnimationFrame(tick); }
}

/* ---------- bảng mốc tiếp nhận ---------- */
const BW = 900, BL = 40, BR = 10, BT = 32, ROW = 36;
const bx = (t) => BL + t / T_END * (BW - BL - BR);
function buildBoard() {
  const svg = $('#board'); clear(svg);
  svg.style.setProperty('--method', INFO[st.view].color);
  const BH = BT + ROW * 5 + 6; svg.setAttribute('viewBox', `0 0 ${BW} ${BH}`);
  const red = st.data.scenario_info.reduced_periods, M = st.prep.m[st.view];
  for (let j = 0; j < 12; j++) {
    if (red.includes(j)) S('rect', { x: bx(j * TAU), y: BT - 4, width: bx(TAU) - bx(0), height: ROW * 5 + 6, class: 'band squeeze' }, svg);
    const tx = S('text', { x: bx(j * TAU + 30), y: 21, 'text-anchor': 'middle' }, svg); tx.textContent = 'kỳ ' + (j + 1);
    S('line', { x1: bx(j * TAU), x2: bx(j * TAU), y1: BT - 4, y2: BH - 2, stroke: 'var(--line)' }, svg);
  }
  GROUPS.forEach((g, i) => {
    const y = BT + i * ROW, lb = S('text', { x: 2, y: y + 22 }, svg); lb.textContent = g;
    for (const s of M.slots[g]) {
      const used = !!s.fl;
      S('rect', { x: bx(s.t) - 2, y: y + 3, width: 4, height: 24, rx: 1.5, class: used ? 'slot-used' : 'slot-free', 'data-g': g, 'data-t': s.t }, svg);
    }
  });
  S('line', { x1: 0, x2: 0, y1: BT - 6, y2: BH - 2, class: 'head', id: 'bhead' }, svg);
  S('rect', { x: 0, y: 0, width: 0, height: 0, class: 'pick', id: 'bpick', rx: 2 }, svg);
  svg.onpointermove = (ev) => { const s = nearestSlot(ev); if (s) showTip(slotText(s, true), ev); else hideTip(); };
  svg.onpointerleave = hideTip;
  svg.onclick = (ev) => {
    const s = nearestSlot(ev); if (!s) return;
    st.pick = s; setPlaying(false); st.t = Math.min(T_END, s.t + 0.5); frame(); drawPick();
    $('#slotinfo').innerHTML = slotText(s, false);
  };
  drawPick();
}
function nearestSlot(ev) {
  const svg = $('#board'), pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
  const q = pt.matrixTransform(svg.getScreenCTM().inverse());
  const gi = Math.floor((q.y - BT) / ROW); if (gi < 0 || gi > 4) return null;
  const list = st.prep.m[st.view].slots[GROUPS[gi]]; let best = null, bd = 7;
  for (const s of list) { const dd = Math.abs(bx(s.t) - q.x); if (dd < bd) { bd = dd; best = s; } }
  return best;
}
function slotText(s, short) {
  const q = st.data.methods[st.view].quota_plan[s.period][s.group], head = `<b>${s.group}</b> · mốc ${s.k + 1}/${q} của kỳ ${s.period + 1} tại phút ${nf(s.t, 1)}`;
  if (!s.fl) return head + ' · hết hạn, không có chuyến nào đang chờ' + (short ? '' : '. Mốc không dùng sẽ mất, không chuyển sang kỳ sau.');
  const f = s.fl;
  return `${head} → chuyến <b>${f.id}</b>: yêu cầu phút ${nf(f.req, 1)}, chờ ${nf(f.delay, 1)} phút${f.in_ctl ? `, tính ${nf(f.cost)} đơn vị chi phí vào tập tính chi phí` : ', không thuộc tập tính chi phí'}`;
}
function drawPick() {
  const r = $('#bpick'); if (!r) return;
  if (!st.pick) { r.setAttribute('width', 0); return; }
  const gi = GROUPS.indexOf(st.pick.group);
  r.setAttribute('x', bx(st.pick.t) - 4); r.setAttribute('y', BT + gi * ROW); r.setAttribute('width', 8); r.setAttribute('height', 24);
}
function drawBoardHead() { const h = $('#bhead'); if (h) { h.setAttribute('x1', bx(st.t)); h.setAttribute('x2', bx(st.t)); } }

/* ---------- 2. solving ---------- */
function renderSolve() {
  const root = $('#solve'), d = st.data, m = d.methods[EMIT]; clear(root);
  if (!m.detail) { root.innerHTML = `<div class="err">E-MIT không tìm được kế hoạch khả thi: ${m.reason || ''}</div>`; return; }
  const D = m.detail, caps = d.scenario_info.group_caps, X = d.request.reduced_capacity, tot = D.stage1.total_slots;
  const b1 = H('div', { class: 'stage-block' });
  b1.innerHTML = `<h3>Pha 1 · Chia tổng số lượt cho từng nhóm</h3>
    <p>Hai kỳ giảm có ${tot} lượt (${X} + ${X}). Quy hoạch động chọn cách chia cho 5 nhóm sao cho tổng chi phí điều tiết nhỏ nhất; mỗi nhóm nhận tối đa 2 × K.</p>`;
  const bars = H('div', { class: 'bars' });
  GROUPS.forEach((g) => {
    const a = D.stage1.allocation[g], mx = 2 * caps[g];
    bars.appendChild(H('div', { class: 'bar-row' }, `<span>${g}</span><span class="bar-track"><span class="bar-fill" style="display:block;width:${a / mx * 100}%"></span></span><span><b>${a}</b>/${mx}</span>`));
  });
  b1.appendChild(bars); root.appendChild(b1);

  const b2 = H('div', { class: 'stage-block' });
  b2.innerHTML = `<h3>Pha 2 · Liệt kê cách xếp vào kỳ 3 và kỳ 4</h3>
    <p>Với tổng đã chọn, mỗi nhóm chỉ có vài cách chia (kỳ 3, kỳ 4), mỗi kỳ không quá K. Ô tô màu là cách được chọn; rê chuột để xem chi phí và L của từng cách.</p>`;
  const cand = H('div', { class: 'cand' });
  GROUPS.forEach((g) => {
    const row = H('div', { class: 'cand-row' }, `<b>${g}</b>`), chips = H('div', { class: 'chips' });
    D.stage2[g].forEach((c) => {
      const ch = H('span', { class: 'chip', 'data-chosen': c.chosen ? '1' : '0' }, `${c.quotas[0]} · ${c.quotas[1]}`);
      ch.onpointermove = (ev) => showTip(`${g}: kỳ 3 = ${c.quotas[0]}, kỳ 4 = ${c.quotas[1]}<br>Chi phí điều tiết ${nf(c.cost)} · L ${nf(c.load)}${c.chosen ? '<br>Được chọn' : ''}`, ev);
      ch.onpointerleave = hideTip; chips.appendChild(ch);
    });
    row.appendChild(chips); cand.appendChild(row);
  });
  b2.appendChild(cand); root.appendChild(b2);

  const b3 = H('div', { class: 'stage-block' });
  b3.innerHTML = `<h3>Pha 3 · Chọn một cách cho mỗi nhóm</h3>
    <p>Chọn tổ hợp sao cho mỗi kỳ tổng hạn ngạch không vượt ${X} lượt (và G4 + G5 không quá ${d.scenario_info.group_caps.G4 + d.scenario_info.group_caps.G5}), với J = Chi phí + β × L nhỏ nhất.</p>`;
  let rows = '', sc = 0, sl = 0;
  GROUPS.forEach((g) => {
    const c = D.stage2[g].find((x) => x.chosen); sc += c.cost; sl += c.load;
    rows += `<tr><td>${g}</td><td>${c.quotas[0]}</td><td>${c.quotas[1]}</td><td>${nf(c.cost)}</td><td>${nf(c.load)}</td></tr>`;
  });
  rows += `<tr><td><b>Tổng</b></td><td><b>${GROUPS.reduce((a, g) => a + D.stage3.allocation[g][0], 0)}</b></td><td><b>${GROUPS.reduce((a, g) => a + D.stage3.allocation[g][1], 0)}</b></td><td><b>${nf(sc)}</b></td><td><b>${nf(sl)}</b></td></tr>`;
  b3.insertAdjacentHTML('beforeend', `<table class="t"><thead><tr><th>Nhóm</th><th>Kỳ 3</th><th>Kỳ 4</th><th>Chi phí điều tiết</th><th>L</th></tr></thead><tbody>${rows}</tbody></table>`);
  root.appendChild(b3);
}

/* ---------- 3. benefit ---------- */
function renderBenefit() {
  const d = st.data, E = d.methods[EMIT].metrics, R = d.methods[RATE].metrics, N = d.methods[NEED].metrics;
  // verdict
  const cand = MAIN.filter((k) => d.methods[k].metrics && d.methods[k].metrics.J != null);
  const best = cand.reduce((a, k) => (d.methods[k].metrics.J < d.methods[a].metrics.J ? k : a), cand[0]);
  const v = $('#verdict'); let main = '', sub = '', warn = false;
  const samePlan = JSON.stringify(d.methods[RATE].quota_plan) === JSON.stringify(d.methods[NEED].quota_plan);
  if (!E || E.J == null) { main = 'E-MIT không tìm được kế hoạch khả thi ở cấu hình này.'; warn = true; }
  else {
    const others = [RATE, NEED].filter((k) => d.methods[k].metrics && d.methods[k].metrics.J != null).sort((a, b) => d.methods[a].metrics.J - d.methods[b].metrics.J);
    const o = others[0], oj = d.methods[o].metrics.J, gain = (oj - E.J) / oj;
    if (best === EMIT && gain >= 0.005) {
      main = `E-MIT có J thấp nhất: giảm ${pct(gain)} so với ${INFO[o].name}.`;
      sub = R ? `Với E-MIT, chi phí điều tiết của ${d.scenario_info.cohort_count} chuyến đang xét giảm ${pct((R.Cost_ctl - E.Cost_ctl) / R.Cost_ctl)} so với Rate-based, đổi lại L tăng từ ${nf(R.L)} lên ${nf(E.L)} (hạn ngạch biến động mạnh hơn giữa các kỳ).` : '';
    } else if (best === EMIT || Math.abs(gain) < 0.005) {
      main = 'Ba phương án cho kết quả gần như nhau ở cấu hình này (chênh dưới 0,5%).';
      const dem = GROUPS.reduce((acc, g) => acc + d.scenario_info.demand_first_period[g], 0);
      sub = d.request.reduced_capacity >= dem
        ? 'Năng lực kỳ giảm vẫn đủ cho nhu cầu mỗi kỳ, nên cách chia hạn ngạch ít ảnh hưởng đến chi phí điều tiết.'
        : 'Chênh nhau dưới 0,5% nên ở cấu hình này không kết luận được phương án nào tốt hơn.';
    } else {
      warn = true;
      main = `Ở cấu hình này ${INFO[best].name} có J thấp hơn E-MIT ${pct(-gain)}.`;
      sub = 'E-MIT chỉ tối ưu có điều kiện theo tổng số lượt ở Pha 1 nên không phải lúc nào cũng thắng; đây là kết quả thật của solver, không bị làm tròn cho đẹp.';
    }
    if (samePlan) sub += ' Rate-based và Need-based* cho cùng một kế hoạch hạn ngạch ở cấu hình này.';
  }
  // Phạm vi kết luận: luôn hiện (kể cả khi tắt chú thích), dạng nhãn ngắn thay cho đoạn văn
  $('#scope-benefit').innerHTML = [`Kịch bản tổng hợp · tập tính chi phí ${d.scenario_info.cohort_count} chuyến`,
    'E-MIT biết từng chuyến, đối chứng chỉ biết số đếm', 'J = chi phí điều tiết + β·L (L: dao động hạn ngạch)', 'Need-based* là biến thể của nhóm']
    .map((x) => `<span class="schip">${x}</span>`).join('');
  v.className = 'verdict' + (warn ? ' warn' : ''); v.innerHTML = `${main}${sub ? `<small>${sub}</small>` : ''}`;

  const minJ = Math.min(...cand.map((k) => d.methods[k].metrics.J)), maxJ = Math.max(...cand.map((k) => d.methods[k].metrics.J));
  let rows = '';
  [...MAIN, LIT].forEach((k) => {
    const m = d.methods[k], x = m.metrics;
    if (!x) { rows += `<tr class="diag"><td>${mk(k)}</td><td colspan="5" style="text-align:left">không hợp lệ: ${(m.reason || '').slice(0, 90)}</td></tr>`; return; }
    const isBest = k !== LIT && x.J === minJ;
    const dr = R && k !== RATE ? (x.Cost_ctl - R.Cost_ctl) / R.Cost_ctl : null, vsRate = dr == null ? '–' : (dr > 0 ? '+' : '') + pct(dr);
    const rec = x.backlog_zero_period == null ? 'chưa hết' : 'kỳ ' + (x.backlog_zero_period + 1);
    const bar = k === LIT ? '' : `<span class="jbar" style="--c:${INFO[k].color};width:${Math.max(4, x.J / maxJ * 36)}px"></span>`;
    rows += `<tr class="${k === LIT ? 'diag' : ''}"><td>${mk(k)}</td><td>${nf(x.Cost_ctl)}</td><td>${vsRate}</td><td>${nf(x.L)}</td><td class="${isBest ? 'best' : ''}">${bar}${nf(x.J)}</td><td>${rec}</td></tr>`;
  });
  $('#benefit-table').innerHTML = `<div class="tbl-wrap"><table class="t"><thead><tr><th>Phương án</th><th>Chi phí điều tiết</th><th>So với Rate</th><th>L</th><th>J</th><th>Hết tồn</th></tr></thead><tbody>${rows}</tbody></table></div>
    <p class="hint" style="margin-top:6px">Chi phí tính trên nhóm ${d.scenario_info.cohort_count} chuyến cố định, đơn vị chi phí theo Bảng 3 của bài báo. J = Chi phí + β·L với β = ${nf(d.request.beta)}. Hàng chẩn đoán in nhạt không dùng để so sánh.</p>`;

  $('#benefit-table').insertAdjacentHTML('beforeend', groupBlock(d));
  drawGroups(d);

  // Chậm vượt so với ngày bình thường (thay cho AF, quyết định 27/10/2026)
  let xr = '';
  [...MAIN, LIT].forEach((k) => {
    const x = d.methods[k].metrics; if (!x || x.TD_excess_ctl_min == null) return;
    xr += `<tr class="${k === LIT ? 'diag' : ''}"><td>${mk(k)}</td><td>${nf(x.TD_excess_ctl_min)}</td><td>${nf(x.excess_cost_vs_normal)}</td><td>${x.AF_excess_ctl_count} / ${x.cohort_size}</td></tr>`;
  });
  $('#benefit-table').insertAdjacentHTML('beforeend', `<details class="more"><summary>Độ chậm vượt so với lịch tham chiếu</summary>
    <div class="tbl-wrap"><table class="t"><thead><tr><th>Phương án</th><th>Chậm vượt (phút)</th><th>Chi phí vượt</th><th>Chuyến chậm hơn</th></tr></thead><tbody>${xr}</tbody></table></div>
    <p class="hint" style="margin-top:6px">Độ chậm vượt = độ chậm của phương án trừ độ chậm của lịch tham chiếu (23 lượt/kỳ ở mọi kỳ) trên cùng yêu cầu, tính trên tập tính chi phí. Thay cho AF vì AF luôn bằng cả nhóm.</p></details>`);
  const qrows = [...MAIN, LIT].map((k) => {
    const m = d.methods[k]; if (!m.metrics) return '';
    const p2 = m.quota_plan[2], p3 = m.quota_plan[3];
    const cells = GROUPS.map((g) => `<td>${p2[g]} → ${p3[g]}</td>`).join('');
    const s2 = GROUPS.reduce((a, g) => a + p2[g], 0), s3 = GROUPS.reduce((a, g) => a + p3[g], 0);
    return `<tr class="${k === LIT ? 'diag' : ''}"><td>${mk(k)}</td>${cells}<td>${s2} → ${s3}</td></tr>`;
  }).join('');
  $('#quota-table').innerHTML = `<div class="tbl-wrap"><table class="t"><thead><tr><th>Phương án</th>${GROUPS.map((g) => `<th>${g}</th>`).join('')}<th>Tổng</th></tr></thead><tbody>${qrows}</tbody></table></div>`;

  const lg = $('#cum-legend'); clear(lg);
  [...MAIN, 'normal'].forEach((k) => {
    if (k !== 'normal' && !st.prep.m[k]) return;
    const name = k === 'normal' ? 'Không có sự cố (chẩn đoán)' : INFO[k].name, color = k === 'normal' ? 'var(--normal)' : INFO[k].color, dash = k === 'normal' ? '1 3' : INFO[k].dash;
    lg.insertAdjacentHTML('beforeend', `<span><svg width="30" height="10"><line x1="0" x2="30" y1="5" y2="5" stroke="${color}" stroke-width="2.2" stroke-dasharray="${dash}" stroke-linecap="round"/></svg>${name}</span>`);
  });
}

/* ---------- 3b. ai chịu cái giá: độ chậm trung bình (phút) theo nhóm (mọi chuyến của nhóm) ---------- */
// Đọc lại từng chuyến engine trả về; không tính gì mới ngoài trung bình và lớn nhất theo nhóm.
function groupStats(d) {
  const red = d.scenario_info.reduced_periods;
  const by = {};
  for (const k of MAIN) {
    const m = d.methods[k]; if (!m || !m.metrics || !m.flights) continue;
    by[k] = GROUPS.map((g) => {
      const dl = m.flights.filter((f) => f.group === g).map((f) => f.delay);   // mọi chuyến của nhóm, như mục 4.2.1 của báo cáo
      return { g, n: dl.length, mean: dl.length ? dl.reduce((a, b) => a + b, 0) / dl.length : 0, max: dl.length ? Math.max(...dl) : 0,
        quota: red.map((j) => m.quota_plan[j][g]) };
    });
  }
  if (!by[EMIT]) return null;
  const cmp = MAIN.filter((k) => k !== EMIT && by[k]);
  const rows = GROUPS.map((g, i) => {
    const cm = cmp.map((k) => by[k][i].mean);
    return { g, emit: by[EMIT][i].mean, emitMax: by[EMIT][i].max, lo: Math.min(...cm), hi: Math.max(...cm), excess: by[EMIT][i].mean - Math.min(...cm),
      zero: by[EMIT][i].quota.every((q) => q === 0) };
  });
  const worst = rows.reduce((a, r) => (r.excess > a.excess ? r : a), rows[0]);
  return { by, rows, worst, zero: rows.filter((r) => r.zero).map((r) => r.g), red };
}
function groupBlock(d) {
  const G = groupStats(d); if (!G) return '';
  const w = G.worst, rng = Math.round(w.lo) === Math.round(w.hi) ? nf(w.lo) : `${nf(w.lo)}–${nf(w.hi)}`;
  const head = w.excess >= 1
    ? `Ai chịu cái giá: ${w.g} có độ chậm trung bình ${nf(w.emit)} phút với E-MIT, ${rng} phút với hai phương án đối chứng`
    : 'Không nhóm nào chậm hơn rõ rệt với E-MIT ở cấu hình này';
  const zero = G.zero.length ? `E-MIT cấp 0 lượt cho ${G.zero.join(' và ')} ở cả hai kỳ giảm; độ chậm lớn nhất của ${w.g} là ${nf(w.emitMax)} phút.` : '';
  return `<div class="groups"><h3>${head}</h3>${zero ? `<p class="legend-keep zero-note">${zero}</p>` : ''}
    <svg id="grp" class="chart" viewBox="0 0 560 210" role="img" aria-label="Độ chậm trung bình theo nhóm luồng của ba phương án"></svg>
    <div class="legend">${MAIN.filter((k) => G.by[k]).map((k) => `<span><svg width="12" height="12"><rect x="1" y="1" width="10" height="10" rx="2" fill="${INFO[k].color}"/></svg>${INFO[k].name}</span>`).join('')}<span>dòng dưới: hạn ngạch E-MIT kỳ 3 · kỳ 4 (đỏ: 0 lượt)</span></div></div>`;
}
function drawGroups(d) {
  const svg = $('#grp'); if (!svg) return;
  const G = groupStats(d), ks = MAIN.filter((k) => G.by[k]);
  const L = 36, R = 8, T = 10, B = 168, W = 560 - L - R, gw = W / GROUPS.length, bw = Math.min(22, (gw - 20) / ks.length);
  const vmax = Math.max(10, ...ks.flatMap((k) => G.by[k].map((b) => b.mean)));
  const yt = niceTicks(0, vmax, 4), ymax = yt[yt.length - 1], Y = (v) => B - v / ymax * (B - T);
  yt.forEach((v) => { S('line', { x1: L, x2: L + W, y1: Y(v), y2: Y(v), class: 'grid-l' }, svg); const t = S('text', { x: L - 6, y: Y(v) + 4, 'text-anchor': 'end' }, svg); t.textContent = nf(v); });
  GROUPS.forEach((g, gi) => {
    const x0 = L + gw * gi + (gw - ks.length * (bw + 3)) / 2;
    ks.forEach((k, ki) => {
      const b = G.by[k][gi], h = Math.max(1.5, B - Y(b.mean));
      const r = S('rect', { x: x0 + ki * (bw + 3), y: B - h, width: bw, height: h, rx: 2 }, svg, { fill: INFO[k].color, opacity: k === EMIT ? 1 : 0.8 });
      r.onpointermove = (ev) => showTip(`<b>${INFO[k].name} · ${g}</b><br>trung bình ${nf(b.mean, 1)} phút, lâu nhất ${nf(b.max)} phút<br>${b.n} chuyến của nhóm`, ev);
      r.onpointerleave = hideTip;
    });
    const cx = L + gw * gi + gw / 2, row = G.rows[gi];
    const t1 = S('text', { x: cx, y: B + 18, 'text-anchor': 'middle', style: 'font-weight:650' }, svg); t1.textContent = g;
    const t2 = S('text', { x: cx, y: B + 35, 'text-anchor': 'middle', class: row.zero ? 'q-zero' : 'q' }, svg); t2.textContent = G.by[EMIT][gi].quota.join(' · ');
    if (row === G.worst && row.excess >= 1) { const t = S('text', { x: x0 + bw / 2, y: Y(row.emit) - 5, 'text-anchor': 'middle', style: 'font-weight:650' }, svg); t.textContent = nf(row.emit); }
  });
}

/* ---------- generic line chart ---------- */
function niceTicks(min, max, n = 4) {
  const span = max - min || 1, raw = span / n, mag = 10 ** Math.floor(Math.log10(raw)), nr = raw / mag;
  const step = (nr < 1.5 ? 1 : nr < 3 ? 2 : nr < 7 ? 5 : 10) * mag, out = [];
  for (let v = Math.floor(min / step) * step; v <= max + step * 0.001; v += step) out.push(+v.toFixed(10));
  if (out[out.length - 1] < max) out.push(+(out[out.length - 1] + step).toFixed(10));   // always cover the data
  return out;
}
function lineChart(svg, o) {
  const W = o.W || 560, Hh = o.H || 250, m = o.m || { l: 60, r: 104, t: 10, b: 34 };
  clear(svg); svg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
  const X = (v) => m.l + (v - o.xmin) / (o.xmax - o.xmin) * (W - m.l - m.r);
  const Y = (v) => Hh - m.b - (v - o.ymin) / (o.ymax - o.ymin) * (Hh - m.t - m.b);
  (o.shade || []).forEach(([a, b]) => S('rect', { x: X(a), y: m.t, width: X(b) - X(a), height: Hh - m.t - m.b, fill: 'var(--squeeze-soft)' }, svg));
  const yt = o.yticks || niceTicks(o.ymin, o.ymax);
  yt.forEach((v) => {
    if (v < o.ymin || v > o.ymax) return;
    S('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: v === 0 && o.zero ? 'axis-l' : 'grid-l' }, svg);
    const t = S('text', { x: m.l - 6, y: Y(v) + (Y(v) > Hh - m.b - 3 ? 0 : 4), 'text-anchor': 'end' }, svg); t.textContent = o.yfmt(v);
  });
  S('line', { x1: m.l, x2: W - m.r, y1: Hh - m.b, y2: Hh - m.b, class: 'axis-l' }, svg);
  o.xticks.forEach((v) => { const t = S('text', { x: X(v), y: Hh - m.b + 15, 'text-anchor': v === o.xmin && String(o.xfmt(v)).length > 2 ? 'start' : 'middle' }, svg); t.textContent = o.xfmt(v); });
  if (o.xlabel) { const t = S('text', { x: (m.l + W - m.r) / 2, y: Hh - 2, 'text-anchor': 'middle' }, svg); t.textContent = o.xlabel; }
  const ends = [];
  o.series.forEach((s) => {
    const dpath = s.pts.map((p, i) => (i ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('');
    S('path', { d: dpath, fill: 'none', 'stroke-width': s.w || 2.2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-dasharray': s.dash || '' }, svg, { stroke: s.color });
    const lp = s.pts[s.pts.length - 1]; ends.push({ y: Y(lp[1]), s });
    if (s.dots) s.pts.forEach((p) => S('circle', { cx: X(p[0]), cy: Y(p[1]), r: 3.2 }, svg, { fill: s.color, stroke: 'var(--surface)', 'stroke-width': 1.5 }));
  });
  ends.sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 17) ends[i].y = ends[i - 1].y + 17;
  // nhãn cuối đường không được tụt xuống vùng chữ của trục x
  const floorY = Hh - m.b - 6;
  for (let i = ends.length - 1; i >= 0; i--) ends[i].y = Math.min(ends[i].y, i === ends.length - 1 ? floorY : ends[i + 1].y - 17);
  ends.forEach((e) => { if (!e.s.label) return; const t = S('text', { x: W - m.r + 6, y: e.y + 4 }, svg); t.textContent = e.s.label; });
  const head = S('line', { x1: 0, x2: 0, y1: m.t, y2: Hh - m.b, class: 'head', visibility: 'hidden' }, svg);
  svg._m = { X, Y, W, Hh, m, o, head };
  return svg._m;
}
function chartHover(svg, tipFn, clickFn) {
  svg.onpointermove = (ev) => {
    const M = svg._m; if (!M) return;
    const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
    const q = pt.matrixTransform(svg.getScreenCTM().inverse());
    const xv = M.o.xmin + (q.x - M.m.l) / (M.W - M.m.l - M.m.r) * (M.o.xmax - M.o.xmin);
    if (xv < M.o.xmin || xv > M.o.xmax) { hideTip(); return; }
    const r = tipFn(xv); if (!r) { hideTip(); return; }
    showTip(r.html, ev);
    if (!svg._hov) svg._hov = S('line', { y1: M.m.t, y2: M.Hh - M.m.b, stroke: 'var(--ink-3)', 'stroke-width': 1 }, svg);
    svg._hov.setAttribute('x1', M.X(r.x)); svg._hov.setAttribute('x2', M.X(r.x)); svg._hov.style.display = '';
  };
  svg.onpointerleave = () => { hideTip(); if (svg._hov) svg._hov.style.display = 'none'; };
  if (clickFn) svg.onclick = (ev) => {
    const M = svg._m, pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
    const q = pt.matrixTransform(svg.getScreenCTM().inverse());
    clickFn(M.o.xmin + (q.x - M.m.l) / (M.W - M.m.l - M.m.r) * (M.o.xmax - M.o.xmin));
  };
}
function drawCum() {
  const P = st.prep, svg = $('#cum'), red = st.data.scenario_info.reduced_periods;
  const series = [];
  let ymax = 0;
  MAIN.forEach((k) => {
    if (!P.m[k]) return;
    const pts = P.grid.map((t, i) => [t, P.m[k].cum[i]]); ymax = Math.max(ymax, ...P.m[k].cum);
    series.push({ key: k, label: INFO[k].name, color: INFO[k].color, dash: INFO[k].dash, pts });
  });
  series.push({ key: 'normal', label: 'Bình thường', color: 'var(--normal)', dash: '1 3', w: 1.8, pts: P.grid.map((t, i) => [t, P.normalCum[i]]) });
  const yt = niceTicks(0, ymax, 4), top = yt[yt.length - 1];
  lineChart(svg, { xmin: 0, xmax: T_END, ymin: 0, ymax: top, xticks: [0, 120, 240, 360, 480, 600, 720], xfmt: (v) => v / 60 + ' giờ',
    yticks: yt, yfmt: (v) => nf(v / 1000) + 'k', series, shade: [[red[0] * TAU, (red[red.length - 1] + 1) * TAU]] });
  svg._series = series;
  chartHover(svg, (xv) => {
    const i = clamp(Math.round(xv / GRID), 0, P.grid.length - 1), t = P.grid[i];
    return { x: t, html: `<b>phút ${t} (${tfmt(t)})</b>` + series.map((s) => `<br>${s.label}: ${nf(s.pts[i][1])}`).join('') };
  }, (xv) => { setPlaying(false); st.t = clamp(xv, 0, T_END); frame(); });
  const hd = S('line', { y1: svg._m.m.t, y2: svg._m.Hh - svg._m.m.b, class: 'head' }, svg); svg._head = hd;
  drawCumHead();
}
function drawCumHead() {
  const svg = $('#cum'); if (!svg._m || !svg._head) return;
  const x = svg._m.X(st.t); svg._head.setAttribute('x1', x); svg._head.setAttribute('x2', x);
}

/* ---------- 4. sensitivity ---------- */
/* A sweep freezes its configuration (scenario, β or capacity, live/snapshot) when it starts and only ever asks
   for that configuration. Changing the scenario cancels the sweep; changing β or capacity while it runs does not
   touch it, and the table is labelled with the frozen configuration, never with the current controls.
   Every answer is checked against what was asked before it is kept. Only one sweep runs at a time. */
let sweepSeq = 0, sweeping = false;
class SweepCancelled extends Error {}
function cancelSweep() {
  sweepSeq++;
  // charts of the old scenario must not stay on screen next to the new scenario's controls
  ['sc1', 'sc2', 'sc3'].forEach((id) => { const svg = $('#' + id); clear(svg); svg.onpointermove = svg.onpointerleave = svg.onclick = null; clear($('#' + id + '-legend')); });
  $('#prog').style.width = '0%';
}
async function solveOnce(cfg, cap, beta, seq) {
  if (seq !== sweepSeq) throw new SweepCancelled();
  let j;
  if (cfg.offline) {
    j = window.TSN_SNAPSHOT.light[`${cfg.scn}|${cap}|${beta}`];
    if (!j) throw new Error('snapshot không có mức này');
  } else {
    const r = await fetch(`/api/solve?scenario=${cfg.scn}&capacity=${cap}&alpha=1&beta=${beta}`); j = await r.json();
    if (!r.ok) throw new Error(j.error || r.status);
    const q = j.request || {};
    if (q.scenario !== cfg.scn || Number(q.reduced_capacity) !== cap || Number(q.beta) !== beta)
      throw new Error(`máy chủ trả cấu hình khác cấu hình đã hỏi (${cfg.scn}, năng lực ${cap}, β ${beta})`);
  }
  if (seq !== sweepSeq) throw new SweepCancelled();
  return j;
}
const pickM = (j, k) => { const x = j.methods[k].metrics; return x ? { cost: x.Cost_ctl, L: x.L, J: x.J } : null; };
const srcText = (cfg) => (cfg.offline ? 'đọc từ snapshot, không tính lại' : 'tính trực tiếp bằng bộ giải');
function sweepBusy(on) {
  sweeping = on;
  ['#run-cap', '#run-beta'].forEach((id) => { $(id).disabled = on; });
  if (on) $('#csv').disabled = true;
}
async function runSweep(kind) {
  if (sweeping) return;
  const seq = ++sweepSeq, cfg = { scn: st.scn, beta: st.beta, cap: st.cap, offline: st.offline };
  sweepBusy(true);
  try {
    if (kind === 'cap') {
      const lo = 4, hi = 22, rows = [];
      for (let c = lo; c <= hi; c++) {
        $('#prog').style.width = ((c - lo) / (hi - lo + 1) * 100) + '%';
        $('#sens-msg').textContent = `${cfg.offline ? 'đang đọc snapshot' : 'đang giải'}: kịch bản ${cfg.scn}, β = ${cfg.beta}, năng lực ${c}…`;
        const j = await solveOnce(cfg, c, cfg.beta, seq); rows.push({ cap: c, [EMIT]: pickM(j, EMIT), [RATE]: pickM(j, RATE), [NEED]: pickM(j, NEED) });
      }
      st.sweepCap = { scn: cfg.scn, beta: cfg.beta, offline: cfg.offline, rows };
      $('#sens-msg').textContent = `Xong ${rows.length} mức năng lực · kịch bản ${cfg.scn}, β = ${cfg.beta} · ${srcText(cfg)}.`;
      drawSweepCap();
    } else {
      const betas = [1, 3, 10, 30, 100, 300, 1000], pts = []; let ref = null;
      for (let i = 0; i < betas.length; i++) {
        $('#prog').style.width = (i / betas.length * 100) + '%';
        $('#sens-msg').textContent = `${cfg.offline ? 'đang đọc snapshot' : 'đang giải'}: kịch bản ${cfg.scn}, năng lực ${cfg.cap}, β = ${betas[i]}…`;
        const j = await solveOnce(cfg, cfg.cap, betas[i], seq); pts.push({ beta: betas[i], ...pickM(j, EMIT) });
        if (!ref) ref = { rate: pickM(j, RATE), need: pickM(j, NEED) };
      }
      st.sweepBeta = { scn: cfg.scn, cap: cfg.cap, offline: cfg.offline, pts, ref };
      $('#sens-msg').textContent = `Xong ${betas.length} giá trị β · kịch bản ${cfg.scn}, năng lực ${cfg.cap} · ${srcText(cfg)}.`;
      drawSweepBeta();
    }
    $('#prog').style.width = '100%'; sensTable(); $('#csv').disabled = false;
  } catch (e) {
    $('#prog').style.width = '0%';
    $('#sens-msg').textContent = e instanceof SweepCancelled ? 'Đã huỷ lượt quét vì đổi kịch bản; bấm quét lại.' : 'Lỗi: ' + e.message;
  } finally { sweepBusy(false); $('#csv').disabled = !(st.sweepCap || st.sweepBeta); }
}
const runCap = () => runSweep('cap');
const runBeta = () => runSweep('beta');
function drawSweepCap() {
  const S1 = st.sweepCap; if (!S1) return;
  const rows = S1.rows, jv = (k) => rows.map((r) => [r.cap, r[k] ? r[k].J : null]).filter((p) => p[1] != null);
  const all = MAIN.flatMap((k) => jv(k).map((p) => p[1])), yt = niceTicks(0, Math.max(...all), 4);
  const series = MAIN.map((k) => ({ key: k, label: INFO[k].name, color: INFO[k].color, dash: INFO[k].dash, pts: jv(k) }));
  lineChart($('#sc1'), { H: 270, m: { l: 60, r: 104, t: 10, b: 44 }, xmin: 4, xmax: 22, ymin: 0, ymax: yt[yt.length - 1], xticks: [4, 6, 8, 10, 12, 14, 16, 18, 20, 22], xfmt: String,
    yticks: yt, yfmt: (v) => nf(v / 1000) + 'k', xlabel: 'năng lực kỳ 3–4 (lượt/kỳ)', series });
  chartHover($('#sc1'), (xv) => { const c = clamp(Math.round(xv), 4, 22), r = rows.find((q) => q.cap === c); if (!r) return null;
    return { x: c, html: `<b>${c} lượt/kỳ</b>` + MAIN.map((k) => `<br>${INFO[k].name}: ${r[k] ? nf(r[k].J) : '–'}`).join('') }; },
    (xv) => { st.cap = clamp(Math.round(xv), 4, 22); $('#cap').value = st.cap; $('#cap-val').textContent = st.cap + ' lượt/kỳ'; reload(0); });
  const sv = (k) => rows.filter((r) => r[k] && r[RATE]).map((r) => [r.cap, (r[k].J - r[RATE].J) / r[RATE].J * 100]);   // âm = rẻ hơn Rate
  const s2 = [EMIT, NEED].map((k) => ({ key: k, label: INFO[k].name, color: INFO[k].color, dash: INFO[k].dash, pts: sv(k) }));
  const vals = s2.flatMap((s) => s.pts.map((p) => p[1])), lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), yt2 = niceTicks(lo, hi, 4);
  s2.push({ key: RATE, label: 'Rate (gốc)', color: INFO[RATE].color, dash: '', w: 1.6, pts: rows.map((r) => [r.cap, 0]) });
  lineChart($('#sc2'), { H: 270, m: { l: 60, r: 104, t: 10, b: 44 }, xmin: 4, xmax: 22, ymin: yt2[0], ymax: yt2[yt2.length - 1], xticks: [4, 6, 8, 10, 12, 14, 16, 18, 20, 22], xfmt: String,
    yticks: yt2, yfmt: (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + nf(Math.abs(v), 0) + '%', xlabel: 'năng lực kỳ 3–4 (lượt/kỳ)', series: s2, zero: true });
  chartHover($('#sc2'), (xv) => { const c = clamp(Math.round(xv), 4, 22), i = s2[0].pts.findIndex((p) => p[0] === c); if (i < 0) return null;
    return { x: c, html: `<b>${c} lượt/kỳ</b>` + s2.slice(0, 2).map((s) => `<br>${s.label}: ${sgn(s.pts[i][1])} so với Rate`).join('') }; });
  ['sc1', 'sc2'].forEach((id) => {
    const lg = $('#' + id + '-legend'); clear(lg);
    (id === 'sc1' ? MAIN : [EMIT, NEED]).forEach((k) => lg.insertAdjacentHTML('beforeend', `<span><svg width="30" height="10"><line x1="0" x2="30" y1="5" y2="5" stroke="${INFO[k].color}" stroke-width="2.2" stroke-dasharray="${INFO[k].dash}" stroke-linecap="round"/></svg>${INFO[k].name}</span>`));
  });
}
function drawSweepBeta() {
  const B = st.sweepBeta; if (!B) return; const svg = $('#sc3');
  const xs = [...B.pts.map((p) => p.L), B.ref.rate.L, B.ref.need.L], ys = [...B.pts.map((p) => p.cost), B.ref.rate.cost, B.ref.need.cost];
  const xt = niceTicks(Math.min(...xs) - 5, Math.max(...xs) + 5, 5), yt = niceTicks(Math.min(...ys) * 0.97, Math.max(...ys) * 1.02, 4);
  const mm = lineChart(svg, { H: 270, m: { l: 56, r: 20, t: 10, b: 40 }, xmin: xt[0], xmax: xt[xt.length - 1], ymin: yt[0], ymax: yt[yt.length - 1], xticks: xt, xfmt: (v) => nf(v),
    yticks: yt, yfmt: (v) => nf(v / 1000) + 'k', xlabel: 'L (biến động hạn ngạch)', series: [{ color: INFO[EMIT].color, pts: B.pts.map((p) => [p.L, p.cost]), dots: true }] });
  const groups = [];
  B.pts.forEach((p) => { const g = groups[groups.length - 1]; if (g && g.L === p.L && g.cost === p.cost) g.betas.push(p.beta); else groups.push({ L: p.L, cost: p.cost, betas: [p.beta] }); });
  groups.forEach((g) => { const t = S('text', { x: mm.X(g.L) + 7, y: mm.Y(g.cost) - 7, style: 'font-weight:600' }, svg);
    t.textContent = 'β=' + (g.betas.length > 1 ? g.betas[0] + '–' + g.betas[g.betas.length - 1] : g.betas[0]); });
  [['Rate-based', B.ref.rate, RATE], ['Need-based*', B.ref.need, NEED]].forEach(([n, r, k]) => {
    if (!r) return; const same = k === NEED && r.L === B.ref.rate.L && r.cost === B.ref.rate.cost;
    const sh = same
      ? S('rect', { x: mm.X(r.L) - 8, y: mm.Y(r.cost) - 8, width: 16, height: 16, transform: `rotate(45 ${mm.X(r.L)} ${mm.Y(r.cost)})` }, svg, { fill: 'none', stroke: INFO[k].color, 'stroke-width': 2.2 })
      : S('rect', { x: mm.X(r.L) - 5, y: mm.Y(r.cost) - 5, width: 10, height: 10 }, svg, { fill: INFO[k].color, stroke: 'var(--surface)', 'stroke-width': 1.5 });
    sh.onpointermove = (ev) => showTip(`${n}${same ? ' (trùng Rate-based)' : ''}: chi phí ${nf(r.cost)}, L ${nf(r.L)}`, ev); sh.onpointerleave = hideTip;
  });
  svg.onpointermove = null;
  const lg = $('#sc3-legend'); clear(lg);
  lg.insertAdjacentHTML('beforeend', `<span><svg width="30" height="10"><circle cx="15" cy="5" r="4" fill="${INFO[EMIT].color}"/></svg>E-MIT theo β</span><span><svg width="12" height="12"><rect x="1" y="1" width="10" height="10" fill="${INFO[RATE].color}"/></svg>Rate-based</span><span><svg width="12" height="12"><rect x="1" y="1" width="10" height="10" fill="${INFO[NEED].color}" transform="rotate(45 6 6)"/></svg>Need-based*</span>`);
}
function sensTable() {
  const root = $('#sens-table'); let html = '';
  if (st.sweepCap) {
    html += `<details style="margin-top:12px"><summary class="hint" style="cursor:pointer">Bảng số: quét năng lực (kịch bản ${st.sweepCap.scn}, β = ${st.sweepCap.beta}, ${srcText(st.sweepCap)})</summary><table class="t"><thead><tr><th>Năng lực</th><th>J E-MIT</th><th>J Rate</th><th>J Need*</th><th>E-MIT so với Rate</th></tr></thead><tbody>` +
      st.sweepCap.rows.map((r) => `<tr><td>${r.cap}</td><td>${nf(r[EMIT] && r[EMIT].J)}</td><td>${nf(r[RATE] && r[RATE].J)}</td><td>${nf(r[NEED] && r[NEED].J)}</td><td>${r[EMIT] && r[RATE] ? pct((r[RATE].J - r[EMIT].J) / r[RATE].J) : '–'}</td></tr>`).join('') + '</tbody></table></details>';
  }
  if (st.sweepBeta) {
    html += `<details style="margin-top:8px"><summary class="hint" style="cursor:pointer">Bảng số: quét β (kịch bản ${st.sweepBeta.scn}, năng lực ${st.sweepBeta.cap}, ${srcText(st.sweepBeta)})</summary><table class="t"><thead><tr><th>β</th><th>Chi phí E-MIT</th><th>L</th><th>J</th></tr></thead><tbody>` +
      st.sweepBeta.pts.map((p) => `<tr><td>${p.beta}</td><td>${nf(p.cost)}</td><td>${nf(p.L)}</td><td>${nf(p.J)}</td></tr>`).join('') + '</tbody></table></details>';
  }
  root.innerHTML = html;
}
function downloadCsv() {
  const lines = [];
  if (st.sweepCap) {
    lines.push(`# quet nang luc; kich ban ${st.sweepCap.scn}; beta ${st.sweepCap.beta}; ${st.sweepCap.offline ? 'che do ngoai mang: so da tinh san tu snapshot, khong tinh lai' : 'che do tinh truc tiep'}`);
    lines.push('capacity,EMIT_cost,EMIT_L,EMIT_J,RATE_cost,RATE_L,RATE_J,NEED_cost,NEED_L,NEED_J');
    st.sweepCap.rows.forEach((r) => lines.push([r.cap, ...[EMIT, RATE, NEED].flatMap((k) => r[k] ? [r[k].cost, r[k].L, r[k].J] : ['', '', ''])].join(',')));
  }
  if (st.sweepBeta) {
    lines.push(''); lines.push(`# quet beta; kich ban ${st.sweepBeta.scn}; nang luc ${st.sweepBeta.cap}; ${st.sweepBeta.offline ? 'che do ngoai mang: so da tinh san' : 'che do tinh truc tiep'}`);
    lines.push('beta,EMIT_cost,EMIT_L,EMIT_J'); st.sweepBeta.pts.forEach((p) => lines.push([p.beta, p.cost, p.L, p.J].join(',')));
  }
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([lines.join('\n') + '\n'], { type: 'text/csv' }));
  a.download = `tsn_do_nhay_${(st.sweepCap || st.sweepBeta).scn}.csv`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

/* ---------- 5. source and differences from the paper ---------- */
function renderPaper() {
  const d = st.data, E = d.methods[EMIT], info = d.scenario_info, caps = info.group_caps;
  let live = '';
  if (E && E.quota_plan) {
    let atK = 0, zero = 0, cells = 0;
    for (const j of info.reduced_periods) for (const g of GROUPS) {
      const q = E.quota_plan[j][g]; cells += 1; if (q === caps[g]) atK += 1; if (q === 0) zero += 1;
    }
    live = `Ở cấu hình đang xem, E-MIT có <b>${atK}</b> trong ${cells} ô hạn ngạch đúng bằng K (không hợp lệ nếu theo dấu &lt; của bài báo) và <b>${zero}</b> ô bằng 0.`;
  }
  const R = window.TSN_DO_NHAY_LAP, repN = R ? R.rows.reduce((a, r) => a + r.n, 0) : 0, repW = R ? R.rows.reduce((a, r) => a + r.wins, 0) : 0;
  const row = (a, b2, c, e) => `<tr><td>${a}</td><td>${b2}</td><td>${c}</td><td>${e}</td></tr>`;
  const yes = '<span class="tag-yes">Có</span>';
  const mit = [1, 2, 3, 4, 5].map((q) => `<tr><td>${q}</td><td>${Math.ceil(TAU / (2 * q))}</td><td>${nf(TAU / q, 1)}</td></tr>`).join('');
  $('#paper-body').innerHTML = `
    <p class="hint" style="margin-top:8px">Giữ đúng bài báo: ba pha (quy hoạch động chia tổng số lượt, sinh các cách chia theo kỳ, chọn tổ hợp), mục tiêu Eq.(6), mốc tiếp nhận Eq.(8), chi phí Eq.(9)–(11) với Bảng 3, hai phương án đối chứng của §6.2. Dưới đây là những chỗ TSN chọn khác hoặc bài báo không quy định.</p>
    <h3>Chỗ khác bài báo</h3>
    <div class="tbl-wrap"><table class="t txt"><thead><tr><th>Nội dung</th><th>Paper</th><th>TSN</th><th>Đổi kết quả?</th></tr></thead><tbody>
      ${row('Dấu của q và K', 'Eq.(7): q &lt; K (nhưng cột ILP Bảng 5 dùng q = K)', 'q ≤ K', yes + '. ' + live + '<br>Đọc theo q &lt; K: E-MIT vẫn rẻ hơn hai đối chứng ở 6/6 cấu hình (Bảng 4.8).')}
      ${row('Tập chuyến tính chi phí', 'F_ctl theo thời gian điều tiết (động)', 'Cố định ' + info.cohort_count + ' chuyến, chọn trước theo lịch bình thường', yes)}
      ${row('Điểm cuối của L', 'Eq.(12) và Bảng 7 không khớp nhau', 'Cộng cả bước trở về hạn mức bình thường', yes)}
      ${row('Trọng số', 'α, β tùy chọn', 'α = β = 1; β lớn: mục 4.3.1', yes + ' khi β ≥ 100')}
      ${row('Chi phí', 'Bảng 3: H, M, L và khách', 'A320 ↔ hệ số M, ATR72 ↔ L; 150 và 30 khách là giả định', yes + ': đơn vị của paper, không phải tiền')}
      ${row('Need-based', 'Hạn ngạch bình thường K nhân tỷ lệ luồng', 'Need*: năng lực kỳ nhân tỷ lệ nhu cầu mới (bản đúng chữ bài báo chỉ để chẩn đoán)', yes)}
      ${row('Thông tin dùng', 'Không nêu cho hai phương án đối chứng', 'E-MIT biết đủ từng chuyến; hai phương án đối chứng chỉ dùng số đếm', yes)}
      ${row('Giờ yêu cầu', 'Không công bố', 'Công thức cố định; ' + (repN ? nf(R.rows[0].n) + ' bộ giờ khác ở tab Độ nhạy' : 'không ngẫu nhiên'), repN ? `Không đổi chiều: E-MIT rẻ hơn ở ${nf(repW)}/${nf(repN)} lần giải` : yes)}
    </tbody></table></div>
    <details class="more"><summary>MIT (Eq.5) và khoảng cách giữa hai mốc (Eq.8), kỳ 60 phút</summary>
    <div class="tbl-wrap"><table class="t num"><thead><tr><th>Hạn ngạch q</th><th>MIT, phút</th><th>Khoảng cách hai mốc, phút</th></tr></thead><tbody>${mit}</tbody></table></div>
    <p class="hint" style="margin-top:6px">MIT = max{⌈τ/(2q)⌉, t_sep}, làm tròn lên như công thức in; t_sep chưa dùng vì chưa có phân loại cặp tàu bay. MIT chỉ để hiển thị: lịch bay dùng mốc tiếp nhận Eq.(8). Paper làm tròn không nhất quán: Hình 2 làm tròn xuống, Bảng 5 gần nhất, Bảng 6 có cả hai.</p></details>
    <details class="more"><summary>Năm chỗ bài báo tự mâu thuẫn</summary>
    <ul>
      <li>Eq.(7) in q &lt; K, nhưng cột ILP của Bảng 5 có q = K.</li>
      <li>Eq.(8) cho 7,5 phút khi q = 8, văn bản và Hình 4 ghi 7 phút. TSN theo công thức.</li>
      <li>Eq.(12) và Bảng 7: Bảng 7 cho L = 0 với kế hoạch lặp lại.</li>
      <li>Ràng buộc "không cất cánh sớm" in nghiêm ngặt, văn bản nói "tại hoặc sau".</li>
      <li>Thuật toán 2 có lỗi chỉ số trong mã giả; Hình 6 liệt kê 6 cách chia, trong khi có 10 cách chia số nguyên không âm.</li>
    </ul></details>
    <h3>Chưa có</h3>
    <ul>
      <li>Số liệu từng chuyến của Huang (bài báo không công bố), nên không khớp số Bảng 5.</li>
      <li>Độ nhạy theo thời lượng thời tiết.</li>
      <li>CTOT, đường bay, phân cách theo cặp tàu bay.</li>
    </ul>`;
}

/* ---------- footer ---------- */
function renderFoot() {
  const d = st.data, p = d.provenance, ih = p.input_sha256;
  const short = (h) => (h || '').slice(0, 10);
  $('#foot').innerHTML = `<div>${st.offline ? 'Số đã tính sẵn (mở trực tiếp file), không tính lại' : 'Tính trực tiếp bằng bộ giải đã kiểm chứng'}</div>
    <details><summary style="cursor:pointer">Giới hạn cần nói khi trình bày</summary><ul>${d.limitations.map((x) => `<li>${x}</li>`).join('')}</ul></details>
    <details><summary style="cursor:pointer">Mã nguồn và dữ liệu vào</summary><div>Chế độ ${st.offline ? 'SNAPSHOT_REPLAY' : d.mode} · ${d.research_status} · mã nguồn <code>${short(p.code_sha256)}</code> · dữ liệu vào ` +
    Object.keys(ih).map((k) => `<code title="${k}">${short(ih[k])}</code>`).join(' ') + `</div></details>`;
}

/* ---------- repeated-timing sensitivity (read-only; mo_rong/outputs, never recomputed here) ---------- */
// 200 request-time sets per scenario; the same three methods solved on each by the verified engine offline.
st.repVar = 'A';
function drawRepeat() {
  const D = window.TSN_DO_NHAY_LAP, svg = $('#sc4'), sub = $('#rep-sub');
  if (!D) { clear(svg); sub.textContent = 'Không tìm thấy do_nhay_lap.js (xuất bằng python -B -m mo_rong.xuat_web_do_nhay).'; return; }
  const neg = (q) => ({ p05: -q.p95, p25: -q.p75, p50: -q.p50, p75: -q.p25, p95: -q.p05, goc: -q.goc, rank: q.rank });
  const rows = D.rows.filter((r) => r.scn === st.scn && r.var === st.repVar).sort((a, b) => a.cap - b.cap)
    .map((r) => ({ ...r, rate: neg(r.rate), ...(r.need ? { need: neg(r.need) } : {}) }));
  const all = D.rows.filter((r) => r.scn === st.scn);
  const wins = all.reduce((s, r) => s + r.wins, 0), n = all.reduce((s, r) => s + r.n, 0);
  const e1 = st.scn === 'E1';
  sub.textContent = `Kịch bản ${st.scn}: E-MIT có chi phí thấp hơn cả Rate-based và Need-based* ở ${nf(wins)}/${nf(n)} lần giải (3 cách tạo giờ × 3 mức năng lực × 200 bộ).`;
  const ser = e1 ? [['rate', RATE, 'so với Rate-based (= Need-based* ở E1)']] : [['rate', RATE, 'so với Rate-based'], ['need', NEED, 'so với Need-based*']];
  const offs = e1 ? [0] : [-0.17, 0.17];
  const vals = rows.flatMap((r) => ser.flatMap(([k]) => [r[k].p05, r[k].p95, r[k].goc]));
  const yt = niceTicks(Math.min(...vals), 0, 4);
  const mm = lineChart(svg, { H: 270, m: { l: 52, r: 16, t: 12, b: 44 }, xmin: 0.5, xmax: rows.length + 0.5, ymin: yt[0], ymax: yt[yt.length - 1],
    xticks: rows.map((_, i) => i + 1), xfmt: (v) => String(rows[v - 1].cap), yticks: yt, yfmt: (v) => (v < 0 ? '−' : '') + nf(Math.abs(v), 0) + '%',
    xlabel: 'năng lực kỳ 3–4 (lượt/kỳ) · trục đứng: chi phí E-MIT so với đối chứng (âm = rẻ hơn)', series: [] });
  const bw = (mm.X(1) - mm.X(0.5)) * (e1 ? 0.5 : 0.28);
  rows.forEach((r, i) => ser.forEach(([k, key, label], j) => {
    const q = r[k], cx = mm.X(i + 1 + offs[j]), col = INFO[key].color, g = S('g', {}, svg);
    S('line', { x1: cx, x2: cx, y1: mm.Y(q.p05), y2: mm.Y(q.p95) }, g, { stroke: col, 'stroke-width': 1.4 });
    [q.p05, q.p95].forEach((v) => S('line', { x1: cx - bw / 4, x2: cx + bw / 4, y1: mm.Y(v), y2: mm.Y(v) }, g, { stroke: col, 'stroke-width': 1.4 }));
    S('rect', { x: cx - bw / 2, y: mm.Y(q.p75), width: bw, height: Math.max(1, mm.Y(q.p25) - mm.Y(q.p75)), rx: 3 }, g,
      { fill: col, 'fill-opacity': 0.18, stroke: col, 'stroke-width': 1.4 });
    S('line', { x1: cx - bw / 2, x2: cx + bw / 2, y1: mm.Y(q.p50), y2: mm.Y(q.p50) }, g, { stroke: col, 'stroke-width': 2.4 });
    const d = 6, gy = mm.Y(q.goc);
    S('path', { d: `M${cx} ${gy - d}L${cx + d} ${gy}L${cx} ${gy + d}L${cx - d} ${gy}Z` }, g, { fill: 'var(--ink)', stroke: 'var(--surface)', 'stroke-width': 1.5 });
    S('rect', { x: cx - bw / 2 - 4, y: mm.Y(Math.max(q.p95, q.goc)) - 8, width: bw + 8, height: mm.Y(Math.min(q.p05, q.goc)) - mm.Y(Math.max(q.p95, q.goc)) + 16 }, g, { fill: 'transparent' });
    g.onpointermove = (ev) => showTip(`<b>${st.scn} · ${r.cap} lượt/kỳ · ${label}</b><br>trung vị ${sgn(q.p50)} · 90% số bộ trong ${sgn(q.p05)} đến ${sgn(q.p95)}<br>bộ gốc ${sgn(q.goc)} (rẻ hơn mức của ${nf(q.rank, 0)}% số bộ)<br>E-MIT thắng cả hai: ${r.wins}/${r.n}`, ev);
    g.onpointerleave = hideTip;
  }));
  const lg = $('#sc4-legend'); clear(lg);
  ser.forEach(([, key, label]) => lg.insertAdjacentHTML('beforeend', `<span><svg width="14" height="12"><rect x="1" y="1" width="12" height="10" rx="2" fill="${INFO[key].color}" fill-opacity="0.18" stroke="${INFO[key].color}" stroke-width="1.4"/></svg>${label}</span>`));
  lg.insertAdjacentHTML('beforeend', '<span><svg width="14" height="14"><path d="M7 1L13 7L7 13L1 7Z" fill="var(--ink)"/></svg>bộ dữ liệu gốc</span>');
  $('#rep-table').innerHTML = `<details style="margin-top:8px"><summary class="hint" style="cursor:pointer">Bảng số (${st.scn}, ${D.variants[st.repVar]})</summary><table class="t"><thead><tr><th>Năng lực</th><th>So với</th><th>5%</th><th>Trung vị</th><th>95%</th><th>Bộ gốc</th><th>Thắng cả hai</th></tr></thead><tbody>` +
    rows.flatMap((r) => ser.map(([k, key]) => `<tr><td>${r.cap}</td><td>${INFO[key].name}</td><td>${sgn(r[k].p05)}</td><td>${sgn(r[k].p50)}</td><td>${sgn(r[k].p95)}</td><td>${sgn(r[k].goc)}</td><td>${r.wins}/${r.n}</td></tr>`)).join('') + '</tbody></table></details>';
}
$('#seg-rep').onclick = (e) => {
  const b = e.target.closest('button'); if (!b) return;
  st.repVar = b.dataset.v;
  document.querySelectorAll('#seg-rep button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  drawRepeat();
};
$('#tab-sens').addEventListener('click', () => setTimeout(drawRepeat, 0));

/* ---------- wiring ---------- */
$('#seg-scn').onclick = (e) => {
  const b = e.target.closest('button'); if (!b) return;
  cancelSweep(); st.scn = b.dataset.v; st.sweepCap = st.sweepBeta = null; $('#sens-msg').textContent = ''; $('#sens-table').innerHTML = ''; $('#csv').disabled = true;
  document.querySelectorAll('#seg-scn button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  st.pick = null; $('#slotinfo').textContent = 'Chưa chọn mốc.'; reload(0);
  setTimeout(autoSweep, 400);
  drawRepeat();
};
$('#cap').oninput = (e) => { st.cap = Number(e.target.value); $('#cap-val').textContent = st.cap + ' lượt/kỳ'; setPlaying(false); reload(220); };
$('#beta').onchange = (e) => { st.beta = Number(e.target.value); reload(0); };
$('#recalc').onclick = () => reload(0);
$('#play').onclick = () => setPlaying(!st.playing);
$('#rewind').onclick = () => { setPlaying(false); st.t = 0; frame(); };
$('#time').oninput = (e) => { setPlaying(false); st.t = Number(e.target.value); frame(); };
$('#run-cap').onclick = runCap; $('#run-beta').onclick = runBeta; $('#csv').onclick = downloadCsv;
// Mở tab Độ nhạy lần đầu (hoặc sau khi đổi kịch bản) thì tự quét, để không phải nhìn ba khung trống.
// Vẫn là các lần giải thật, cùng cơ chế khoá cấu hình như khi bấm nút.
async function autoSweep() {
  if ($('#p-sens').hidden || sweeping || !st.data) return;
  if (!st.sweepCap) await runSweep('cap');
  if (!st.sweepBeta && !$('#p-sens').hidden && !sweeping) await runSweep('beta');
}
$('#tab-sens').addEventListener('click', () => setTimeout(autoSweep, 0));
document.addEventListener('keydown', (e) => {
  if (e.target.matches('input,select,textarea,button')) return;
  if (e.code === 'Space') { e.preventDefault(); setPlaying(!st.playing); }
});
if (location.protocol === 'file:') st.offline = true;
load();
drawRepeat();
