// Vỏ của câu chuyện: tải số liệu thật từ bộ giải, dựng từng màn, điều hướng "Tiếp / Lại", đổi nền sáng/tối.
import { html, el, canvas } from './draw.js';
import { SCENES as STORY_SCENES } from './scenes.js';
import { PROOF_SCENES, ORACLE_SCENE } from './proof.js';
import { TSN_SCENES } from './tsn.js';
import { SUMMARY_SCENE, findingCards } from './summary.js';

// Thứ tự: bài toán → kết quả chính (4 câu hỏi) → cách xử lý, so sánh → chứng minh + tái lập Huang
//         → áp dụng Tân Sơn Nhất (giữ/đổi, kịch bản, nguồn gốc đầu vào, chạy, kết quả, ai chịu cái giá, độ nhạy) → vét cạn TSN → tổng kết
const SCENES = [STORY_SCENES[0], SUMMARY_SCENE, ...STORY_SCENES.slice(1), ...PROOF_SCENES, ...TSN_SCENES, ORACLE_SCENE];
// Các màn cần số liệu tải thêm (chứng minh, Huang, Tân Sơn Nhất); các màn còn lại chỉ cần ca 10 chuyến.
const NEEDS_PROOF = new Set([SUMMARY_SCENE, ...PROOF_SCENES, ...TSN_SCENES, ORACLE_SCENE]);
const SRC = { live: 'Tính trực tiếp khi mở trang', stored: 'Đọc kết quả đã lưu', files: 'Đọc từ file đầu vào', mixed: 'Tính trực tiếp + kết quả đã lưu' };
const SRC_TIP = { live: 'Bộ giải chạy lại khi bạn mở trang; không phải số chép sẵn.', stored: 'Đọc bảng đã tính trước (quét độ nhạy hoặc vét cạn) cùng mã băm của bộ giải; không tính lại.', files: 'Đọc thẳng các file dữ liệu đầu vào; không tính lại.', mixed: 'Thẻ 1, 2, 4 tính lại khi mở trang; thẻ 3 đọc bảng độ nhạy và vét cạn đã lưu.' };

const nb = s => s.replace(/E-MIT/g, 'E\u2011MIT');   // không cho tiêu đề ngắt dòng giữa chữ E-MIT
const SCENARIO_ID = 'recovery';
const stage = document.getElementById('stage');
const controls = document.getElementById('controls');
const titleEl = document.getElementById('title');
const askEl = document.getElementById('ask');
const captionEl = document.getElementById('caption');
const detailEl = document.getElementById('detail');
const detailBody = document.getElementById('detail-body');
const prevBtn = document.getElementById('prev');
const nextBtn = document.getElementById('next');
const dots = document.getElementById('acts');
const live = document.getElementById('live');

/* ── Nền sáng/tối ── */
const root = document.documentElement;
function storedTheme() { try { return localStorage.getItem('emit-theme'); } catch (e) { return null; } }
function setTheme(t, save) {
  root.setAttribute('data-theme', t);
  const b = document.getElementById('theme');
  if (b) { b.setAttribute('aria-pressed', String(t === 'dark')); b.querySelector('.lbl').textContent = t === 'dark' ? 'Nền tối' : 'Nền sáng'; }
  if (save) { try { localStorage.setItem('emit-theme', t); } catch (e) { /* bỏ qua */ } }
}
setTheme(storedTheme() || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'), false);
document.getElementById('theme').addEventListener('click', () =>
  setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true));

