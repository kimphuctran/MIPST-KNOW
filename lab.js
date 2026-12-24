'use strict';

(function main(data) {
  const policies = {
    joint: ['Joint protection', 'Fits the worst of six violations using all within-group pair tables. It targets at most 5% new errors per incumbent and no increase in priced loss against any of them.'],
    pair: ['Paired probabilities', 'Minimises worst harm across joint laws consistent with all measured pairs in the same group. It has no secondary cost target.'],
    single: ['Individual probabilities', 'Minimises worst harm across all laws with the measured class frequencies and individual panel probabilities.'],
    floor: ['Empirical protection', 'Minimises the largest new-error rate on the planning data, then selects the lowest priced loss at that optimum.'],
    penalty: ['Mean harm penalty', 'Minimises planning loss plus ten times the average new-error rate across the three incumbents.'],
    minJ: ['Minimum priced loss', 'Minimises the estimated error probability plus the price of tests on the planning records.'],
    raw_fixed: ['Fixed raw pair', 'A fixed pair of panels is selected by planning error. An ensemble of extremely randomised trees uses their original measurements and always buys both panels.'],
    reference_mix: ['Equal mixture', 'Selects one of the three incumbent procedures with equal probability before seeing a record.'],
    R1: ['Incumbent 1', 'Uses the first incumbent as the candidate, so it introduces zero new errors against itself.'],
    R2: ['Incumbent 2', 'Uses the second incumbent as the candidate, so it introduces zero new errors against itself.'],
    R3: ['Incumbent 3', 'Uses the third incumbent as the candidate, so it introduces zero new errors against itself.']
  };
  const names = {
    'gas/8': 'Gas sensors · Batch 8',
    'gas/9': 'Gas sensors · Batch 9',
    'gas/10': 'Gas sensors · Batch 10',
    'hyd3/3': 'Hydraulics · Cooler 3',
    'hyd20/20': 'Hydraulics · Cooler 20',
    'hyd100/100': 'Hydraulics · Cooler 100',
    'digits/test': 'Handwritten digits',
    'wine/test': 'Wine chemistry'
  };

  function gap(m) {
    if (!Number.isInteger(m) || m < 2) throw new RangeError('Expected at least two incumbents');
    const pairs = m*(m-1);
    const bits = Math.ceil(Math.log2(pairs));
    return {m,pairs,bits,n:1+bits+2*pairs,budget:1+bits+2*m,V:.45/2,W:.45/(2*m)};
  }
  function record(key,policy) {
    const [tag,target] = key.split('/');
    const family = data.data[tag];
    const get = name => {
      const row = family.targets[name].policies[policy];
      return Object.fromEntries(data.columns.map((col,i)=>[col,row[i]]));
    };
    return {family,planning:get('plan'),held:get(target),count:family.targets[target].count};
  }
  const inNode = typeof module !== 'undefined' && module.exports;
  if (inNode) {
    module.exports = {gap,record,policies,names};
    return;
  }
  const el = id => document.getElementById(id);
  const write = (id,text) => { el(id).textContent = text; };
  const integer = n => Number(n).toLocaleString('en-US');
  const pct = n => (Math.max(0,n)*100).toFixed(2)+'%';
  const sign = n => (n>1e-10?'+':n< -1e-10?'−':'')+Math.abs(n).toFixed(5);
  const setWidth = (node,fraction) => { node.style.width = Math.max(0,Math.min(100,fraction*100))+'%'; };
  const make = (tag,text,cls) => {
    const b = document.createElement(tag);
    if (text !== undefined) b.textContent = text;
    if (cls) b.className = cls;
    return b;
  };
  const groupDigits = raw => raw.replace(/\B(?=(\d{3})+(?!\d))/g,',');
  function showScale(n) {
    const point = data.scale[n];
    const {single_harm:one,pairs_harm:two,pairs_combined:joint} = point;
    write('single',pct(one));
    write('pairs',pct(two));
    setWidth(el('bar-single'),one/.20);
    setWidth(el('bar-pairs'),two/.20);
    write('improvement',((one-two)*100).toFixed(2)+' pp');
    write('reduction','For '+n+' available tests, paired information reduces the minimum worst harm from '+pct(one)+' to '+pct(two)+'. The change is in percentage points.');
    const verdict = (joint<=0?'Feasible':'Infeasible')+' with paired information. ';
    el('joint').replaceChildren(make('strong',verdict),
      document.createTextNode('The joint value is '+sign(joint)+' with pairs and '+sign(point.single_combined)+' with individual probabilities. Both harm and priced loss enter this check.'));
    write('local',integer(point.local));
    write('states',integer(point.states));
    const dim = point.full;
    if (dim.length>10) {
      el('full').replaceChildren(document.createTextNode((Number(dim)/10**(dim.length-1)).toFixed(2)+' × 10'),make('sup',dim.length-1));
      el('full').title = groupDigits(dim);
    } else {
      write('full',groupDigits(dim));
      el('full').removeAttribute('title');
    }
    write('elapsed',point.seconds.toFixed(3)+' s');
    write('checks','For '+n+' tests, the full formulation would use '+groupDigits(dim)+' variables. On '+data.checks+' separate seven- and eight-test checks an independently formulated full-table programme matched the local solution within '+data.gap.toExponential(2)+' in absolute value.');
  }
  for (const n of Object.keys(data.scale)) {
    const label = make('label');
    const choice = make('input');
    choice.type = 'radio';
    choice.name = 'menu';
    choice.value = n;
    choice.checked = n === '60';
    choice.addEventListener('change',()=>showScale(n));
    label.append(choice,make('span',n));
    el('sizes').append(label);
  }
  showScale('60');

  const table = new Map();
  function showReplay() {
    const key = el('dataset').value;
    const pol = el('policy').value;
    const {family:r,planning:a,held:b,count} = record(key,pol);
    write('split',r.panels+' panels · '+r.classes+' classes · '+integer(r.train)+' training rows · '+integer(r.plan)+' planning rows · '+integer(count)+' held-out rows');
    write('fit',pct(a.H));
    write('held',pct(b.H));
    write('union',pct(b.union));
    write('loss',b.J.toFixed(5));
    const delta = b.H-a.H;
    const how = Math.abs(delta)<.00005?'changed by less than 0.005 percentage points':
      (delta>0?'rose':'fell')+' by '+(100*Math.abs(delta)).toFixed(2)+' percentage points';
    const gapText = Math.abs(b.gap)<.000005?'matches the best incumbent at the displayed precision':
      'is '+Math.abs(b.gap).toFixed(5)+(b.gap>0?' above':' below')+' the lowest incumbent loss';
    write('interpret','Worst harm '+how+' on replay. The held-out priced loss '+gapText+'.');
    const holder = el('harm-bars');
    const limit = Math.max(.05,Math.ceil(b.H*20)/20);
    holder.replaceChildren();
    for (let j=1;j<=3;j++) {
      const rate = b['H'+j];
      const label = make('div','Incumbent '+j,'bar-label');
      label.append(make('strong',pct(rate)));
      const track = make('div',undefined,'track');
      track.setAttribute('aria-hidden','true');
      const fill = make('div',undefined,'fill');
      setWidth(fill,rate/limit);
      track.append(fill);
      holder.append(label,track);
    }
    write('bar-scale','Bars run from 0% to '+Math.round(100*limit)+'% for this selection.');
    let note = policies[pol][1];
    if (pol==='joint') note += ' Its fitted worst violation is '+sign(a.worst_fit)+'.';
    if (['single','pair'].includes(pol)) note += ' Its fitted worst-case rate is '+pct(a.worst_fit)+'.';
    if (pol==='raw_fixed') note += ' Selected panels '+r.raw.replace('-',', ')+'.';
    write('policy-note',note);
    write('refs','Incumbent panel pairs are '+r.refs.map(pair=>'('+pair.replace('-',', ')+')').join(' · ')+'.');
    for (const [id,{row,button}] of table) {
      const hit = id===pol;
      row.classList.toggle('selected',hit);
      button.setAttribute('aria-pressed',String(hit));
      const {held:v} = record(key,id);
      [pct(v.H),pct(v.union),pct(v.err),v.tests.toFixed(2),v.J.toFixed(5)]
        .forEach((value,i)=> { row.cells[i+1].textContent=value; });
    }
  }
  for (const [key,label] of Object.entries(names)) el('dataset').add(new Option(label,key));
  for (const [key,[label]] of Object.entries(policies)) {
    el('policy').add(new Option(label,key));
    const row = make('tr'), th = make('th'), button = make('button',label);
    th.scope = 'row';
    button.type = 'button';
    button.addEventListener('click',()=>{
      el('policy').value=key;
      showReplay();
    });
    th.append(button);
    row.append(th);
    for(let i=0;i<5;i++) row.append(make('td'));
    table.set(key,{row,button});
    el('comparison').append(row);
  }
  el('dataset').value='gas/10';
  el('policy').value='joint';
  el('dataset').addEventListener('change',showReplay);
  el('policy').addEventListener('change',showReplay);
  showReplay();

  function showGap() {
    const g = gap(Number(el('incumbents').value));
    write('m',g.m);
    write('v',pct(g.V));
    write('w',pct(g.W));
    setWidth(el('v-bar'),g.V/.25);
    setWidth(el('w-bar'),g.W/.25);
    write('ratio',g.m+'×');
    write('ratio-text','With '+g.m+' incumbents the worst rate is '+pct(g.V)+' when choosing first and '+pct(g.W)+' when the joint law is known.');
    write('bits','There are '+g.pairs+' ordered conflicts, encoded with '+g.bits+' ID '+(g.bits===1?'bit':'bits')+'. The policy can buy '+g.budget+' of '+g.n+' binary tests along a path.');
  }
  el('incumbents').addEventListener('input',showGap);
  showGap();
})(globalThis.MIPST_DATA);
