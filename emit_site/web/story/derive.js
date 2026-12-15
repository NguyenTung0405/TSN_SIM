// Chỉ là các phép đọc lại và trình bày số liệu do bộ giải trả về. Không có phép tính mô hình nào ở đây.
// Mọi hàm là hàm thuần (không chạm DOM) để kiểm thử bằng node.

export const METHODS = [
  { key: 'E-MIT', label: 'E-MIT', cls: 'emit' },
  { key: 'Rate-based', label: 'Rate-based', cls: 'rate' },
  { key: 'Need-based', label: 'Need-based*', cls: 'need' },
];

export const nf = (v, d = 1) =>
  new Intl.NumberFormat('vi-VN', { maximumFractionDigits: d }).format(v);

export function method(run, key) {
  const m = run.results.find(r => r.name === key);
  if (!m) throw new Error('Thiếu kết quả của ' + key);
  return m;
}

export function capacityOf(scn, p) {
  return p < scn.capacities.length ? scn.capacities[p] : scn.normal_capacity;
}

export function laneLetter(corridorId, scn) {
  const i = scn.corridors.findIndex(c => c.id === corridorId);
  return String.fromCharCode(65 + i);
}

// Chuyến nào "đến sau khi hết slot" trong giờ của nó, theo thứ tự đến (chưa điều tiết).
export function arrivalsByHour(scn, weather) {
  const n = scn.data_periods;
  const hours = [];
  for (let p = 0; p < n; p++) {
    const cap = weather ? capacityOf(scn, p) : scn.normal_capacity;
    const inHour = scn.flights
      .filter(f => Math.floor(f.etot / scn.tau) === p)
      .sort((a, b) => a.etot - b.etot || a.id.localeCompare(b.id));
    hours.push({ p, cap, normal: scn.normal_capacity,
      flights: inHour.map((f, k) => ({ ...f, over: k >= cap })) });
  }
  return hours;
}

export function allocationRow(m) {
  return m.quotas.map(row => row.reduce((a, b) => a + b, 0));
}

// Các cách chia A_w slot cho 2 kỳ: (i, A_w - i), i = 0..A_w. Chỉ dùng khi dữ liệu khớp đúng cách đếm này.
export function candidateGrid(corridor, nPeriods) {
  if (nPeriods !== 2 || corridor.raw_combinations !== corridor.A_w + 1) return null;
  const feasible = corridor.candidates.map(c => c.quota.join(','));
  const raw = [];
  for (let i = 0; i <= corridor.A_w; i++) {
    const q = [i, corridor.A_w - i];
    raw.push({ quota: q, feasible: feasible.includes(q.join(',')) });
  }
  const ok = raw.filter(r => r.feasible).length === corridor.feasible_candidates;
  return ok ? raw : null;
}

// Đồ thị phân lớp 2 lớp: cạnh nào vượt năng lực từng giờ. Chỉ để vẽ dấu ✕; chỉ dùng khi đếm khớp với bộ giải.
export function layeredGraph(scn, trace2, trace3) {
  const L = trace2.corridors;
  if (L.length !== 2) return null;
  const cap = scn.capacities;
  const nodes = L.map(c => c.candidates.map(k => ({ quota: k.quota, index: k.index })));
  const edges = [];
  nodes[0].forEach((a, i) => nodes[1].forEach((b, j) => {
    const cum = a.quota.map((q, t) => q + b.quota[t]);
    edges.push({ from: i, to: j, cum, over: cum.some((q, t) => q > cap[t]) });
  }));
  const chosen = trace3.chosen_path.map(s => s.candidate_index);
  const claimed = trace3.stats && trace3.stats.capacity_prunes;
  const counted = edges.filter(e => e.over).length;
  return { nodes, edges, chosen, pruneCountMatches: claimed === undefined || claimed === counted };
}

const pct = (a, b) => (b === 0 ? 0 : (a - b) / b);

export function baselineOf(run) {
  const r = method(run, 'Rate-based'), n = method(run, 'Need-based');
  return n.metrics.cost < r.metrics.cost ? n : r;
}