/* ── Các chặng ── */
const at = sc => SCENES.indexOf(sc) + 1;             // số thứ tự màn (0 = bìa)
const ACTS = [
  { name: 'Bài toán', first: at(STORY_SCENES[0]) },  // bài toán + kết quả chính
  { name: 'Cách xử lý', first: at(STORY_SCENES[1]) },
  { name: 'So sánh', first: at(STORY_SCENES[5]) },
  { name: 'Chứng minh', first: at(PROOF_SCENES[0]) },    // kiểm bằng tay, ca biên
  { name: 'Tái lập', first: at(PROOF_SCENES[2]) },       // Huang: đầu vào, chạy mô phỏng, Bảng 5
  { name: 'Tân Sơn Nhất', first: at(TSN_SCENES[0]) },    // giữ/đổi, kịch bản, nguồn gốc, chạy, kết quả, cái giá, độ nhạy, vét cạn
];
const LAST = SCENES.length + 1;                      // 0 = bìa, 1..n = các màn, LAST = màn kết
const actOf = i => (i <= 0 ? -1 : ACTS.reduce((k, a, j) => (i >= a.first ? j : k), 0));

ACTS.forEach((a, k) => dots.appendChild(html('button', { type: 'button', class: 'act', 'data-k': k, onclick: () => go(a.first) },
  html('b', { text: String(k + 1) }), html('span', { text: a.name }))));

let ctx = null, step = 0, timers = [];

function clear() { timers.forEach(clearTimeout); timers = []; stage.replaceChildren(); controls.replaceChildren(); captionEl.style.display = ''; askEl.replaceChildren(); askEl.hidden = true; }

// Dòng nhỏ trên tiêu đề: câu hỏi của màn và nguồn của số liệu (tính trực tiếp / đã lưu / file đầu vào)
function setAsk(q, src) {
  askEl.replaceChildren();
  if (q) askEl.appendChild(html('span', { class: 'q', text: q }));
  if (src && SRC[src]) askEl.appendChild(html('span', { class: 'src ' + src, title: SRC_TIP[src] }, html('i', { 'aria-hidden': 'true' }), SRC[src]));
  askEl.hidden = !q && !src;
}

function heroArt() {
  const svg = canvas('');
  svg.setAttribute('viewBox', '0 0 520 300'); svg.setAttribute('class', 'hero'); svg.setAttribute('aria-hidden', 'true'); svg.removeAttribute('role'); svg.removeAttribute('aria-label');
  const lanes = [100, 200];
  lanes.forEach(y => svg.appendChild(el('line', { x1: 20, x2: 500, y1: y, y2: y, class: 'lane-line' })));
  // Cổng sector: 7 ô, 4 ô đóng (hổ phách), 3 ô còn mở. Chỉ là hình minh hoạ.
  for (let k = 0; k < 7; k++) svg.appendChild(el('rect', { x: 296, y: 28 + k * 36, width: 22, height: 30, rx: 5, class: k < 3 ? 'gate-open' : 'gate-bar' }));
  lanes.forEach((y, li) => [0, 1, 2].forEach(k => {
    const plane = el('g', { class: 'hplane' + (li ? ' b' : '') }, el('use', { href: '#plane', width: 34, height: 34, x: -17, y: -17 }));
    const mover = el('g', { class: 'fly' }, plane);
    mover.style.animationDelay = (-(k * 3) - li * 1.4) + 's';
    svg.appendChild(el('g', { transform: `translate(0 ${y})` }, mover));
  }));
  return svg;
}

function cover() {
  titleEl.textContent = 'Khi phân khu đột ngột nhận được ít chuyến hơn';
  captionEl.textContent = '';
  detailEl.hidden = true;
  stage.appendChild(html('div', { class: 'cover' },
    html('div', { class: 'cover-text' },
      html('p', { class: 'cover-kicker' }, html('b', { text: 'Chuyên đề' }), 'Điều tiết luồng không lưu bằng E-MIT khi năng lực phân khu suy giảm'),
      html('p', { class: 'lede', text: 'E-MIT điều tiết luồng bay thế nào, và so với các phương án khác ra sao.' }),
      html('button', { type: 'button', class: 'btn primary big', onclick: () => go(1) }, 'Bắt đầu'),
      html('p', { class: 'badge', text: 'Ví dụ tự tạo · 10 chuyến' })),
    heroArt()));
}

