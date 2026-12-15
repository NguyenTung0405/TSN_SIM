// Presentation-only checks. Imports are restricted to the new TSN web namespace.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve, dirname} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {webcrypto, createHash} from 'node:crypto';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const web = resolve(root, '../../beijing_emit/web/story/tsn-sim');
const {parseFrozenModule, verifyFrozenModule} = await import(pathToFileURL(resolve(web,'state.js')));
const {renderDashboard} = await import(pathToFileURL(resolve(web,'app.js')));
const raw = readFileSync(resolve(web,'frozen-data.js'),'utf8');
const info = parseFrozenModule(readFileSync(resolve(web,'snapshot-info.js'),'utf8'));
const data = await verifyFrozenModule(raw,info,webcrypto.subtle);
let views = 0;
for (const item of data.cases) {
  for (let period = 0; period < 12; period++) {
    for (const group of ['all','G4']) {
      const html = renderDashboard(data,{scenario:item.scenario,method:item.method,
        period,group,compareMetric:'Cost_all'});
      assert(!/undefined|NaN|Infinity/.test(html),`${item.scenario}/${item.method}/${period}/${group}`);
      assert(html.includes(new Intl.NumberFormat('vi-VN',{maximumFractionDigits:2}).format(item.metrics.Cost_ctl)));
      assert(html.includes(`Kỳ ${period} ·`));
      views++;
    }
  }
}
assert.equal(views,144);
assert.equal(data.cases.reduce((n,c)=>n+c.group_periods.length,0),360);
console.log(JSON.stringify({status:'PASS',research_status:'EXPLORATORY_NOT_FINAL',
  cases:data.cases.length,group_period_rows:360,rendered_views:views,
  data_sha256:createHash('sha256').update(raw).digest('hex'),
  webcrypto_checked:true,new_simulation_run:false},null,2));