// Câu tiêu đề của màn so sánh: sinh từ số liệu, không viết sẵn.
export function compareHeadline(run) {
  const e = method(run, 'E-MIT'), b = baselineOf(run);
  const eps = 0.005;
  const parts = [['chi phí điều tiết', pct(e.metrics.cost, b.metrics.cost)],
                 ['tổng độ chậm', pct(e.metrics.td, b.metrics.td)]];
  const phrase = ([name, d]) =>
    Math.abs(d) < eps ? name + ' không đổi'
      : (d < 0 ? 'giảm ' : 'tăng ') + name + ' ' + nf(Math.abs(d) * 100) + '%';
  const sign = ([, d]) => (Math.abs(d) < eps ? 0 : d < 0 ? 1 : -1);
  const s = parts.map(sign);
  if (s[0] === 0 && s[1] === 0) return 'E-MIT và ' + b.name + ' cho kết quả như nhau';
  const conn = s[0] * s[1] < 0 ? ' nhưng ' : ' và ';
  return 'E-MIT ' + phrase(parts[0]) + conn + phrase(parts[1]);
}

export const METRICS = [
  { key: 'cost', label: 'Chi phí điều tiết', fmt: v => nf(v, 0) },
  { key: 'td', label: 'Tổng độ chậm', fmt: v => nf(v, 0) },
  { key: 'af', label: 'Chuyến bị chậm', fmt: v => nf(v, 0) },
  { key: 'load', label: 'Biến động (L)', fmt: v => nf(v, 0) },
];

export function maxCtot(run) {
  return Math.max(...run.results.flatMap(m => m.flights.map(f => f.ctot)));
}

export function timeAxis(scn, run) {
  const hrs = Math.max(scn.data_periods, Math.ceil((maxCtot(run) + 1) / scn.tau));
  return { hours: hrs, tmax: hrs * scn.tau };
}

export function clock(scn, minutes) {
  const t = scn.start_hour * 60 + minutes;
  const h = Math.floor(t / 60) % 24, mm = t % 60;
  return String(h).padStart(2, '0') + ':' + String(mm).padStart(2, '0');
}

export function delayedCount(m) {
  return m.flights.filter(f => f.delay > 0).length;
}

/* ───────── Chặng "Chứng minh": các hàm chỉ đọc lại kết quả bộ giải / file vét cạn ───────── */

// Mọi cách chia SC slot của khối suy giảm cho hai luồng (một kỳ), cùng bảng giá trị DP của pha 1.
// Trả null nếu dữ liệu không đúng dạng (không đúng 2 luồng, hoặc tổng không khớp pha 1).
export function enumerateSplits(run) {
  const t1 = run.results.find(r => r.name === 'E-MIT')?.trace?.[0];
  if (!t1 || !t1.value_tables || t1.value_tables.length !== 2) return null;
  const [v0, v1] = t1.value_tables.map(t => t.values);
  const SC = t1.SC, out = [];
  for (let a = 0; a < v0.length; a++) {
    const b = SC - a;
    if (b < 0 || b >= v1.length) continue;
    out.push({ alloc: [a, b], parts: [v0[a], v1[b]], total: v0[a] + v1[b] });
  }
  const chosen = t1.allocations.join(',');
  out.forEach(o => { o.chosen = o.alloc.join(',') === chosen; });
  const best = Math.min(...out.map(o => o.total));
  out.forEach(o => { o.best = Math.abs(o.total - best) < 1e-9; });
  const picked = out.find(o => o.chosen);
  const consistent = !!picked && Math.abs(picked.total - t1.surrogate_cost) < 1e-6;
  return { SC, rows: out, consistent, chosenIsBest: !!picked && picked.best, names: t1.value_tables.map(t => t.corridor) };
}

export function oracleOf(run) {
  const g = run.verification && run.verification.global;
  if (!g) return null;
  return { status: g.status, matrices: g.matrices, gap: g.gap, optimal: g.emit_globally_optimal, limit: g.limit };
}

// Ca mà pha 2 có tập ứng viên rỗng: tìm pha và luồng gây ra.
export function emptyCandidatePhase(run) {
  const e = run.results.find(r => r.name === 'E-MIT');
  if (!e || e.status === 'ok') return null;
  const t2 = e.trace && e.trace.find(t => t.phase === 2);
  const empties = t2 ? t2.corridors.filter(c => c.feasible_candidates === 0).map(c => c.corridor) : [];
  return { status: e.status, error: e.error, empties, phases: (e.trace || []).map(t => t.phase) };
}

