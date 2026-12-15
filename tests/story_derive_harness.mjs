// Đọc {scn, run} từ stdin, chạy các hàm đọc-lại trong derive.js, in kết quả JSON.
import * as d from '../emit_site/web/story/derive.js';
let raw = ''; for await (const c of process.stdin) raw += c;
const { scn, run, proof } = JSON.parse(raw);
const E = d.method(run, 'E-MIT');
const out = {
  headline: d.compareHeadline(run),
  baseline: d.baselineOf(run).name,
  alloc: d.allocationRow(E),
  grids: E.trace[1].corridors.map(c => { const g = d.candidateGrid(c, scn.capacities.length); return g && { n: g.length, feasible: g.filter(x => x.feasible).length }; }),
  graph: (() => { const g = d.layeredGraph(scn, E.trace[1], E.trace[2]); return g && { edges: g.edges.length, over: g.edges.filter(e => e.over).length, match: g.pruneCountMatches, chosen: g.chosen }; })(),
  hoursBad: d.arrivalsByHour(scn, true).map(h => ({ cap: h.cap, n: h.flights.length, over: h.flights.filter(f => f.over).length })),
  hoursGood: d.arrivalsByHour(scn, false).map(h => ({ cap: h.cap, n: h.flights.length, over: h.flights.filter(f => f.over).length })),
  axis: d.timeAxis(scn, run),
  delayed: d.delayedCount(E),
  clock: [d.clock(scn, 0), d.clock(scn, 75)],
};
if (proof) {
  out.proof = {
    splits: d.enumerateSplits(proof.hand.run),
    handOracle: d.oracleOf(proof.hand.run),
    empty: d.emptyCandidatePhase(proof.baffle.run),
    paper: d.paperCompare(proof.paper, proof.huang.run),
    oracle: d.oracleRows(proof.oracle),
    sim: d.huangSim(proof.huang.scn, proof.huang.run),
    tsnSim: d.tsnSim(proof.tsn),
    tsnCompare: d.tsnCompare(proof.tsn),
    tsnSweep: d.tsnSweep(proof.sens),
    tsnGroups: proof.tsnE2 && d.tsnGroups(proof.tsnE2),
    tsnGroupsE1: d.tsnGroups(proof.tsn),
    ledger: proof.inputs && d.inputLedger(proof.inputs),
    findings: d.keyFindings(proof),
    limits: d.LIMITS,
    s06: proof.s06 && {
      rows: d.s06Rows(proof.s06, 'capacity', 'cost'), summary: d.s06Summary(proof.s06, 'capacity', 'cost'),
      summaryL: d.s06Summary(proof.s06, 'capacity', 'load'), chart: d.s06Chart(proof.s06, 'capacity', 'cost'),
      mainRows: d.s06Rows(proof.s06, 'main', 'cost'), tradeoff: d.s06Tradeoff(proof.s06.find(c => c.id === 'main-24-28')),
      tradeoffBroken: d.s06Tradeoff({ id: 'x', methods: [{ name: 'E-MIT', status: 'resource_limit' }, { name: 'Rate-based', status: 'ok', verification_status: 'pass', metrics: { cost: 5, load: 0 } }, { name: 'Need-based', status: 'ok', verification_status: 'pass', metrics: { cost: 6, load: 0 } }] }), csv: d.s06Csv(proof.s06), oracle: d.s06Oracle(proof.s06Bench),
      broken: d.s06Rows([{ id: 'x', suite: 'duration', x: 4, label: 'x', methods: [
        { name: 'E-MIT', status: 'resource_limit', verification_status: 'unknown' },
        { name: 'Rate-based', status: 'ok', verification_status: 'pass', metrics: { cost: 5 } },
        { name: 'Need-based', status: 'ok', verification_status: 'pass', metrics: { cost: 6 } }] }], 'duration', 'cost'),
    },
  };
}
console.log(JSON.stringify(out));
