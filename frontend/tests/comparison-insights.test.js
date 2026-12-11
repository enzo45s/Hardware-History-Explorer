import test from 'node:test';
import assert from 'node:assert/strict';
import { comparisonInsights as run, normalizeComparison, finiteNumber, historicalDate, COMPARISON_RULES } from '../src/comparison-insights.js';
const source = { id: 1, title: 'Documento del catalogo', url: 'https://example.org/manual' };
const spec = (component,property,value,unit) => ({ component_type:component, property_name:property, numeric_value: typeof value==='number'?value:null, text_value:typeof value==='number'?null:value, unit, sources:[source] });
const machine = (id, opts={}) => ({ id, model_name:'Sistema '+id, manufacturer:'Produttore '+id, manufacturer_id:id,
  categories:['Personal computer'], releases:[{id,market:'Stati Uniti',release_date: String(1980+id),date_evidence:{kind:'documented_launch',source_ids:[1]},sources:[source]}],
  configurations:[{id:id*10,variant_name:'Scheda tecnica',specifications:[spec('CPU','Modello',id===1?'Intel 8086':'Zilog Z80'),spec('CPU','Frequenza',id,'MHz'),spec('RAM','Capacità',id*128,'KiB')]}],...opts });
const rawPrice = (id,amount,currency='USD',opts={}) => ({id,market:'Stati Uniti',price:amount,currency,price_type:'prezzo riportato',release_date:String(1980+id),sources:[source],...opts});
function priced(id, amount, {currency='USD',context='configurazione base',status='Prezzo di lancio con fonte',notes='',...opts}={}) {
  const release=rawPrice(id,amount,currency,opts);
  return machine(id,{releases:[release],facts:[{type:'Contesto del prezzo',sources:[source],statement:`ID: ${id}; Prezzo al lancio: ${amount}; Valuta: ${currency}; Mercato / Paese: ${opts.market||'Stati Uniti'}; Configurazione cui si riferisce: ${context}; Stato ricerca: ${status}; Note: ${notes}`} ]});
}
const text = (result,id) => result.observations.find(o=>o.ruleId===id)?.text || '';
const observation = (result,id) => result.observations.find(o=>o.ruleId===id);

test('CPU summary includes stored architectures, their citations and an explanation distinct from bus or performance',()=>{
  const a=machine(1),b=machine(2),architectureSource={id:99,title:'Manuale architettura',url:'https://example.org/architecture'};
  a.configurations[0].specifications.push({...spec('CPU','Architettura',16,'bit'),sources:[architectureSource]});
  b.configurations[0].specifications.push(spec('CPU','Architettura',8,'bit'));
  const before=structuredClone([a,b]),o=observation(run([a,b]),'technical.cpu');
  assert.equal(o.layout.title,'Processori e famiglie');
  assert.match(o.layout.items[0].text,/Intel 8086; famiglia x86; architettura a 16 bit/);
  assert.match(o.layout.items[1].text,/Zilog Z80; famiglia Z80; architettura a 8 bit/);
  assert.match(o.layout.notes.join(' '),/8 e 16 bit.*bus esterno.*non stabilisce da solo la velocità/s);
  assert(o.sources.some(s=>s.url===architectureSource.url));
  assert.deepEqual([a,b],before);
});

test('same CPU and unrecognized models still include their reported architecture; missing widths are never inferred',()=>{
  const a=machine(1),b=machine(2);
  b.configurations[0].specifications[0]=spec('CPU','Modello','Intel 8086');
  for(const c of [a,b])c.configurations[0].specifications.push(spec('CPU','Architettura',16,'bit'));
  let o=observation(run([a,b]),'technical.cpu');
  assert.equal(o.layout.title,'Processori e famiglie');assert(o.layout.items.every(i=>i.text.includes('architettura a 16 bit')));
  assert.match(o.text,/stesso modello di CPU/);
  a.configurations[0].specifications[0]=spec('CPU','Modello','Processore personalizzato A');
  b.configurations[0].specifications[0]=spec('CPU','Modello','Processore personalizzato B');
  b.configurations[0].specifications.at(-1).verification_status='rejected';
  o=observation(run([a,b]),'technical.cpu');
  assert.match(o.layout.items[1].text,/architettura non documentata/);
  assert.doesNotMatch(o.layout.items[1].text,/architettura a 16 bit/);
  a.configurations[0].specifications.splice(-1,1);
  assert(observation(run([a,b]),'technical.cpu').layout.items.every(i=>i.text.includes('architettura non documentata')));
});