// Đối chiếu với Bảng 5 của paper: chỉ đặt hai bên cạnh nhau, không "chấm điểm khớp" tuỳ ý.
export function paperCompare(paper, run) {
  const names = ['E-MIT', 'Rate-based', 'Need-based'];
  const rows = names.map(k => {
    const ours = method(run, k), theirs = paper.table5[k];
    return { key: k, paperCost: theirs.cost, ourCost: ours.metrics.cost, paperQuota: theirs.quotas, ourQuota: ours.quotas,
      relDiff: (ours.metrics.cost - theirs.cost) / theirs.cost };
  });
  const colSums = q => q[0].map((_, t) => q.reduce((s, row) => s + row[t], 0));
  const capOk = rows.every(r => [r.paperQuota, r.ourQuota].every(q => colSums(q).every((v, t) => v === paper.capacity[t])));
  const order = ks => [...ks].sort((a, b) => a.cost - b.cost).map(x => x.key);
  const orderPaper = order(rows.map(r => ({ key: r.key, cost: r.paperCost })));
  const orderOurs = order(rows.map(r => ({ key: r.key, cost: r.ourCost })));
  const matches = rows.every(r => Math.abs(r.relDiff) < 0.005);
  return { rows, capOk, orderPaper, orderOurs, sameOrder: orderPaper.join() === orderOurs.join(),
    emitFirstBoth: orderPaper[0] === 'E-MIT' && orderOurs[0] === 'E-MIT', matches,
    maxAbsDiff: Math.max(...rows.map(r => Math.abs(r.relDiff))),
    maxAbsKey: rows.reduce((a, r) => (Math.abs(r.relDiff) > Math.abs(a.relDiff) ? r : a), rows[0]).key };
}

// Các ca vét cạn của Tân Sơn Nhất: khoảng cách đến phương án tối ưu của E-MIT và của cách tốt hơn trong hai đối chứng tốt hơn.
export function oracleRows(payload) {
  const rows = payload.rows.map(r => {
    const base = Math.min(r.rate_J, r.need_star_J);
    return { id: r.scenario + ' · ' + r.capacity, scenario: r.scenario, capacity: r.capacity, plans: r.plans_enumerated,
      complete: r.plans_enumerated === r.plans_complete, alpha: r.alpha, beta: r.beta,
      emitJ: r.emit_J, optJ: r.global_min_J, rateJ: r.rate_J, needJ: r.need_star_J, emitGap: r.emit_J / r.global_min_J - 1,
      baseGap: base / r.global_min_J - 1, stale: r.stored_code_sha256 !== payload.current_code_sha256 };
  });
  const eps = 1e-9, CORE = [10, 14];   // dải năng lực trình bày trong báo cáo (Chương 4)
  const core = rows.filter(r => r.capacity >= CORE[0] && r.capacity <= CORE[1]), outer = rows.filter(r => !core.includes(r));
  return {
    rows, core: CORE,
    coreN: core.length, coreExact: core.filter(r => Math.abs(r.emitGap) < eps).length,
    outerMax: outer.length ? Math.max(...outer.map(r => r.emitGap)) : 0,
    exact: rows.filter(r => Math.abs(r.emitGap) < eps).length,
    maxEmit: Math.max(...rows.map(r => r.emitGap)),
    emitWorse: rows.filter(r => r.baseGap < r.emitGap - eps).map(r => r.id),   // ca cách khác tốt hơn E-MIT
    emitBetter: rows.filter(r => r.baseGap > r.emitGap + eps).length,
    minPlans: Math.min(...rows.map(r => r.plans)), maxPlans: Math.max(...rows.map(r => r.plans)),
    allComplete: rows.every(r => r.complete),
    staleCount: rows.filter(r => r.stale).length,
    recheckOk: !!(payload.recheck && payload.recheck.all_match),
  };
}

