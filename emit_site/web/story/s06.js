// Trang S06: chạy bộ thí nghiệm Huang trên bộ giải Python và vẽ lại kết quả. Mọi con số lấy từ derive.js.
import { el, html } from './draw.js';
import { METHODS, nf, S06_METRICS, S06_SUITES, s06Rows, s06Summary, s06Chart, s06Tradeoff, s06Csv, s06Oracle } from './derive.js';

const $ = id => document.getElementById(id);
const root = document.documentElement;

/* ── Nền sáng/tối, dùng chung khoá với câu chuyện ── */
function storedTheme() { try { return localStorage.getItem('emit-theme'); } catch (e) { return null; } }
function setTheme(t, save) {
  root.setAttribute('data-theme', t);
  const b = $('theme');
  b.setAttribute('aria-pressed', String(t === 'dark')); b.querySelector('.lbl').textContent = t === 'dark' ? 'Nền tối' : 'Nền sáng';
  if (save) { try { localStorage.setItem('emit-theme', t); } catch (e) { /* bỏ qua */ } }
}
setTheme(storedTheme() || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'), false);
$('theme').addEventListener('click', () => setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true));

/* ── Trạng thái ── */
const cases = new Map();
let catalog = null, suite = 'main', metric = 'cost', selected = null, active = null, token = 0, oracle = null;
const CASES = () => [...cases.values()];
const metricInfo = () => S06_METRICS.find(m => m.key === metric);
const one = new Intl.NumberFormat('vi-VN', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const pct = v => (v > 0 ? '+' : v < 0 ? '−' : '') + one.format(Math.abs(v * 100)) + '%';
const setShown = (e, on) => (on ? e.removeAttribute('hidden') : e.setAttribute('hidden', ''));
const num = v => nf(v, metricInfo().d);
const cls = M => M.cls;

async function request(url, options) {
  let res;
  try { res = await fetch(url, { cache: 'no-store', ...options }); }
  catch (e) { throw new Error('Không kết nối được máy chủ. Hãy mở lại web bằng MO_WEB.cmd rồi thử lại.'); }
  let data;
  try { data = await res.json(); } catch (e) { throw new Error('Không đọc được phản hồi của máy chủ.'); }
  if (!res.ok) throw new Error(data.error || 'Không thực hiện được yêu cầu.');
  return data;
}
function say(text) { $('status').textContent = text || ''; }
function fail(text) { $('error').hidden = !text; $('error').textContent = text || ''; }
const suiteTotal = s => (catalog && (catalog.suites || []).find(x => x.id === s)?.total_cases) || null;
const doneIn = s => CASES().filter(c => c.suite === s).length;

/* ── Chạy thí nghiệm ── */
function busyUI() {
  const b = Boolean(active);
  $('run-all').disabled = b; $('oracle').disabled = b;
  const rb = document.getElementById('run-suite'); if (rb) rb.disabled = b;
}
function merge(job) {
  (job.cases || []).forEach(c => { if (c.methods && c.methods.length) cases.set(c.id, c); });
}
async function start(which) {
  if (active) return;
  const mine = ++token; fail(null);
  active = { which }; busyUI(); $('prog').hidden = false; $('prog').value = 0; $('prog').max = 1; say('Đang khởi tạo…');
  try {
    let job = await request('/api/huang/jobs', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ suite: which }) });
    while (mine === token) {
      merge(job);
      const total = Math.max(1, job.total || 1), done = job.completed || 0;
      $('prog').max = total; $('prog').value = done;
      say(job.status === 'completed' ? `Xong ${done}/${job.total} ca.` : `Đang tính ${done}/${job.total} ca…`);
      render();
      if (job.status === 'completed') break;
      if (job.status === 'failed') { fail(job.error || 'Thí nghiệm dừng giữa chừng. Các ca đã tính vẫn được giữ.'); break; }
      await new Promise(r => setTimeout(r, 700));
      job = await request('/api/huang/jobs/' + encodeURIComponent(job.id));
    }
  } catch (e) { fail(e.message); say(''); }
  active = null; busyUI(); $('prog').hidden = true; render();
}
async function runOracle() {
  if (active) return;
  const mine = ++token; fail(null); active = { which: 'oracle' }; busyUI(); say('Đang kiểm tra bằng vét cạn…');
  try {
    let job = await request('/api/huang/benchmark', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    while (mine === token && !['completed', 'failed'].includes(job.status)) {
      await new Promise(r => setTimeout(r, 700));
      job = await request('/api/huang/jobs/' + encodeURIComponent(job.id));
    }
    if (job.status === 'failed') fail(job.error || 'Phép kiểm tra dừng giữa chừng.');
    else { oracle = job; say('Đã kiểm tra xong.'); }
  } catch (e) { fail(e.message); say(''); }
  active = null; busyUI(); renderOracle();
}

/* ── Vẽ ── */
const W = 960;
// Vạch trục tròn số (bước 1, 2, 5 × 10^k), mở rộng [lo, hi] ra cho khớp vạch. Trả lại khoảng đã mở rộng để vẽ.
function niceAxis(lo, hi, n = 4) {
  const span = (hi - lo) || Math.abs(hi) || 1, raw = span / n, mag = 10 ** Math.floor(Math.log10(raw)), r = raw / mag;
  const step = (r <= 1 ? 1 : r <= 2 ? 2 : r <= 5 ? 5 : 10) * mag;
  const a = Math.floor(lo / step + 1e-9) * step, b = Math.ceil(hi / step - 1e-9) * step, ticks = [];
  for (let v = a; v <= b + step * 1e-6; v += step) ticks.push(+v.toPrecision(12));
  return { lo: a, hi: b, ticks, step };
}
function gridAndAxis(svg, L, R, T, B, lo, hi, d) {
  const ax = niceAxis(lo, hi), dd = ax.step >= 1 ? 0 : Math.max(d, Math.ceil(-Math.log10(ax.step)));
  ax.ticks.forEach(v => {
    const y = B - (B - T) * (v - ax.lo) / (ax.hi - ax.lo);
    svg.appendChild(el('line', { x1: L, x2: R, y1: y, y2: y, class: 'grid' }));
    svg.appendChild(el('text', { x: L - 10, y: y + 5, 'text-anchor': 'end', class: 'xt', text: nf(v, dd) }));
  });
  return ax;
}
function drawMain(row) {
  const svg = $('chart'); svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} 340`);
  const T = 36, B = 280, L = 90, R = 900, d = metricInfo().d;
  const vals = METHODS.map(M => row.vals[M.key]);
  const hi = gridAndAxis(svg, L, R, T, B, 0, Math.max(1, ...vals.filter(v => v !== null)) * 1.08, d).hi;
  METHODS.forEach((M, i) => {
    const x = L + (R - L) * (i + .5) / 3, v = row.vals[M.key];
    if (v === null) {
      svg.appendChild(el('text', { x, y: B - 14, 'text-anchor': 'middle', class: 'band-t', text: 'chưa có lịch' }));
    } else {
      const h = v / hi * (B - T);
      svg.appendChild(el('rect', { x: x - 70, y: B - h, width: 140, height: h, rx: 6, class: 'bar ' + cls(M) }));
      svg.appendChild(el('text', { x, y: B - h - 10, 'text-anchor': 'middle', class: 'val', text: num(v) }));
    }
    svg.appendChild(el('text', { x, y: B + 28, 'text-anchor': 'middle', class: 'mname ' + cls(M), text: M.label === 'Need-based' ? 'Need-based*' : M.label }));
  });
  svg.appendChild(el('line', { x1: L, x2: R, y1: B, y2: B, class: 'axis' }));
}
function drawSweep(rows) {
  const svg = $('chart'); svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} 360`);
  const ch = s06Chart(CASES(), suite, metric), T = 20, B = 290, L = 96, R = 930, d = metricInfo().d;
  const n = ch.rows.length, step = (R - L) / n, cx = i => L + step * (i + .5);
  const ax = gridAndAxis(svg, L, R, T, B, ch.lo, ch.hi, d);
  const y = v => B - (v - ax.lo) / (ax.hi - ax.lo) * (B - T);
  ch.rows.forEach((r, i) => {
    if (r.id === selected) svg.appendChild(el('rect', { x: L + step * i, y: T, width: step, height: B - T, class: 'sel' }));
    if (r.vals['E-MIT'] === null) {
      svg.appendChild(el('rect', { x: L + step * i + 4, y: T, width: step - 8, height: B - T, rx: 6, class: 'band' }));
      svg.appendChild(el('text', { x: cx(i), y: B - 34, 'text-anchor': 'middle', class: 'band-t', text: 'E-MIT' }));
      svg.appendChild(el('text', { x: cx(i), y: B - 16, 'text-anchor': 'middle', class: 'band-t', text: 'chưa có lịch' }));
    }
    svg.appendChild(el('text', { x: cx(i), y: B + 26, 'text-anchor': 'middle', class: 'xl' + (r.id === selected ? ' on' : ''), text: nf(r.x, 0) }));
  });
  ch.series.forEach(s => {
    let seg = [];
    const flush = () => { if (seg.length > 1) svg.appendChild(el('path', { d: seg.map((p, k) => (k ? 'L' : 'M') + p[0] + ',' + p[1]).join(' '), class: 'ln ' + s.cls })); seg = []; };
    s.points.forEach((p, i) => { if (p.v === null) flush(); else seg.push([cx(i), y(p.v)]); });
    flush();
    s.points.forEach((p, i) => { if (p.v !== null) svg.appendChild(el('circle', { cx: cx(i), cy: y(p.v), r: p.id === selected ? 6.5 : 4.5, class: 'pt ' + s.cls }, el('title', { text: `${s.label}: ${num(p.v)}` }))); });
  });
  svg.appendChild(el('line', { x1: L, x2: R, y1: B, y2: B, class: 'axis' }));
  svg.appendChild(el('text', { x: (L + R) / 2, y: B + 52, 'text-anchor': 'middle', class: 'xt', text: S06_SUITES[suite].xLabel }));
  hits(svg, ch.rows, L, step, T, B);
}
function hits(svg, rows, L, step, T, B) {
  rows.forEach((r, i) => {
    const h = el('rect', { x: L + step * i, y: T, width: step, height: B - T, class: 'hit', role: 'button', tabindex: 0, 'aria-label': 'Xem ' + r.label });
    const go = () => { selected = r.id; render(); };
    h.addEventListener('click', go);
    h.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
    svg.appendChild(h);
  });
}
function drawGap(rows) {
  const svg = $('gap'); svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} 170`);
  const T = 26, B = 140, L = 96, R = 930, n = rows.length, step = (R - L) / n, cx = i => L + step * (i + .5);
  const gs = rows.filter(r => r.gap !== null).map(r => r.gap);
  const top = Math.max(0, ...gs), bot = Math.min(0, ...gs), span = (top - bot) || 1;
  const y = v => T + (top - v) / span * (B - T), y0 = y(0);
  svg.appendChild(el('line', { x1: L, x2: R, y1: y0, y2: y0, class: 'zero' }));
  svg.appendChild(el('text', { x: L - 10, y: y0 + 5, 'text-anchor': 'end', class: 'xt', text: '0%' }));
  rows.forEach((r, i) => {
    if (r.id === selected) svg.appendChild(el('rect', { x: L + step * i, y: T - 18, width: step, height: B - T + 36, class: 'sel' }));
    if (r.gap === null) {
      svg.appendChild(el('rect', { x: cx(i) - 14, y: y0 - 10, width: 28, height: 20, rx: 4, class: 'gap-miss' }));
      return;
    }
    const yy = y(r.gap), kind = r.gap < -1e-9 ? 'lower' : r.gap > 1e-9 ? 'higher' : 'equal';
    svg.appendChild(el('rect', { x: cx(i) - Math.min(18, step / 3), y: Math.min(y0, yy), width: Math.min(36, step * 2 / 3), height: Math.max(2, Math.abs(yy - y0)), rx: 3, class: 'gbar ' + kind }));
    svg.appendChild(el('text', { x: cx(i), y: r.gap < 0 ? yy + 20 : yy - 8, 'text-anchor': 'middle', class: 'val', text: pct(r.gap) }));
  });
  hits(svg, rows, L, step, T - 18, B + 18);
}

// Được và mất của ca đang chọn: mỗi chỉ tiêu một thanh, vẽ đúng tỉ lệ phần trăm (trái = E-MIT thấp hơn = tốt hơn).
function drawTrade(c) {
  const svg = $('trade'); if (!svg) return;
  svg.replaceChildren();
  const rows = s06Tradeoff(c), rh = 46, T = 10, L = 300, R = 870;
  svg.setAttribute('viewBox', `0 0 ${W} ${T * 2 + rows.length * rh}`);
  const gs = rows.filter(r => r.gap !== null).map(r => r.gap);
  const lo = Math.min(0, ...gs), hi = Math.max(0, ...gs), span = (hi - lo) || 1;
  const zx = L + (0 - lo) / span * (R - L), X = v => L + (v - lo) / span * (R - L);
  rows.forEach((r, i) => {
    const y = T + i * rh, mid = y + rh / 2;
    svg.appendChild(el('text', { x: 0, y: mid - 2, class: 'tl', text: r.label }));
    svg.appendChild(el('text', { x: 0, y: mid + 16, class: 'ts', text: r.gap === null ? 'chưa so được' : `${nf(r.emit, S06_METRICS.find(k => k.key === r.key).d)} so với ${nf(r.best, S06_METRICS.find(k => k.key === r.key).d)} (${r.bestName})` }));
    if (r.gap === null) { svg.appendChild(el('rect', { x: zx - 40, y: mid - 11, width: 80, height: 22, rx: 5, class: 'gap-miss' })); return; }
    const x1 = X(Math.min(0, r.gap)), x2 = X(Math.max(0, r.gap)), kind = r.gap < -1e-9 ? 'lower' : r.gap > 1e-9 ? 'higher' : 'equal';
    svg.appendChild(el('rect', { x: x1, y: mid - 11, width: Math.max(3, x2 - x1), height: 22, rx: 3, class: 'gbar ' + kind }));
    svg.appendChild(el('text', { x: (r.gap >= 0 ? x2 : zx) + 8, y: mid + 5, 'text-anchor': 'start', class: 'val', text: pct(r.gap) }));   // luôn bên phải, không đè nhãn chỉ tiêu
  });
  svg.appendChild(el('line', { x1: zx, x2: zx, y1: T, y2: T + rows.length * rh, class: 'zero' }));
}

function phrase(S, what) {
  if (!S.counted) return null;
  const parts = [];
  if (S.lower) parts.push('thấp hơn ở ' + S.lower);
  if (S.equal) parts.push('bằng ở ' + S.equal);
  if (S.higher) parts.push('cao hơn ở ' + S.higher);
  if (S.counted === 1) return `${what}: E-MIT ${S.lower ? 'thấp hơn' : S.higher ? 'cao hơn' : 'bằng'} phương án đối chứng tốt hơn (${pct(S.minGap)}).`;
  return `${what}: E-MIT ${parts.join(', ')}/${S.counted} ca so với phương án đối chứng tốt hơn (${pct(S.minGap)} đến ${pct(S.maxGap)}).`;
}
function renderVerdict(rows) {
  const ul = $('verdict'); ul.replaceChildren();
  const cs = CASES(), a = s06Summary(cs, suite, 'cost'), b = s06Summary(cs, suite, 'load');
  const add = (t, w) => ul.appendChild(html('li', { class: w ? 'warn' : '', text: t }));
  const p1 = phrase(a, 'Chi phí điều tiết'), p2 = phrase(b, 'Biến động hạn ngạch L');
  if (p1) add(p1); if (p2) add(p2 + ' L đo mức đổi hạn ngạch giữa các kỳ, càng thấp càng ổn định.');
  if (a.missing) {
    const why = [...new Set(rows.filter(r => r.gap === null).map(r => r.emitStatus))].join('; ');
    const which = rows.filter(r => r.gap === null && !r.emitUnverified).map(r => r.label).join(', ');
    add(`${a.missing} ca không so sánh được vì E-MIT chưa có lịch (${why}): ${which}.`, true);
  }
  if (a.unverified) add(`${a.unverified} ca E-MIT có lịch nhưng chưa đủ chứng cứ kiểm chứng: ${rows.filter(r => r.emitUnverified).map(r => r.label).join(', ')}.`, true);
  const rest = a.n - doneIn(suite); if (rest > 0) add(`Còn ${rest} ca chưa chạy.`, true);
}
const badge = (m, row) => {
  if (!m || m.status !== 'ok') return `<span class="badge bad">${row.emitStatus}</span>`;
  return m.verification_status === 'pass' ? '<span class="badge pass">đã kiểm tra</span>'
    : m.verification_status === 'fail' ? '<span class="badge bad">không đạt</span>' : '<span class="badge warn">chưa đủ chứng cứ</span>';
};
function renderCase(rows) {
  const box = $('case'), c = cases.get(selected);
  box.hidden = !c; if (!c) return;
  const row = rows.find(r => r.id === selected);
  const emit = c.methods.find(m => m.name === 'E-MIT');
  const head = METHODS.map(M => `<th class="${cls(M)}">${M.label === 'Need-based' ? 'Need-based*' : M.label}</th>`).join('');
  const body = S06_METRICS.map(k => {
    const vs = METHODS.map(M => (c.methods.find(m => m.name === M.key)?.status === 'ok') ? c.methods.find(m => m.name === M.key).metrics[k.key] : null);
    const lo = Math.min(...vs.filter(v => v !== null));
    return `<tr><td>${k.label}</td>${vs.map(v => v === null ? '<td class="na">chưa có</td>' : `<td class="${v === lo ? 'best' : ''}">${nf(v, k.d)}</td>`).join('')}</tr>`;
  }).join('');
  box.innerHTML = `<p class="k">Ca đang chọn</p><h2>${c.label}</h2><h3 class="sub">Được và mất của E-MIT so với phương án đối chứng tốt hơn ở từng chỉ tiêu</h3><svg id="trade" class="chart trade" role="img" aria-label="Chênh lệch phần trăm của E-MIT ở từng chỉ tiêu"></svg><p class="status">Thanh dài đúng tỉ lệ phần trăm. Sang trái: E-MIT thấp hơn (tốt hơn). Sang phải: cao hơn (kém hơn).</p><table><thead><tr><th>Chỉ tiêu (thấp hơn là tốt hơn)</th>${head}</tr></thead><tbody>${body}</tbody></table>
    <p class="status" style="margin-top:8px">Kiểm chứng lịch E-MIT: ${badge(emit, row)}</p>`;
  drawTrade(c);
}
function renderTable(rows) {
  const info = metricInfo();
  $('table').innerHTML = `<table><thead><tr><th>Ca</th>${METHODS.map(M => `<th class="${cls(M)}">${M.label === 'Need-based' ? 'Need-based*' : M.label}<br><small>${info.label}</small></th>`).join('')}<th>E-MIT so với đối chứng tốt hơn</th></tr></thead><tbody>${
    rows.map(r => `<tr class="${r.id === selected ? 'on' : ''}"><td><button type="button" data-id="${r.id}">${r.label}</button></td>${METHODS.map(M => r.vals[M.key] === null ? '<td class="na">chưa có</td>' : `<td>${num(r.vals[M.key])}</td>`).join('')}<td>${r.gap === null ? '—' : pct(r.gap)}</td></tr>`).join('')}</tbody></table>`;
  $('table').querySelectorAll('button[data-id]').forEach(b => b.addEventListener('click', () => { selected = b.dataset.id; render(); }));
}
function renderOracle() {
  const box = $('oracle-out');
  box.hidden = !oracle; if (!oracle) return;
  const o = s06Oracle(oracle);
  if (o.best === null) { box.innerHTML = '<p>Chưa có kết quả vét cạn để đọc.</p>'; return; }
  box.innerHTML = `<p><b>Thí nghiệm chính, vét cạn toàn bộ hạn ngạch nguyên${o.matrices ? ' (' + nf(o.matrices, 0) + ' ma trận khả thi)' : ''}.</b></p>
    <div class="nums"><div><b>${nf(o.best, 0)}</b><span>J nhỏ nhất (tối ưu)</span></div><div><b>${nf(o.emitJ, 0)}</b><span>J của E-MIT</span></div><div><b>${nf(o.gap, 1)}</b><span>chênh ${nf(o.gapPct * 100, 3)}%</span></div></div>
    <p>${o.emitOptimal === false ? 'E-MIT chưa đạt tối ưu toàn tập trên đầu vào này nhưng chỉ lệch rất ít.' : o.emitOptimal ? 'E-MIT đạt tối ưu trên đầu vào này.' : 'Chưa kết luận được về tối ưu của E-MIT.'}${o.complete ? '' : ' Phép vét cạn chưa hoàn tất.'}</p>`;
}

function renderSuites() {
  const bar = $('suites'); bar.replaceChildren();
  Object.entries(S06_SUITES).forEach(([id, s]) => {
    const t = suiteTotal(id), d = doneIn(id);
    const b = html('button', { type: 'button', role: 'tab', 'aria-selected': String(id === suite), onclick: () => { suite = id; selected = null; render(); } },
      s.label, html('small', { text: s.ref + (t ? ` · ${d}/${t} ca` : '') }));
    bar.appendChild(b);
  });
}
function renderMetrics() {
  const box = $('metrics'); box.replaceChildren();
  S06_METRICS.forEach(m => box.appendChild(html('button', { type: 'button', 'aria-pressed': String(m.key === metric), onclick: () => { metric = m.key; render(); } }, m.label)));
}
function render() {
  renderSuites(); renderMetrics();
  const rows = s06Rows(CASES(), suite, metric);
  if (!rows.some(r => r.id === selected)) selected = rows.length ? rows[0].id : null;
  const none = !rows.length;
  $('empty').hidden = !none; $('chart-box').hidden = none; $('verdict').hidden = none; $('legend').hidden = none; $('metrics').hidden = none;
  $('table-box').hidden = none;
  if (none) {
    const t = suiteTotal(suite);
    $('empty').innerHTML = `<p>${S06_SUITES[suite].label} (${S06_SUITES[suite].ref}) chưa được chạy${t ? ` · ${t} ca` : ''}.</p>`;
    const b = html('button', { id: 'run-suite', class: 'btn primary', type: 'button', onclick: () => start(suite) }, 'Chạy nhóm này');
    $('empty').appendChild(b); b.disabled = Boolean(active);
    $('case').hidden = true; return;
  }
  $('legend').innerHTML = METHODS.map(M => `<span><i class="i-${M.cls}"></i>${M.label === 'Need-based' ? 'Need-based*' : M.label}</span>`).join('');
  if (suite === 'main') { drawMain(rows[0]); $('gap').replaceChildren(); setShown($('gap'), false); $('gap-title').hidden = true; }
  else { drawSweep(rows); setShown($('gap'), true); $('gap-title').hidden = false; drawGap(rows);
    $('gap-title').textContent = `${metricInfo().label}: E-MIT hơn hoặc kém phương án đối chứng tốt hơn (âm = E-MIT thấp hơn)`; }
  renderVerdict(rows); renderCase(rows); renderTable(rows);
}

function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type })), a = document.createElement('a');
  a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
$('run-all').addEventListener('click', () => start('all'));
$('oracle').addEventListener('click', runOracle);
$('csv').addEventListener('click', () => CASES().length && download('s06-ket-qua.csv', s06Csv(CASES()), 'text/csv;charset=utf-8'));
$('json').addEventListener('click', () => CASES().length && download('s06-ket-qua.json',
  JSON.stringify({ cases: CASES(), ghi_chu: 'Số liệu từng chuyến là tổng hợp theo Bảng 4; chưa tái lập định lượng Bảng 5.' }, null, 2), 'application/json'));

render();
request('/api/huang/catalog').then(c => {
  catalog = c;
  const n = c.fixture && c.fixture.flight_count;
  if (n) $('lede').textContent = `${n} chuyến, bốn hành lang, giờ cao điểm bị giảm năng lực. Đổi năng lực hoặc thời gian suy giảm rồi chạy lại ba phương án.`;
  render();
}).catch(e => fail(e.message));
start('main');