test('architecture commentary respects active configurations, decimal systems and heterogeneous CPU widths',()=>{
  const a=machine(1),b=machine(2);
  a.configurations=[{id:10,specifications:[spec('CPU','Modello','Intel 8086'),spec('CPU','Architettura',16,'bit')]},
    {id:11,specifications:[spec('CPU','Modello','Intel 80386'),spec('CPU','Architettura',32,'bit')]}];
  b.configurations[0].specifications.push(spec('CPU','Architettura',8,'bit'));
  assert.match(observation(run([a,b]),'technical.cpu').layout.items[0].text,/architettura non documentata in modo univoco/);
  assert.match(observation(run([a,b],{1:11}),'technical.cpu').layout.items[0].text,/architettura a 32 bit/);
  a.configurations=[{id:10,specifications:[spec('CPU','Architettura','Decimale')]}];
  b.configurations=[{id:20,specifications:[spec('CPU','Architettura','8 / 16 bit')]}];
  let o=observation(run([a,b]),'technical.cpu');
  assert.match(o.layout.items[0].text,/architettura decimale/);assert.match(o.text,/non vengono assimilate.*classi binarie/);
  assert.match(o.layout.items[1].text,/8 \/ 16 bit/);assert.match(o.text,/larghezze multiple restano distinte/);
  b.configurations[0].specifications=[spec('CPU','Modello','Motorola MC68008'),spec('CPU','Architettura',32,'bit')];
  o=observation(run([a,b]),'technical.cpu');assert.match(o.text,/16\/32 bit.*modello di programmazione.*bus esterno/s);
});

test('persisted numeric CPU widths participate in comparisons; unknown and rejected widths do not',()=>{
  const a=machine(1),b=machine(2);
  a.configurations[0].specifications.push(spec('CPU','Architettura',16,'bit'));
  b.configurations[0].specifications.push(spec('CPU','Architettura',8,'bit'));
  const before=structuredClone([a,b]);
  assert.match(text(run([a,b]),'technical.architecture'),/«Sistema 1» — 16 bit/);
  assert.match(text(run([a,b]),'technical.architecture'),/«Sistema 2» — 8 bit/);
  assert.deepEqual([a,b],before);
  b.configurations[0].specifications.at(-1).verification_status='rejected';
  assert.equal(text(run([a,b]),'technical.architecture'),'');
  b.configurations[0].specifications.splice(-1,1,spec('CPU','Architettura','Non documentata'));
  assert.equal(text(run([a,b]),'technical.architecture'),'');
});

test('clock ratio note explicitly names both systems, values and difference',()=>{
  const a=machine(1,{model_name:'Amstrad PPC640'}),b=machine(2,{model_name:'BBC Micro Model B'});
  a.configurations[0].specifications=[spec('CPU','Frequenza',8,'MHz')];
  b.configurations[0].specifications=[spec('CPU','Frequenza',2,'MHz')];
  const o=observation(run([a,b]),'technical.clock');
  assert.match(o.layout.notes[0],/Amstrad PPC640.*8 MHz.*4 volte.*BBC Micro Model B.*2 MHz.*6 MHz/);
  assert.match(o.text,/Amstrad PPC640.*8 MHz.*4 volte.*BBC Micro Model B.*2 MHz.*6 MHz/s);
  assert(o.layout.notes.some(n=>n.includes('non misura le prestazioni')));
});