/* ───────── Chặng "Tái lập Huang": đọc lại ca 184 chuyến theo từng giờ ───────── */
// Số đến theo hành lang và giờ (từ ETOT), năng lực từng giờ, và với mỗi phương án:
// số chuyến cất cánh theo hành lang, chuyến còn chờ cuối giờ, chi phí điều tiết tích lũy (cộng chi phí từng chuyến theo giờ cất cánh).
export function huangSim(scn, run) {
  const P = scn.data_periods;
  const arrivals = Array.from({ length: P }, (_, p) =>
    scn.corridors.map(c => scn.flights.filter(f => f.corridor === c.id && Math.floor(f.etot / scn.tau) === p).length));
  const cap = Array.from({ length: P }, (_, p) => capacityOf(scn, p));
  const methods = METHODS.map(M => {
    const m = method(run, M.key);
    const rows = m.periods.map(per => ({ p: per.period, cap: per.capacity,
      released: per.corridors.map(c => c.scheduled), total: per.scheduled, backlog: per.backlog }));
    const costBy = Array(P).fill(0);
    m.flights.forEach(f => { costBy[f.period] += f.cost; });
    let acc = 0;
    const cum = costBy.map(v => (acc += v));
    const peak = rows.reduce((a, r) => (r.backlog > a.backlog ? r : a), rows[0]);
    const clearedAt = rows.findIndex((r, i) => i > peak.p && r.backlog === 0);
    return { key: M.key, cls: M.cls, rows, cum, finalCost: m.metrics.cost, costMatches: Math.abs(acc - m.metrics.cost) < 1e-6 * Math.max(1, m.metrics.cost),
      peakBacklog: peak.backlog, peakHour: peak.p, clearedAt, served: m.metrics.served };
  });
  return { P, corridors: scn.corridors.map(c => c.id), arrivals, cap, normal: scn.normal_capacity, methods,
    total: scn.flights.length, arrivalsTotal: arrivals.flat().reduce((a, b) => a + b, 0) };
}

/* ───────── Chặng "Tân Sơn Nhất": đọc lại kết quả /api/solve (E1, năng lực suy giảm 12) và bảng độ nhạy ───────── */
export const TSN_METHODS = [
  { key: 'E-MIT', api: 'EMIT_HUANG_THREE_STAGE_RESTRICTED', cls: 'emit' },
  { key: 'Rate-based', api: 'RATE_HUANG_INTEGERIZED', cls: 'rate' },
  { key: 'Need-based*', api: 'NEED_SECTOR_SHARE_TSN_STAR', cls: 'need' },
];

export function tsnSim(sol) {
  const info = sol.scenario_info, tau = info.tau_min;
  const groups = Object.keys(info.group_caps);
  const em = sol.methods[TSN_METHODS[0].api];
  const arrivals = em.periods.map(per => groups.map(g => per.by_group[g].new));
  const methods = TSN_METHODS.map(M => {
    const m = sol.methods[M.api];
    const rows = m.periods.map(per => ({ p: per.period, cap: per.capacity, admittedBy: groups.map(g => per.by_group[g].admitted),
      total: per.admitted, backlog: per.backlog_end }));
    const costBy = Array(info.periods).fill(0);
    m.flights.filter(f => f.in_ctl).forEach(f => { costBy[Math.floor(f.scheduled / tau)] += f.cost; });
    let acc = 0;
    const cum = costBy.map(v => (acc += v));
    const zeroAt = rows.findIndex((r, i) => i > 0 && r.backlog === 0 && rows[i - 1].backlog > 0);   // chỉ số (từ 0) của kỳ đầu tiên hết tồn đọng
    return { key: M.key, cls: M.cls, rows, cum, zeroAt, metrics: m.metrics, costMatches: Math.abs(acc - m.metrics.Cost_ctl) < 1e-6 * Math.max(1, m.metrics.Cost_ctl),
      admittedTotal: rows.reduce((s, r) => s + r.total, 0) };
  });
  // chỉ vẽ tới kỳ cuối còn có chuyến đến, chuyến được xả hoặc chuyến còn chờ
  let last = 0;
  for (let p = 0; p < info.periods; p++) {
    if (arrivals[p].some(v => v) || methods.some(m => m.rows[p].total || m.rows[p].backlog)) last = p;
  }
  const reduced = info.reduced_periods.slice();
  return { P: last + 1, allP: info.periods, groups, groupCaps: info.group_caps, arrivals: arrivals.slice(0, last + 1),
    cap: info.capacities.slice(0, last + 1), normal: info.normal_capacity, reduced, flights: info.flight_count, cohort: info.cohort_count,
    methods, alpha: sol.request.alpha, beta: sol.request.beta, capacityReduced: sol.request.reduced_capacity };
}