function ending() {
  titleEl.textContent = 'Tổng kết: bốn câu trả lời, và nơi tự thử thay đổi điều kiện';
  captionEl.textContent = 'Hai trang dưới đều tính lại bằng bộ giải khi bạn đổi năng lực, β hoặc thời gian suy giảm.';
  detailEl.hidden = true;
  setAsk('Mô phỏng cho thấy gì?', null);
  if (ctx.proof) stage.appendChild(findingCards(ctx, true));
  stage.appendChild(html('div', { class: 'next-cards' },
    html('a', { class: 'ncard link', href: '/tsn/' }, html('span', { class: 'tag', text: 'Mô phỏng chính' }), html('h3', { text: 'Phân khu Tân Sơn Nhất · 144 chuyến, 5 nhóm luồng →' }),
      html('p', { text: 'Kịch bản tổng hợp mô phỏng phân khu ARR Tân Sơn Nhất: đồng hồ phân khu, bảng mốc tiếp nhận theo từng nhóm; đổi năng lực và β để xem kết quả thay đổi.' })),
    html('a', { class: 'ncard link', href: '/s06' }, html('span', { class: 'tag', text: 'Tái lập Huang' }), html('h3', { text: 'Đổi năng lực, thời gian suy giảm và chạy lại →' }),
      html('p', { text: 'Ca của Huang chạy lại ba phương án; xem E-MIT được gì và mất gì ở từng chỉ tiêu.' }))));
}

function show(i) {
  clear();
  step = i;
  document.body.dataset.step = i === 0 ? 'cover' : i === LAST ? 'end' : 'scene';
  if (!ctx) return;
  if (i === 0) cover();
  else if (i === LAST) ending();
  else {
    const sc = SCENES[i - 1];
    if (NEEDS_PROOF.has(sc) && !ctx.proof) {      // số liệu chặng "Chứng minh" còn đang tính
      titleEl.textContent = 'Đang tính các ví dụ kiểm chứng…';
      captionEl.textContent = ''; detailEl.hidden = true;
      stage.appendChild(html('p', { class: 'note', text: 'Bộ giải đang chạy các ví dụ, vài giây nữa.' }));
      ctx.proofReady.then(() => { if (step === i) show(i); });
    } else {
    titleEl.textContent = nb(sc.title(ctx));
    setAsk(sc.ask, sc.src);
    captionEl.textContent = sc.caption(ctx);
    const d = sc.detail(ctx);
    detailEl.hidden = !d; detailEl.open = false;
    detailBody.textContent = d;
    sc.mount(ctx, stage, controls, timers);
    }
  }
  prevBtn.disabled = i === 0;
  nextBtn.hidden = i === 0 || i === LAST;
  prevBtn.hidden = i === 0;
  const a = actOf(i);
  dots.querySelectorAll('.act').forEach((b, k) => {
    b.classList.toggle('on', k === a);
    b.classList.toggle('done', k < a);
    b.setAttribute('aria-current', k === a ? 'step' : 'false');
  });
  document.getElementById('progress').style.setProperty('--p', String(i / LAST));
  live.textContent = titleEl.textContent;
  try { history.replaceState(null, '', '#' + i); } catch (e) { /* bỏ qua */ }
}

function go(i) { show(Math.max(0, Math.min(LAST, i))); }
prevBtn.addEventListener('click', () => go(step - 1));
nextBtn.addEventListener('click', () => go(step + 1));
document.addEventListener('keydown', ev => {
  if (ev.target.closest && ev.target.closest('input,select,textarea')) return;
  if (ev.key === 'ArrowRight' || ev.key === 'PageDown') { ev.preventDefault(); go(step + 1); }
  else if (ev.key === 'ArrowLeft' || ev.key === 'PageUp') { ev.preventDefault(); go(step - 1); }
  else if (ev.key === ' ' && step === 0) { ev.preventDefault(); go(1); }
});

