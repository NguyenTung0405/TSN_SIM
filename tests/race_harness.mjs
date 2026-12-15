// Đọc {E1, E2} (kết quả /api/solve) từ stdin, chạy raceData/costAt của màn "chạy song song", in JSON.
import { raceData, costAt, raceBeats, heldAt } from '../emit_site/web/story/race.js';
let raw = ''; for await (const c of process.stdin) raw += c;
const sols = JSON.parse(raw), out = {};
for (const [k, sol] of Object.entries(sols)) {
  const d = raceData(sol);
  out[k] = { names: d.sides.map(s => s.name), totals: d.sides.map(s => s.total), endCost: d.sides.map(s => costAt(s, 1e9)),
    atEnd: d.sides.map(s => costAt(s, d.end)), n: d.sides.map(s => s.fl.length), gain: d.gain, same: d.same, end: d.end,
    beats: raceBeats(d).map(b => ({ t: b.t, text: b.text, held: d.sides.map(sd => heldAt(sd, b.t)) })) };
}
console.log(JSON.stringify(out));