// So E-MIT với phương án đối chứng tốt hơn (chi phí điều tiết thấp hơn) trong Rate-based và Need-based*.
export function tsnCompare(sol) {
  const [e, r, n] = TSN_METHODS.map(M => ({ key: M.key, ...sol.methods[M.api].metrics }));
  const best = n.Cost_ctl < r.Cost_ctl ? n : r;
  const tie = Math.abs(r.Cost_ctl - n.Cost_ctl) < 1e-9;
  return { emit: e, rate: r, need: n, best, tie, costChange: e.Cost_ctl / best.Cost_ctl - 1,
    jChange: e.J / Math.min(r.J, n.J) - 1, lEmit: e.L, lBest: best.L, sameSchedule: tie && r.L === n.L };
}

// Bảng độ nhạy theo năng lực: mỗi cấu hình (kịch bản, năng lực) so E-MIT với phương án đối chứng tốt hơn.
export function tsnSweep(payload) {
  const by = new Map(payload.rows.map(r => [r.scenario + '|' + r.capacity + '|' + r.method, r]));
  const keys = [...new Set(payload.rows.map(r => r.scenario + '|' + r.capacity))];
  const eps = 1e-9;
  const rows = [];
  keys.forEach(k => {
    const [sc, cap] = k.split('|');
    const e = by.get(k + '|EMIT'), r = by.get(k + '|RATE'), n = by.get(k + '|NEED_STAR');
    if (![e, r, n].every(x => x && x.status === 'COMPLETE' && x.cost !== null)) return;
    const bestCost = Math.min(r.cost, n.cost), bestJ = Math.min(r.J, n.J);
    rows.push({ scenario: sc, capacity: Number(cap), costChange: e.cost / bestCost - 1, jChange: e.J / bestJ - 1,
      lEmit: e.L, lBest: (r.cost <= n.cost ? r : n).L, vsRate: e.cost / r.cost - 1 });
  });
  rows.sort((a, b) => a.scenario.localeCompare(b.scenario) || a.capacity - b.capacity);
  const cnt = (f) => rows.filter(f).length;
  return { rows, n: rows.length, skipped: keys.length - rows.length,
    lower: cnt(r => r.costChange < -eps), equal: cnt(r => Math.abs(r.costChange) <= eps), higher: cnt(r => r.costChange > eps),
    maxHigher: Math.max(0, ...rows.map(r => r.costChange)), maxLower: Math.min(0, ...rows.map(r => r.costChange)),
    jLower: cnt(r => r.jChange < -eps), jHigher: cnt(r => r.jChange > eps), maxJHigher: Math.max(0, ...rows.map(r => r.jChange)),
    lHigher: cnt(r => r.lEmit > r.lBest), scenarios: [...new Set(rows.map(r => r.scenario))],
    stale: payload.stored_code_sha256 !== payload.current_code_sha256 };
}

// ---- S06: bộ thí nghiệm Huang (đọc lại kết quả công việc Python, không tính mô hình) ----
export const S06_METRICS = [
  { key: 'cost', label: 'Chi phí điều tiết', unit: 'đơn vị chi phí', d: 0 },
  { key: 'af', label: 'Số chuyến chậm', unit: 'chuyến', d: 0 },
  { key: 'td', label: 'Tổng độ chậm', unit: 'phút', d: 0 },
  { key: 'ad', label: 'Độ chậm trung bình', unit: 'phút / chuyến chậm', d: 1 },
  { key: 'load', label: 'Biến động hạn ngạch L', unit: 'L', d: 0 },
  { key: 'objective', label: 'Mục tiêu J', unit: 'chi phí + L', d: 0 },
];
export const S06_SUITES = {
  main: { label: 'Thí nghiệm chính', ref: 'Bảng 5', xLabel: '' },
  capacity: { label: 'Đổi năng lực', ref: 'Hình 9', xLabel: 'Năng lực kỳ 2 (chuyến/giờ), kỳ 1 giữ 30' },
  duration: { label: 'Đổi thời gian suy giảm', ref: 'Hình 10', xLabel: 'Số kỳ suy giảm (mỗi kỳ 31 chuyến)' },
};
const S06_STATUS = {
  ok: 'có lịch', resource_limit: 'chạm giới hạn tài nguyên', infeasible_candidates: 'không có ứng viên',
  running: 'đang tính', queued: 'đang chờ', failed: 'lỗi',
};
export const s06Status = m => (m && m.verification_status === 'fail') ? 'không đạt kiểm chứng' : (S06_STATUS[m && m.status] || 'chưa có kết quả');