/* ── Số liệu của chặng "Chứng minh": mỗi phần tải riêng, thiếu phần nào thì chỉ màn đó báo lỗi ── */
// Bộ giải Bắc Kinh chỉ nhận một lần tính tại một thời điểm (trả 429 nếu bận), nên các lần tính xếp hàng và thử lại.
async function postRun(scn) {
  for (let tries = 0; tries < 8; tries++) {
    const r = await fetch('/api/run', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(scn) });
    if (r.status === 429) { await new Promise(res => setTimeout(res, 350)); continue; }
    if (!r.ok) throw new Error('run ' + r.status);
    return r.json();
  }
  throw new Error('run busy');
}
async function loadProof(_story) {
  const sres = await fetch('/api/scenarios', { cache: 'no-store' }).then(r => r.json());
  const byId = id => sres.scenarios.find(s => s.id === id);
  const pick = async id => { const scn = byId(id); return scn ? { scn, run: await postRun(scn) } : null; };
  const safe = p => p.then(v => ({ status: 'fulfilled', value: v }), () => ({ status: 'rejected' }));
  const oraclePromise = safe(fetch('/api/oracle', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('oracle ' + r.status); return r.json(); }));
  const hand = await safe(pick('hand'));            // tuần tự, từng lần một
  const baffle = await safe(pick('baffle-empty'));
  const huang = await safe(pick('huang'));
  const solve = scn => safe(fetch('/api/solve?scenario=' + scn + '&capacity=12&alpha=1&beta=1', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('solve ' + r.status); return r.json(); }));
  const tsn = await solve('E1');
  const tsnE2 = await solve('E2');
  const inputs = await safe(fetch('/api/inputs', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('inputs ' + r.status); return r.json(); }));
  const sens = await safe(fetch('/api/sensitivity', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('sensitivity ' + r.status); return r.json(); }));
  const oracle = await oraclePromise;
  const ok = x => (x.status === 'fulfilled' ? x.value : null);
  return { hand: ok(hand), baffle: ok(baffle), huang: ok(huang), oracle: ok(oracle), tsn: ok(tsn), tsnE2: ok(tsnE2), inputs: ok(inputs), sens: ok(sens), paper: sres.paper || null };
}

/* ── Số liệu thật từ bộ giải ── */
async function load() {
  stage.replaceChildren(html('p', { class: 'note', text: 'Đang tính trên bộ giải…' }));
  try {
    const sres = await fetch('/api/scenarios', { cache: 'no-store' });
    if (!sres.ok) throw new Error('scenarios ' + sres.status);
    const scn = (await sres.json()).scenarios.find(s => s.id === SCENARIO_ID);
    if (!scn) throw new Error('Không có kịch bản ' + SCENARIO_ID);
    const rres = await fetch('/api/run', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(scn) });
    if (!rres.ok) throw new Error('run ' + rres.status);
    const run = await rres.json();
    ctx = { scn, run, proof: null, goTo: id => { const k = SCENES.findIndex(x => x.id === id); if (k >= 0) go(k + 1); } };
    ctx.proofReady = loadProof(scn).catch(() => ({})).then(p => { ctx.proof = p; return p; });
    // #12 = màn số 12; #act-5 = màn đầu của chặng thứ 6 (các trang khác trỏ về câu chuyện bằng dạng này)
    const raw = (location.hash || '').slice(1), am = /^act-(\d+)$/.exec(raw);
    const from = am ? (ACTS[Number(am[1])] || {}).first : parseInt(raw, 10);
    show(Number.isInteger(from) ? Math.max(0, Math.min(LAST, from)) : 0);
  } catch (err) {
    stage.replaceChildren(html('div', { class: 'note error' },
      html('p', { text: 'Không kết nối được bộ giải. Hãy mở web bằng MO_WEB_E_MIT.cmd và giữ cửa sổ lệnh đang chạy.' }),
      html('button', { type: 'button', class: 'btn', onclick: load }, 'Thử lại')));
  }
}
load();
