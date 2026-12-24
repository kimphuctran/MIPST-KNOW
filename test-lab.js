'use strict';
const assert = require('node:assert/strict');
require('./lab-data.js');
require('./lab-i18n.js');
const {gap,record,policies,names} = require('./lab.js');
const data = globalThis.MIPST_DATA;
const close = (u,v) => assert.ok(Math.abs(u-v)<1e-8, u+' vs '+v);
assert.equal(data.checks,24);
assert.ok(data.gap < 1e-8);
for (const [n,row] of Object.entries(data.scale)) {
  assert.equal(BigInt(row.full),BigInt(row.states)+6n*(1n+2n*2n**BigInt(n)));
  assert.equal(row.width,2);
  assert.ok(row.pairs_harm<=row.single_harm && row.single_harm<=.20);
  assert.ok(row.pairs_combined<=row.single_combined+1e-9);
  assert.ok(row.pairs_combined>=row.pairs_harm-.04-1e-9);
}
assert.ok(data.scale[60].single_combined>0 && data.scale[60].pairs_combined<0);
for (let m=2;m<=16;m++) {
  const g=gap(m);
  close(g.V/g.W,m);
  assert.ok(g.n>=g.budget && 2**g.bits>=m*(m-1));
}
for (const key of Object.keys(names)) {
  const best = Math.min(...['R1','R2','R3'].map(id=>record(key,id).held.J));
  for (const policy of Object.keys(policies)) {
    const {held,planning} = record(key,policy);
    for (const row of [held,planning]) {
      close(row.H, Math.max(row.H1,row.H2,row.H3));
      close(row.J, row.err+.02*row.tests);
      assert.ok(row.tests<=2+1e-8 && row.H<=row.union+1e-8 && row.union<=row.err+1e-8);
    }
    close(held.gap,held.J-best);
    if (policy==='joint') assert.ok(planning.worst_fit>=Math.max(planning.H-.05,planning.gap)-1e-8);
    if (policy==='single'||policy==='pair') assert.ok(planning.worst_fit>=planning.H-1e-8);
  }
}
console.log('Passed four test menus, eight evaluation samples, twelve policies and fifteen information ratios.');

require('./lab-i18n.js');
const markup = require('node:fs').readFileSync(__dirname+'/index.html','utf8');
const keys = [...markup.matchAll(/data-copy="(.*?)"/g)].map(m=>m[1]);
for (const language of ['fr','nl','vi']) {
  const copy = globalThis.MIPST_COPY[language];
  for (const key of keys) assert.ok(copy[key],language+' lacks '+key);
  assert.match(copy.name,/Multi-Incumbent Protection in Sequential Testing.*KNOW.*knowledge.*MIPST-KNOW/);
}
assert.ok(markup.indexOf('Multi-Incumbent Protection in Sequential Testing')<markup.indexOf('MIPST-KNOW'));
console.log('Verified the project name and the labels for all four languages.');

assert.equal(Object.keys(policies).length,12);
assert.equal(data.scale[60].compact,4685);
assert.equal(data.scale[60].forms.tagged[0],9741);
for(const [id,H,N] of [['joint',.080696,3],['emp_joint',.095351,2],['R1',.112433,4]]) {
  const values=Object.keys(names).map(key=>record(key,id).held);
  assert.ok(Math.abs(values.reduce((sum,t)=>sum+t.H,0)/8-H)<1e-6);
  assert.equal(values.filter(t=>Math.max(t.H-.05,t.gap)<=2e-7).length,N);
}
for (const [key,sets] of Object.entries(data.ties)) {
  for (const [id,[lo,hi]] of Object.entries(sets)) {
    const val=record(key,id).held.H;
    assert.ok(lo<=val+2e-7 && val<=hi+2e-7);
  }
}
console.log('Verified the matched objective, reduced LP and near-optimal ranges.');