// Giá trị của một phương án trong một ca; null nếu không có lịch hợp lệ.
export function s06Value(c, name, metric) {
  const m = (c.methods || []).find(x => x.name === name);
  if (!m || m.status !== 'ok' || m.verification_status === 'fail') return null;
  const v = m.metrics && m.metrics[metric];
  return typeof v === 'number' && Number.isFinite(v) ? v : null;
}

// Mỗi ca một hàng: giá trị ba phương án, và E-MIT hơn/kém bao nhiêu % so với phương án đối chứng tốt hơn
// (âm = E-MIT thấp hơn). Chỉ tính khi cả ba có giá trị.
export function s06Rows(cases, suite, metric) {
  return cases.filter(c => c.suite === suite).sort((a, b) => a.x - b.x).map(c => {
    const vals = Object.fromEntries(METHODS.map(M => [M.key, s06Value(c, M.key, metric)]));
    const all = METHODS.every(M => vals[M.key] !== null);
    const emit = (c.methods || []).find(x => x.name === 'E-MIT');
    const best = all ? Math.min(vals['Rate-based'], vals['Need-based']) : null;
    return { id: c.id, label: c.label, x: c.x, vals, all, gap: all && best > 0 ? vals['E-MIT'] / best - 1 : null,
      emitStatus: s06Status(emit), emitUnverified: !!emit && emit.status === 'ok' && emit.verification_status !== 'pass',
      verification: c.verification_status };
  });
}

// Được và mất của một ca: với từng chỉ tiêu, E-MIT hơn/kém bao nhiêu % so với phương án đối chứng tốt hơn của chỉ tiêu đó
// (âm = E-MIT thấp hơn = tốt hơn). Chỉ tiêu nào thiếu một phương án hoặc đối chứng bằng 0 thì gap = null (không bịa).
export function s06Tradeoff(c) {
  return S06_METRICS.map(k => {
    const emit = s06Value(c, 'E-MIT', k.key), rate = s06Value(c, 'Rate-based', k.key), need = s06Value(c, 'Need-based', k.key);
    const all = emit !== null && rate !== null && need !== null;
    const best = all ? Math.min(rate, need) : null;
    return { key: k.key, label: k.label, emit, rate, need, best, bestName: all ? (rate <= need ? 'Rate-based' : 'Need-based*') : null,
      gap: all && best > 0 ? emit / best - 1 : null };
  });
}

// Tóm tắt một nhóm ca: bao nhiêu ca E-MIT thấp hơn / bằng / cao hơn, và bao nhiêu ca thiếu kết quả E-MIT.
export function s06Summary(cases, suite, metric) {
  const rows = s06Rows(cases, suite, metric), eps = 1e-9;
  const ok = rows.filter(r => r.gap !== null);
  return { n: rows.length, counted: ok.length, missing: rows.length - ok.length,
    lower: ok.filter(r => r.gap < -eps).length, equal: ok.filter(r => Math.abs(r.gap) <= eps).length,
    higher: ok.filter(r => r.gap > eps).length,
    minGap: ok.length ? Math.min(...ok.map(r => r.gap)) : null, maxGap: ok.length ? Math.max(...ok.map(r => r.gap)) : null,
    unverified: rows.filter(r => r.emitUnverified).length };
}

// Đường vẽ: mỗi phương án một dãy điểm (y = null thì ngắt đường), và khoảng trục y.
export function s06Chart(cases, suite, metric) {
  const rows = s06Rows(cases, suite, metric);
  const vals = rows.flatMap(r => METHODS.map(M => r.vals[M.key])).filter(v => v !== null);
  if (!vals.length) return { rows, lo: 0, hi: 1, series: [] };
  const lo0 = Math.min(...vals), hi0 = Math.max(...vals), pad = Math.max((hi0 - lo0) * .15, Math.abs(hi0) * .01, 1e-9);
  return { rows, lo: lo0 - pad, hi: hi0 + pad,
    series: METHODS.map(M => ({ key: M.key, cls: M.cls, label: M.label, points: rows.map(r => ({ id: r.id, x: r.x, v: r.vals[M.key] })) })) };
}