test('two systems: historical range, sourced RAM/clock and recognized CPU families; no mutation or AI',()=>{
  const input=[machine(1),machine(2)],before=structuredClone(input),old=globalThis.fetch;
  globalThis.fetch=()=>assert.fail('The engine must never fetch');
  try {
    const result=run(input);
    assert.match(text(result,'technical.ram'),/256 KB.*128 KB.*2 volte.*128 KB/s);
    assert.match(text(result,'history.chronology'),/1981.*1982.*1 anno di calendario/s);
    assert.match(text(result,'technical.cpu'),/x86/);assert.match(text(result,'technical.cpu'),/Z80/);
    assert.match(text(result,'technical.clock'),/non misura le prestazioni/);
    assert.deepEqual(input,before);assert(result.observations.length<=8);
  } finally {globalThis.fetch=old;}
});
test('entire set, ties, subset scope and majority manufacturer without pairwise explosion',()=>{
  const input=[machine(1),machine(2),machine(3),machine(4),machine(5)];
  for(const c of input.slice(0,3)){c.manufacturer='Acme';c.manufacturer_id=10;}
  input[3].configurations[0].specifications=[spec('RAM','Capacità',384,'KiB')];
  input[4].configurations=[];
  const result=run(input);
  assert.match(text(result,'technical.ram'),/4 sistemi.*5 selezionati/);
  assert.match(text(result,'technical.ram'),/Sistema 3.*Sistema 4/);
  assert.equal(result.observations.filter(o=>o.ruleId==='technical.ram').length,1);
  assert.match(text(result,'history.manufacturers'),/3 dei 5/);
});
test('exact byte conversion uses original units, never the KB reader label of an IEC value',()=>{
  const a=machine(1),b=machine(2);
  a.configurations[0].specifications=[spec('RAM','Capacità',512,'KiB')];
  b.configurations[0].specifications=[spec('RAM','Capacità',1,'MiB')];
  assert.match(text(run([a,b]),'technical.ram'),/1 MB.*512 KB.*2 volte/);
  a.configurations[0].specifications[0].unit='KB';b.configurations[0].specifications[0].unit='MB';
  assert.equal(text(run([a,b]),'technical.ram'),'');assert.match(text(run([a,b]),'technical.units'),/non consente di equiparare/);
  b.configurations[0].specifications[0]=spec('RAM','Capacità',1024,'KB');
  assert.match(text(run([a,b]),'technical.ram'),/2 volte/);
});
test('main RAM never comes from maximum, video RAM, references, ranges, conflicting or estimated assertions',()=>{
  const a=machine(1),b=machine(2);
  for(const invalid of [spec('RAM','Capacità massima',64,'MiB'),spec('RAM','Capacità di riferimento',64,'KiB'),spec('Video','Memoria',64,'KiB'),spec('RAM','Capacità','16–64 KB'),{...spec('RAM','Capacità',64,'KiB'),resolution_state:'conflicting'},{...spec('RAM','Capacità',64,'KiB'),estimated:true}]) {
    b.configurations[0].specifications=[invalid];assert.equal(text(run([a,b]),'technical.ram'),'');
  }
  b.configurations[0].specifications=[{...spec('RAM','Capacità',64,'KiB'),catalog_metric:'ram.capacity',resolution_state:'reference',memory_values:[{number:64,unit:'KiB',text:'',role:'',qualifier:''}]}];
  assert.equal(text(run([a,b]),'technical.ram'),'');
});
test('all variants require the same value in every configuration; selecting a canonical/old ID updates results',()=>{
  const a=machine(1),b=machine(2);
  b.display_configurations=[{id:20,configuration_ids:[20,21],variant_name:'Base',specifications:[spec('RAM','Capacità',256,'KiB')]},{id:22,variant_name:'Espansa',specifications:[spec('RAM','Capacità',512,'KiB')]}];
  assert.equal(text(run([a,b]),'technical.ram'),'');
  assert.match(text(run([a,b],{2:21}),'technical.ram'),/256 KB/);
  assert.match(text(run([a,b],{2:22}),'technical.ram'),/512 KB.*4 volte/);
  b.display_configurations[1].specifications=[];assert.equal(text(run([a,b]),'technical.ram'),'');
  assert.equal(text(run([a,b],{2:'deleted'}),'technical.ram'),'');
});
test('persisted memory_values are read numerically and normalized/raw inputs remain unchanged',()=>{
  const a=machine(1),b=machine(2),s=spec('RAM','Capacità',null);
  Object.assign(s,{catalog_metric:'ram.capacity',resolution_state:'reported',normalized:{component_type:'RAM',property_name:'Capacità',text_value:'1 MB'},memory_values:[{number:1,unit:'MiB',text:'',role:'',qualifier:''}]});
  b.configurations[0].specifications=[s];assert.match(text(run([a,b]),'technical.ram'),/1 MB.*8 volte/);
  s.memory_values.push({number:2,unit:'MiB',text:'',role:'',qualifier:''});assert.equal(text(run([a,b]),'technical.ram'),'');
});
test('ROM, hard disks, architecture/OS/video descriptors: different storage types are not ranked',()=>{
  const a=machine(1),b=machine(2);
  a.configurations[0].specifications=[spec('ROM','Capacità',16,'KiB'),spec('Storage','Disco rigido',10,'GB'),spec('Sistema operativo','Nome','CP/M 2.2'),spec('Video','Modalità testo','80 × 24')];
  b.configurations[0].specifications=[spec('ROM','Capacità',32,'KiB'),spec('Storage','Disco rigido',20,'GB'),spec('Sistema operativo','Nome','CP/M 2.2'),spec('Video','Modalità testo','40 × 24')];
  let result=run([a,b]);assert.match(text(result,'technical.rom'),/32 KB/);assert.match(text(result,'technical.disk'),/20 GB/);assert.match(text(result,'technical.context.software')||text(result,'technical.os'),/CP\/M/);
  b.configurations[0].specifications[1]=spec('Floppy','Capacità',40,'GB');assert.equal(text(run([a,b]),'technical.disk'),'');
});
test('dates: reference/production/presentation, invalid, unsourced overview and contradictory years cannot establish a launch',()=>{
  const a=machine(1),b=machine(2);
  for(const invalid of [{release_date:'1982',date_scope:'reference'},{release_date:'1982',date_evidence:{kind:'documented_production'}},{release_date:'1982',date_evidence:{kind:'documented_presentation'}},{release_date:'1982-02-31'},{release_date:'1982',sources:[]}]) {
    b.releases=[{sources:[source],...invalid}];assert.equal(text(run([a,b]),'history.chronology'),'');
  }
  b.releases=[];b.first_release='1982';b.year=1982;assert.equal(text(run([a,b]),'history.chronology'),'');
  b.releases=[{release_date:'1982',market:'USA',sources:[source]},{release_date:'1983',market:'USA',sources:[source]}];assert.equal(text(run([a,b]),'history.chronology'),'');
  b.releases[1].market='Stati Uniti';assert.equal(text(run([a,b]),'history.chronology'),'');
  b.releases[1].market='Europa';assert.match(text(run([a,b]),'history.chronology'),/1982/);
  assert.equal(historicalDate('1900-02-29'),null);assert(historicalDate('2000-02-29'));
});
test('same documented year is not treated as proof of the same generation',()=>{
  const a=machine(1),b=machine(2);b.releases[0].release_date='1981-12';
  assert.match(text(run([a,b]),'history.chronology'),/tutte nel 1981/);
  assert.match(text(run([a,b]),'history.chronology'),/non identifica una generazione/);
});
test('nominal launch price difference, percentage uses the named minimum as base, and ratio',()=>{
  const result=run([priced(1,100),priced(2,125)]),o=observation(result,'economic.nominal');assert(o);
  assert.match(o.text,/USD.*non corretti per l’inflazione/s);assert.match(o.text,/25 USD, pari al 25% del prezzo minimo di «Sistema 1» \(rapporto 1,25:1\)/);
  assert.deepEqual(o.coverage,{documented:2,total:2});assert(o.sources.length);
});
test('prices across documented offer years remain nominal and no inflation strategy fabricates factors',()=>{
  const result=run([priced(1,100),priced(2,200)]);
  assert.match(text(result,'economic.nominal'),/1981 e 1982/);assert.match(text(result,'economic.nominal'),/non corretti per l’inflazione/);
  assert.throws(()=>run([priced(1,100),priced(2,200)],{}, {priceBasis:'inflation'}),RangeError);
});
test('model dates and workbook launch years are not invented as dates of a regional price',()=>{
  const a=priced(1,100,{date_scope:'model'}),b=priced(2,200,{date_scope:'model'});
  for(const c of [a,b])c.facts[0].statement+='; Anno lancio: 1920';
  const result=run([a,b]);assert.match(text(result,'economic.nominal'),/La data del prezzo non è accertata/);assert.doesNotMatch(text(result,'economic.nominal'),/1920|date delle offerte documentate/);
});
test('different currencies use documented historical rates instead of comparing face amounts',()=>{
  const a=priced(1,100),b=priced(2,200,{currency:'GBP'});const r=run([a,b]);
  assert.equal(text(r,'economic.nominal'),'');assert.match(text(r,'economic.reported'),/200 GBP ≈ 349,6 USD/);
  assert.match(text(r,'economic.historical'),/349,6 USD.*249,6 USD.*249,6%/);
  assert.match(text(r,'economic.historical'),/Nessuna.*1,748.*1982/s);
});
test('3+ prices, ties and missing data: maxima/minima refer only to a comparable subset',()=>{
  const all=[priced(1,100),priced(2,100),priced(3,200),machine(4)];const r=run(all),o=observation(r,'economic.nominal');
  assert.match(o.text,/3 sistemi.*4 selezionati/);assert.match(o.text,/Minimo: 100 USD per «Sistema 1» e «Sistema 2»/);
  assert.equal(o.coverage.documented,3);
  assert.match(text(run([priced(1,100),priced(2,100)]),'economic.nominal'),/Prezzo uguale/);
});
test('unknown configuration, kit/assembled, monitor/peripherals, taxes, markets, estimates/later lists are not indiscriminately compared',()=>{
  const a=priced(1,100);
  for(const options of [{context:'configurazione completa'},{context:'configurazione base con monitor'},{context:'kit base'},{context:'computer assemblato'},{context:'configurazione base con stampante'},{context:'configurazione base con mouse'},{notes:'IVA esclusa'},{market:'Regno Unito'},{price_type:'listino successivo'},{status:'Prezzo stimato'},{status:'Prezzo della famiglia/variante diversa'}]) {
    const r=run([a,priced(2,200,options)]);assert.equal(text(r,'economic.nominal'),'',JSON.stringify(options));
  }
  const b=priced(2,200);b.facts=[];assert.equal(text(run([a,b]),'economic.nominal'),'');
  b.facts=[{...priced(2,200).facts[0],sources:[{id:999,title:'Unrelated',url:'https://example.org/different'}]}];assert.equal(text(run([a,b]),'economic.nominal'),'');
});
test('multiple hardware configurations and scoped prices follow the selected variant only',()=>{
  const a=priced(1,100),b=priced(2,200,{context:'base',model_variant:'Base'});
  b.configurations=[{id:20,variant_name:'Base',specifications:[]},{id:21,variant_name:'Espansa',specifications:[]}];
  assert.equal(text(run([a,b]),'economic.nominal'),'');
  assert.match(text(run([a,b],{2:20}),'economic.nominal'),/200 USD/);
  assert.equal(text(run([a,b],{2:21}),'economic.nominal'),'');
});
test('equal prices in repeated offers do not duplicate observations; conflicting prices for one model are not cherry-picked',()=>{
  const a=priced(1,100),b=priced(2,200);a.releases.push({...a.releases[0],id:33});
  assert.equal(run([a,b]).observations.filter(o=>o.category==='economic').length,1);
  a.releases.push({...a.releases[0],id:34,price:150});a.facts.push(priced(1,150).facts[0]);
  assert.equal(text(run([a,b]),'economic.nominal'),'');
});
test('invalid prices and bare amounts have no rank; null is never coerced to zero',()=>{
  for(const amount of [null,undefined,0,-1,'',true,Infinity,NaN,'1,000','£100']) {
    const b=priced(2,amount);assert.equal(text(run([priced(1,100),b]),'economic.nominal'),'');
  }
  assert.equal(finiteNumber(null),null);assert.equal(finiteNumber('1,024'),null);
  assert.equal(finiteNumber('1.024,5'),1024.5);assert.equal(finiteNumber('1,024.5'),1024.5);assert.equal(finiteNumber('1 024,5'),1024.5);
  assert.equal(finiteNumber('2,5'),2.5);
});
test('determinism, input permutation, duplicate IDs, stable rule metadata, bounded nonredundant output',()=>{
  const a=priced(1,100),b=priced(2,200),before=structuredClone([a,b]);
  assert.deepEqual(run([a,b]),run([b,a]));assert.deepEqual(run([a,b]),run([a,b]));assert.deepEqual([a,b],before);
  const r=run([a,b]);assert.equal(new Set(r.observations.map(o=>o.id)).size,r.observations.length);assert.equal(new Set(r.observations.map(o=>o.text)).size,r.observations.length);
  assert(r.observations.length<=8);assert.equal(run([a,b],{}, {limit:2}).observations.length,2);
  assert.equal(run([a,a]).observations.length,0);assert(COMPARISON_RULES.every(rule=>rule.id&&rule.category&&rule.requires.length&&Number.isFinite(rule.priority)));
});
test('empty, missing, unsourced and unknown values do not manufacture five observations',()=>{
  const empty=[{id:1,model_name:'A',configurations:[]},{id:2,model_name:'B',configurations:[]}];
  assert.equal(run(empty).observations.length,0);assert.equal(run([]).categories.length,0);
  assert.equal(run([machine(1)]).observations.length,0);assert.deepEqual(normalizeComparison(empty).map(c=>c.metrics.ram),[null,null]);
});
test('price nature and original European country scope remain distinct, including retired currencies',()=>{
  const a=priced(1,100,{currency:'ITL'}),b=priced(2,200,{currency:'ITL'});
  assert.match(text(run([a,b]),'economic.nominal'),/ITL/);
  b.releases[0].currency='ZZZ';b.facts[0].statement=b.facts[0].statement.replace('ITL','ZZZ');
  assert.equal(text(run([a,b]),'economic.nominal'),'');
  b.releases[0].currency='ITL';b.releases[0].price_type='listino di lancio';b.facts[0].statement=b.facts[0].statement.replace('ZZZ','ITL');
  assert.equal(text(run([a,b]),'economic.nominal'),'');
  const x=priced(3,100,{market:'Regno Unito',currency:'GBP'}),y=priced(4,200,{market:'Regno Unito',currency:'GBP'});
  for(const c of [x,y])Object.assign(c.releases[0],{market:'Europa',price_countries:['Regno Unito'],original_markets:['Regno Unito']});
  assert.match(text(run([x,y]),'economic.nominal'),/Regno Unito/);
  y.releases[0].price_countries=['Italia'];y.releases[0].original_markets=['Italia'];
  assert.equal(text(run([x,y]),'economic.nominal'),'');
});
test('different prices in one computer have no arbitrary minimum; source URLs cannot execute scripts',()=>{
  const a=priced(1,100),b=priced(2,200);
  a.releases[0].sources=[{...source,url:'javascript:alert(1)'}];
  const result=run([a,b]);assert(result.sources.every(s=>!s.url||s.url.startsWith('http')));
});
test('contradictory matching research cannot be bypassed by a launch label or a base variant',()=>{
  const a=priced(1,100),b=priced(2,200,{price_type:'launch',model_variant:'Base',context:'configurazione base'});
  b.configurations[0].variant_name='Base';
  b.facts.push({...b.facts[0],statement:b.facts[0].statement.replace('Prezzo di lancio con fonte','Prezzo stimato')});
  assert.equal(text(run([a,b],{2:20}),'economic.nominal'),'');
  b.facts=[{...b.facts[0],statement:b.facts[0].statement.replace('configurazione base','configurazione completa')}];
  assert.equal(text(run([a,b],{2:20}),'economic.nominal'),'');
});
test('numeric presentation does not turn small positive prices into zero, or unequal large integers into ties',()=>{
  assert.match(text(run([priced(1,0.001),priced(2,0.002)]),'economic.nominal'),/0,001 USD/);
  const r=run([priced(1,1000000000),priced(2,1000000001)]);
  assert.doesNotMatch(text(r,'economic.nominal'),/Prezzo uguale|rapporto 1:1/);
  assert.doesNotMatch(text(run([priced(1,1e-300),priced(2,1e10)]),'economic.nominal'),/∞|NaN|Infinity/);
});
test('documented zero RAM is distinct from missing RAM and cannot create an infinite ratio',()=>{
  const a=machine(1),b=machine(2);a.configurations[0].specifications=[spec('RAM','Capacità',0,'KiB')];
  const r=run([a,b]);assert.match(text(r,'technical.ram'),/minore è 0 KB/);assert.doesNotMatch(text(r,'technical.ram'),/∞|NaN|Infinity|volte/);
  a.configurations[0].specifications=[];assert.equal(text(run([a,b]),'technical.ram'),'');
});
test('a linked country price can match the same country within a broader European merged offer',()=>{
  const a=priced(1,100,{market:'Italia',currency:'ITL'}),b=priced(2,200,{market:'Italia',currency:'ITL'});
  Object.assign(a.releases[0],{market:'Europa',price_countries:['Italia','Francia'],original_markets:['Italia','Francia']});
  Object.assign(b.releases[0],{market:'Europa',price_countries:['Italia'],original_markets:['Italia']});
  assert.match(text(run([a,b]),'economic.nominal'),/ITL, Italia/);
});
test('a production/presentation date or an unrelated date citation does not date a nominal price',()=>{
  const a=priced(1,100),b=priced(2,200);
  for(const kind of ['documented_production','documented_presentation']) {
    b.releases[0].date_evidence={kind,source_ids:[1]};
    assert.match(text(run([a,b]),'economic.nominal'),/La data del prezzo non è accertata/);
  }
  b.releases[0].date_evidence={kind:'documented_launch',source_ids:[2]};
  b.releases[0].sources.push({id:2,title:'Only a date',url:'https://example.org/date'});
  b.releases[0].field_sources={price:[1],release_date:[2]};
  assert.match(text(run([a,b]),'economic.nominal'),/La data del prezzo non è accertata/);
});
test('unknown peripherals do not become explicitly excluded ones, and low-confidence notes cannot bless a numeric ranking',()=>{
  const a=priced(1,100),b=priced(2,200,{context:'solo unità base'});
  assert.equal(text(run([a,b]),'economic.nominal'),'');
  b.facts[0]=priced(2,200).facts[0];
  assert.match(text(run([a,b]),'economic.nominal'),/periferiche non precisate/);
  b.facts[0].statement+='; Affidabilità fonte: Bassa';
  assert.equal(text(run([a,b]),'economic.nominal'),'');
});
test('price note continuations preserve taxes; repeated structured labels cannot change the currency silently',()=>{
  const a=priced(1,100),b=priced(2,200,{notes:'Valore originale; IVA: esclusa'});
  assert.equal(text(run([a,b]),'economic.nominal'),'');
  b.facts[0]=priced(2,200).facts[0];b.facts[0].statement+='; Valuta: USD';
  assert.equal(text(run([a,b]),'economic.nominal'),'');
});
