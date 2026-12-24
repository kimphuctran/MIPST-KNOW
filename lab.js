'use strict';

(function main(data) {
  const policies = {
    joint: ['Joint protection', 'Fits the worst of six violations using all within-group pair tables. It targets at most 5% new errors per incumbent and no increase in priced loss against any of them.'],
    emp_joint: ['Empirical joint law','Uses the same six requirements as joint protection, with the empirical joint distribution of the planning rows.'],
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
  const translations = globalThis.MIPST_COPY;
  const labels = Array.from(document.querySelectorAll('[data-copy]'),e=>[e,e.innerHTML]);
  const language = el('language');
  const description = document.querySelector('meta[name=description]');
  const original = {
    title: document.title, description: description.content,
    home: el('top').getAttribute('aria-label'),
    nav: document.querySelector('nav').getAttribute('aria-label'),
    table: document.querySelector('.table-wrap').getAttribute('aria-label'),
    language: language.getAttribute('aria-label')
  };
  let locale, words;
  const msg = (key,values={}) => words[key].replace(/\{(\w+)\}/g,(_,name)=>values[name]);
  const integer = n => Number(n).toLocaleString(locale);
  const decimal = (n,k) => Number(n).toLocaleString(locale, {
    useGrouping:false,minimumFractionDigits:k,maximumFractionDigits:k
  });
  const pct = (n,k=2) => decimal(Math.max(0,n)*100,k)+(locale==='fr'?' %':'%');
  const sign = n => (n>1e-10?'+':n< -1e-10?'−':'')+decimal(Math.abs(n),5);
  function policyText(id) {
    if (locale==='en') return policies[id];
    if (/^R[1-3]$/.test(id)) return [words.inc+' '+id[1],msg('incNote',{i:id[1]})];
    const base = ({raw_fixed:'raw',reference_mix:'mix'})[id] || id;
    return [id==='single'?words.individual:words[base+'Name'], words[base+'Note']];
  }
  function datasetText(id) {
    if (locale==='en') return names[id];
    const [key,part] = id.split('/');
    return part==='test'?words[key]:words[key==='gas'?'gas':'hyd']+' '+part;
  }
  const setWidth = (node,fraction) => { node.style.width = Math.max(0,Math.min(100,fraction*100))+'%'; };
  const make = (tag,text,cls) => {
    const b = document.createElement(tag);
    if (text !== undefined) b.textContent = text;
    if (cls) b.className = cls;
    return b;
  };
  // The full 60-test dimension is larger than Number.MAX_SAFE_INTEGER.
  const groupDigits = raw => BigInt(raw).toLocaleString(locale);
  function showScale(n) {
    const point = data.scale[n];
    const {single_harm:one,pairs_harm:two,pairs_combined:joint} = point;
    write('single',pct(one));
    write('pairs',pct(two));
    setWidth(el('bar-single'),one/.20);
    setWidth(el('bar-pairs'),two/.20);
    write('improvement',decimal((one-two)*100,2)+' '+words.pp);
    write('reduction',msg('reduce',{n,a:pct(one),b:pct(two)}));
    el('joint').replaceChildren(make('strong',joint<=0?words.yes:words.no),
      document.createTextNode(' '+msg('jointResult',{a:sign(joint),b:sign(point.single_combined)})));
    write('local',integer(point.compact));
    const forms = el('exact-forms');
    forms.replaceChildren();
    for(const [id,key] of [['tagged','formLeaf'],['prices','formPrice'],['both','formBoth']]) {
      const row = make('tr'),label = make('th',words[key]);
      label.scope='row';
      const [columns,seconds]=point.forms[id];
      row.append(label,make('td',integer(columns)),make('td',decimal(seconds,3)+' s'));
      forms.append(row);
    }
    write('states',integer(point.states));
    const dim = point.full;
    if (dim.length>10) {
      el('full').replaceChildren(document.createTextNode(decimal(Number(dim)/10**(dim.length-1),2)+' × 10'),make('sup',dim.length-1));
      el('full').title = groupDigits(dim);
    } else {
      write('full',groupDigits(dim));
      el('full').removeAttribute('title');
    }
    write('elapsed',decimal(point.seconds,3)+' s');
    const [mantissa,exponent] = data.gap.toExponential(2).split('e');
    write('checks',msg('verify',{n,d:groupDigits(dim),c:data.checks,e:decimal(mantissa,2)+'e'+exponent}));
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


  const table = new Map();
  function showReplay() {
    const key = el('dataset').value;
    const pol = el('policy').value;
    const {family:r,planning:a,held:b,count} = record(key,pol);
    write('split',msg('split',{p:r.panels,k:r.classes,n:integer(r.train),a:integer(r.plan),b:integer(count)}));
    const range = data.ties[key][pol];
    el('sensitivity').hidden = !range;
    if (range) write('sensitivity',msg('near',{lo:pct(range[0],3),hi:pct(range[1],3)}));
    write('fit',pct(a.H));
    write('held',pct(b.H));
    write('union',pct(b.union));
    write('loss',decimal(b.J,5));
    const delta = b.H-a.H;
    const how = msg(Math.abs(delta)<.00005?'same':delta>0?'up':'down',{d:decimal(100*Math.abs(delta),2)});
    const gapText = msg(Math.abs(b.gap)<.000005?'equal':b.gap>0?'higher':'lower',{g:decimal(Math.abs(b.gap),5)});
    write('interpret',how+' '+gapText);
    const holder = el('harm-bars');
    const limit = Math.max(.05,Math.ceil(b.H*20)/20);
    holder.replaceChildren();
    for (let j=1;j<=3;j++) {
      const rate = b['H'+j];
      const label = make('div',policyText('R'+j)[0],'bar-label');
      label.append(make('strong',pct(rate)));
      const track = make('div',undefined,'track');
      track.setAttribute('aria-hidden','true');
      const fill = make('div',undefined,'fill');
      setWidth(fill,rate/limit);
      track.append(fill);
      holder.append(label,track);
    }
    write('bar-scale',msg('axis',{x:pct(limit,0)}));
    let note = policyText(pol)[1];
    if (pol==='joint'||pol==='emp_joint') note += ' '+msg('worstFit',{x:sign(a.worst_fit)});
    if (['single','pair'].includes(pol)) note += ' '+msg('worstRate',{x:pct(a.worst_fit)});
    if (pol==='raw_fixed') note += ' '+msg('picked',{x:r.raw.replace('-',', ')});
    write('policy-note',note);
    write('refs',msg('refs',{x:r.refs.map(pair=>'('+pair.replace('-',', ')+')').join(' · ')}));
    for (const [id,{row,button}] of table) {
      const hit = id===pol;
      row.classList.toggle('selected',hit);
      button.setAttribute('aria-pressed',String(hit));
      const {held:v} = record(key,id);
      [pct(v.H),pct(v.union),pct(v.err),decimal(v.tests,2),decimal(v.J,5)]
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

  function showGap() {
    const g = gap(Number(el('incumbents').value));
    write('disjoint',g.m<3 ? words.needThree :
       msg('othergap',{m:g.m,b:4*g.m+1,n:integer(1+2*g.pairs)}));
    write('m',g.m);
    write('v',pct(g.V));
    write('w',pct(g.W));
    setWidth(el('v-bar'),g.V/.25);
    setWidth(el('w-bar'),g.W/.25);
    write('ratio',g.m+'×');
    write('ratio-text',msg('ratioText',{m:g.m,v:pct(g.V),w:pct(g.W)}));
    write('bits',msg('bits',{p:g.pairs,b:g.bits,unit:g.bits===1?'bit':'bits',c:g.budget,n:g.n}));
  }
  el('incumbents').addEventListener('input',showGap);

  // Both procedures make ten errors in a population of one hundred.
  function showOverlap() {
    const common = Number(el('common').value);
    write('common-count', integer(common));
    write('lost', integer(10-common)+' / '+integer(100));
  }
  el('common').addEventListener('input',showOverlap);

  const summary=Object.keys(policies).map(id=>{
    const logs=Object.keys(names).map(key=>record(key,id).held);
    const mean=f=>logs.reduce((s,v)=>s+f(v),0)/logs.length;
    const z=v=>Math.max(v.H-.05,v.gap);
    return {id,H:mean(v=>v.H),J:mean(v=>v.J),Z:mean(z),P:logs.filter(v=>z(v)<=2e-7).length};
  });
  function focusPolicy(id,key) {
    if(key) el('dataset').value=key;
    el('policy').value=id;
    showReplay();
    location.hash='benchmark';
    el('policy').focus({preventScroll:true});
  }
  function showRanking() {
    const field=el('metric').value, more=field==='P';
    const rows=[...summary].sort((a,b)=>(more?-1:1)*(a[field]-b[field]));
    const largest=more?8:Math.max(...rows.map(row=>row[field]));
    const list=el('ranking');
    list.replaceChildren();
    for (const row of rows) {
      const isLead=row.id==='joint'||row.id==='emp_joint';
      const item=make('button',undefined,'ranking-item'+(isLead?' featured':''));
      item.type='button';
      const name=make('span',policyText(row.id)[0]);
      const rail=make('span',undefined,'ranking-track'),bar=make('span');
      rail.setAttribute('aria-hidden','true');
      setWidth(bar,row[field]/largest);
      rail.append(bar);
      const value=field==='H'?pct(row.H):more?row.P+' / 8':decimal(row[field],field==='Z'?5:4);
      item.append(name,rail,make('span',value,'metric-value'));
      item.addEventListener('click',()=>focusPolicy(row.id));
      list.append(item);
    }
    ['joint','emp_joint'].forEach((id,i)=>{
      write('match-'+(i+1),policyText(id)[0]);
      write('mean-'+(i+1),pct(summary.find(r=>r.id===id).H));
    });
    el('z-note').hidden=field!=='Z';
  }
  el('metric').addEventListener('change',showRanking);
  el('hyd-jump').addEventListener('click',e=>{e.preventDefault();focusPolicy('joint','hyd3/3');});
  function setLanguage(code) {
    locale = ['fr','nl','vi'].includes(code) ? code : 'en';
    language.value = locale;
    document.documentElement.lang = locale;
    words = translations[locale];
    for (const [node,english] of labels) {
      node.innerHTML = locale==='en'?english:words[node.dataset.copy];
    }
    const a = locale==='en'?original:words;
    language.setAttribute('aria-label',a.language);
    el('top').setAttribute('aria-label',a.home);
    document.querySelector('nav').setAttribute('aria-label',a.nav);
    document.querySelector('.table-wrap').setAttribute('aria-label',a.table);
    document.title = locale==='en'?original.title:words.title+' · '+words.brand;
    description.content = locale==='en'?original.description:words.lead;
    for (const option of el('dataset').options) option.textContent = datasetText(option.value);
    for (const option of el('policy').options) {
      const title = policyText(option.value)[0];
      option.textContent = title;
      table.get(option.value).button.textContent = title;
    }
    showRanking();
    showOverlap();
    showScale(el('sizes').querySelector('input:checked').value);
    showReplay();
    showGap();
  }
  const queryLanguage = () => new URL(location.href).searchParams.get('lang');
  language.addEventListener('change',()=>{
    setLanguage(language.value);
    const url = new URL(location.href);
    url.searchParams.set('lang',locale);
    // Some browsers disallow history changes when opened directly from disk.
    try { history.replaceState(history.state,'',url.href); } catch { /* Display still works offline. */ }
  });
  window.addEventListener('popstate',()=>{
    const requested = queryLanguage()||'en';
    if (requested!==locale && location.protocol!=='file:') setLanguage(requested);
  });
  setLanguage(queryLanguage());
})(globalThis.MIPST_DATA);