// CSV gọn cho báo cáo: mỗi dòng một ca × phương án.
export function s06Csv(cases) {
  const cell = v => { const s = String(v ?? ''); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const head = ['ca', 'nhom', 'nhan', 'phuong_phap', 'trang_thai', 'kiem_chung', ...S06_METRICS.map(m => m.key)];
  const rows = cases.flatMap(c => (c.methods || []).map(m => [c.id, c.suite, c.label, m.name, m.status, m.verification_status,
    ...S06_METRICS.map(k => (m.metrics && m.metrics[k.key]) ?? '')]));
  return '﻿' + [head, ...rows].map(r => r.map(cell).join(',')).join('\r\n');
}

// Kết quả kiểm tra vét cạn của S06 gốc: J nhỏ nhất, J của E-MIT, chênh lệch tuyệt đối và tương đối.
export function s06Oracle(job) {
  const b = (job && (job.benchmark || job.result)) || job || {};
  const ok = typeof b.best === 'number' && typeof b.gap === 'number';
  return { status: b.status || 'unknown', best: ok ? b.best : null, gap: ok ? b.gap : null,
    emitJ: ok ? b.best + b.gap : null, gapPct: ok && b.best > 0 ? b.gap / b.best : null,
    matrices: typeof b.matrices === 'number' ? b.matrices : null, complete: b.complete === true,
    emitOptimal: b.emit_globally_optimal === true ? true : b.emit_globally_optimal === false ? false : null };
}

/* ───────── Ai chịu cái giá: độ trễ theo nhóm luồng (tập tính chi phí) ───────── */
// Đọc lại từng chuyến của engine: trung bình và lớn nhất của phút chờ theo nhóm, hạn ngạch ở các kỳ suy giảm.
export function tsnGroups(sol) {
  const info = sol.scenario_info, groups = Object.keys(info.group_caps), red = info.reduced_periods.slice();
  const methods = TSN_METHODS.map(M => {
    const m = sol.methods[M.api];
    const by = groups.map(g => {
      const d = m.flights.filter(f => f.group === g).map(f => f.delay);   // mọi chuyến của nhóm, như mục 4.2.1 của báo cáo
      return { g, n: d.length, mean: d.length ? d.reduce((a, b) => a + b, 0) / d.length : 0, max: d.length ? Math.max(...d) : 0,
        quota: red.map(p => m.quota_plan[p][g]) };
    });
    return { key: M.key, cls: M.cls, by, cost: m.metrics.Cost_ctl };
  });
  const [e, ...cmp] = methods;
  const rows = groups.map((g, i) => {
    const cm = cmp.map(c => c.by[i].mean), cx = cmp.map(c => c.by[i].max);
    return { g, emitMean: e.by[i].mean, emitMax: e.by[i].max, cmpMin: Math.min(...cm), cmpMax: Math.max(...cm), cmpMaxDelay: Math.max(...cx),
      excess: e.by[i].mean - Math.min(...cm), zeroQuota: e.by[i].quota.every(q => q === 0) };
  });
  const worst = rows.reduce((a, r) => (r.excess > a.excess ? r : a), rows[0]);
  const bestCost = Math.min(...cmp.map(c => c.cost));
  return { scenario: sol.request.scenario, capacity: sol.request.reduced_capacity, reduced: red, groups, methods, rows, worst,
    zeroGroups: rows.filter(r => r.zeroQuota).map(r => r.g), costChange: e.cost / bestCost - 1,
    vmax: Math.max(...methods.flatMap(m => m.by.map(b => b.mean))) };
}

/* ───────── Nguồn gốc đầu vào: nhóm theo loại (tài liệu / giả định / tính ra) ───────── */
export const INPUT_KINDS = [
  { kind: 'paper', name: 'Lấy từ bài báo', cls: 'k-paper' },
  { kind: 'assumed', name: 'Nhóm giả định', cls: 'k-assumed' },
  { kind: 'derived', name: 'Tính ra từ hai loại trên', cls: 'k-derived' },
];
export function inputLedger(payload) {
  const cols = INPUT_KINDS.map(K => ({ ...K, items: payload.items.filter(i => i.kind === K.kind) }));
  return { cols, n: payload.items.length, unknown: payload.items.filter(i => !INPUT_KINDS.some(K => K.kind === i.kind)).length,
    formulaOk: payload.items.filter(i => 'formula_ok' in i).every(i => i.formula_ok) };
}

/* ───────── Kết quả chính: bốn câu hỏi, mỗi câu một con số, đều đọc lại từ các hàm trên ───────── */
export const LIMITS = ['Dữ liệu tổng hợp, không phải số vận hành', 'E-MIT biết từng chuyến, đối chứng chỉ biết số đếm', 'J là quy ước của mô hình, không phải tiền'];
export function keyFindings(proof) {
  const out = [];
  const sp = proof.hand && enumerateSplits(proof.hand.run);
  const em = proof.baffle && emptyCandidatePhase(proof.baffle.run);
  const pc = proof.huang && proof.paper && paperCompare(proof.paper, proof.huang.run);
  if (sp) out.push({ id: 'correct', ask: 'Bộ giải có làm đúng E-MIT không?', to: 'proof-hand',
    big: sp.chosenIsBest && sp.consistent ? 'Khớp' : 'Chưa khớp', tone: sp.chosenIsBest && sp.consistent ? 'ok' : 'cost',
    bigNote: 'khi kiểm bằng tay' + (em ? ' và ở ca biên' : ''),
    facts: [`Ca nhỏ: E-MIT ${sp.chosenIsBest ? 'chọn đúng' : 'không chọn'} cách rẻ nhất trong ${sp.rows.length} cách chia`]
      .concat(pc ? [pc.matches ? 'Khớp Bảng 5 của Huang' : `Bảng 5 của Huang: lệch tới ${nf(pc.maxAbsDiff * 100, 0)}%; bài báo không công bố từng chuyến nên chưa so trực tiếp được`] : []) });
  if (proof.tsn) {
    const c = tsnCompare(proof.tsn);
    out.push({ id: 'gain', ask: 'Ở Tân Sơn Nhất, E-MIT tốt hơn bao nhiêu?', to: 'tsn-result',
      big: (c.costChange < 0 ? '−' : '+') + nf(Math.abs(c.costChange) * 100, 1) + '%', tone: c.costChange < 0 ? 'ok' : 'cost',
      bigNote: 'chi phí điều tiết so với phương án đối chứng tốt hơn',
      facts: [`Kịch bản E1, năng lực kỳ suy giảm ${proof.tsn.request.reduced_capacity}, α = ${nf(proof.tsn.request.alpha, 0)}, β = ${nf(proof.tsn.request.beta, 0)}`,
        `Đổi lại L (dao động hạn ngạch) tăng từ ${c.lBest} lên ${c.lEmit}`] });
  }
  if (proof.sens) {
    const w = tsnSweep(proof.sens);
    const o = proof.oracle && oracleRows(proof.oracle);
    out.push({ id: 'always', ask: 'E-MIT có luôn thắng không?', to: 'tsn-sweep',
      big: `${w.lower}/${w.n}`, tone: w.higher === 0 ? 'ok' : 'neutral', bigNote: 'cấu hình năng lực E-MIT rẻ hơn',
      facts: [`Bằng ở ${w.equal}, đắt hơn ở ${w.higher} (nhiều nhất +${nf(w.maxHigher * 100, 1)}%)`]
        .concat(o ? [o.coreN ? `Vét cạn: đúng tối ưu ở ${o.coreExact}/${o.coreN} ca C = ${o.core[0]}–${o.core[1]}; tổng ${o.rows.length} ca, đúng tối ưu ở ${o.exact}`
                             : `Vét cạn ${o.rows.length} ca: E-MIT đúng tối ưu ở ${o.exact}, lệch tối đa ${nf(o.maxEmit * 100, 1)}%`] : []) });
  }
  if (proof.tsnE2) {
    const g = tsnGroups(proof.tsnE2), w = g.worst;
    const cmp = Math.round(w.cmpMin) === Math.round(w.cmpMax) ? nf(w.cmpMin, 0) : nf(w.cmpMin, 0) + '–' + nf(w.cmpMax, 0);
    out.push({ id: 'price', ask: 'Ai chịu cái giá?', to: 'tsn-groups',
      big: `${w.g}: ${nf(w.emitMean, 0)} phút`, tone: 'cost', bigNote: 'độ chậm trung bình với E-MIT ở E2',
      facts: [`Hai phương án đối chứng: ${cmp} phút; độ chậm lớn nhất của ${w.g} là ${nf(w.emitMax, 0)} phút`]
        .concat(g.zeroGroups.length ? [`E-MIT cho ${g.zeroGroups.join(' và ')} hạn ngạch 0 suốt hai kỳ suy giảm`] : []) });
  }
  return out;
}
