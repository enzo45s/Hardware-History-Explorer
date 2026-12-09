import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { comparisonInsights as run, normalizeComparison } from '../src/comparison-insights.js';
import { historicalUsd } from '../src/historical-exchange.js';
import exchange from '../src/historical-exchange-data.js';
const trio = JSON.parse(fs.readFileSync(new URL('./fixtures/comparison-real-catalog.json',import.meta.url)));
const source = {id: 1,title:'Fonte tecnica',url:'https://example.org/source'};
const spec = (component,property,value,unit) => ({component_type:component,property_name:property,numeric_value:typeof value==='number'?value:null,text_value:typeof value==='string'?value:null,unit,sources:[]});
const machine = (id,price=100,currency='USD',year=1987) => ({id,model_name:'Sistema '+id,manufacturer:'Marca',categories:['Home computer'],
 configurations:[{id:id*10,variant_name:'Scheda tecnica',specifications:[spec('CPU','Modello','Motorola MC68000'),spec('RAM','Capacità',512,'KiB')]}],
 releases:[{price,currency,release_date:String(year),date_scope:'reference',date_evidence:{kind:'reference'},market:'USA',price_type:'prezzo riportato',sources:[source]}]});
const text=(r,id)=>r.observations.find(o=>o.ruleId===id)?.text||'';

test('regression: BBC A3000, Amiga 500 and Atari ST use real catalog shapes, hidden citations and alternatives',()=>{
 const before=structuredClone(trio),old=globalThis.fetch;globalThis.fetch=()=>assert.fail('No network is allowed at runtime');
 try {
  const r=run(trio);
  assert(r.categories.some(c=>c.id==='technical'));
  for(const key of ['ram','video','audio','storage','ports','rom'])assert(text(r,'technical.context.'+key),key);
  assert.match(text(r,'technical.cpu'),/ARM.*Modelli CPU|Modelli CPU.*ARM/s);assert.match(text(r,'technical.cpu'),/Motorola 68000/);
  assert.match(text(r,'technical.context.ram'),/512 KB \(esp\. 1 MB\).*configurazione di riferimento: 1 MB/s);
  assert.match(text(r,'technical.clock'),/7\.09379 MHz|7,09379 MHz/);
  assert.match(text(r,'history.catalog-years'),/1987.*1989.*1985.*4 anni/);
  assert.match(text(r,'economic.reported'),/595 USD.*649 GBP ≈ 1063,19 USD.*799 USD/s);
  assert.match(text(r,'economic.historical'),/78,69%.*1,79:1.*inflazione.*1,6382.*1989/s);
  assert.match(text(r,'economic.reported'),/monitor/);
  assert(r.sources.some(s=>s.url==='https://fred.stlouisfed.org/series/AEXUSUK'));
  assert(r.observations.length>=10&&r.observations.length<=12);
  assert.deepEqual(run([...trio].reverse()),r);assert.deepEqual(trio,before);
 } finally {globalThis.fetch=old;}
});
test('every catalog record can expose useful technical data without a public field citation; disputed data stay excluded',()=>{
 const a=machine(1),b=machine(2);b.configurations[0].specifications[1].numeric_value=1024;
 let r=run([a,b]);assert.match(text(r,'technical.ram'),/1 MB.*512 KB.*2 volte/);assert.doesNotMatch(JSON.stringify(r),/storicamente verificat/);
 b.configurations[0].specifications[1].verification_status='disputed';
 r=run([a,b]);assert.equal(text(r,'technical.ram'),'');assert.doesNotMatch(text(r,'technical.context.ram'),/1 MB/);
});
test('alternative clock strings and partial specifications are shown without arbitrary min/max or invented values',()=>{
 const a=machine(1),b=machine(2);
 a.configurations[0].specifications=[spec('CPU','Frequenza','7.09 MHz / 7.16 MHz'),spec('Video','Grafica','320 × 200 a 32 colori')];
 b.configurations[0].specifications=[spec('CPU','Frequenza',8,'MHz'),spec('Audio','Chip audio','YM2149')];
 const r=run([a,b]);assert.equal(text(r,'technical.clock'),'');assert.match(text(r,'technical.context.clock'),/7\.09 MHz \/ 7\.16 MHz.*8 MHz/);
 assert.match(text(r,'technical.context.video'),/32 colori.*1 sistema/);assert.match(text(r,'technical.context.audio'),/YM2149/);
 assert.doesNotMatch(JSON.stringify(r),/più potente|più veloce|compatibile/);
});
test('variants, RAM reference, maximum and expansion remain explicitly scoped and update with selection',()=>{
 const a=machine(1),b=machine(2);
 b.configurations=[{id:20,variant_name:'Base',specifications:[spec('RAM','Capacità','16–64 KB')]},{id:21,variant_name:'Espansa',specifications:[{...spec('RAM','Capacità',128,'KiB'),resolution_state:'reference'},spec('RAM','Capacità massima',512,'KiB')]}];
 assert.match(text(run([a,b]),'technical.context.ram'),/Base.*16–64 KB.*Espansa.*riferimento.*massima/is);
 const chosen=text(run([a,b],{2:21}),'technical.context.ram');assert.doesNotMatch(chosen,/16–64 KB/);assert.match(chosen,/riferimento: 128 KB/);
 assert.equal(text(run([a,b],{2:21}),'technical.ram'),'');
});
test('catalog reference dates are visible but never reclassified as documented launch dates',()=>{
 const r=run([machine(1,100,'USD',1985),machine(2,200,'USD',1989)]);
 assert.equal(text(r,'history.chronology'),'');assert.match(text(r,'history.catalog-years'),/1985 \(riferimento del modello\).*1989.*4 anni/s);
 assert.match(text(r,'economic.historical'),/100%.*inflazione/s);
 const a=machine(1);a.releases.push({...a.releases[0],release_date:'1991'});
 assert.equal(normalizeComparison([a])[0].catalogYear,null);
});
test('nominal cross-currency comparison uses the documented year, not today or the same face-value number',()=>{
 const a=machine(1,649,'GBP',1989),b=machine(2,595,'USD',1987);
 const r=run([a,b]);assert.match(text(r,'economic.historical'),/468,19 USD, 78,69%/);assert.match(text(r,'economic.historical'),/anno di riferimento del modello/);
 assert.doesNotMatch(text(r,'economic.historical'),/1987, anno di riferimento del modello/); // USD is not converted.
 assert.equal(historicalUsd(649,'GBP',1989).amount,649*1.6382);
 assert.equal(historicalUsd(239,'JPY',1985).amount,239/238.4673);
});
test('unknown rates and missing years retain original prices and never substitute a current or neighboring rate',()=>{
 const a=machine(1,100,'GBP',1960),b=machine(2,200,'USD',1987);
 let r=run([a,b]);assert.equal(text(r,'economic.historical'),'');assert.match(text(r,'economic.reported'),/100 GBP.*200 USD/s);assert.match(text(r,'economic.limits'),/cambio storico/);
 a.releases[0].release_date=null;r=run([a,b]);assert.equal(text(r,'economic.historical'),'');
 for(const [currency,year] of [['GBP',1970],['EUR',1989],['XYZ',1987],['GBP',2026],['GBP',null]])assert.equal(historicalUsd(100,currency,year),null);
 for(const amount of [0,-1,NaN,Infinity,'100',null])assert.equal(historicalUsd(amount,'GBP',1989),null);
});
test('unconvertible third currency is not included in the economic extrema or percentage',()=>{
 const a=machine(1,100),b=machine(2,200),c=machine(3,10,'EUR',1980);
 const r=run([a,b,c]);assert.match(text(r,'economic.historical'),/2 sistemi.*3 selezionati.*100%/);assert.doesNotMatch(text(r,'economic.historical'),/Sistema 3|Cambi usati/);
 assert.match(text(r,'economic.reported'),/10 EUR/);
});
test('estimates, low confidence, conflicting offers and unscoped selected variants are not turned into numerical rankings',()=>{
 const a=machine(1),b=machine(2,200);
 b.releases[0].price_type='prezzo stimato';assert.equal(text(run([a,b]),'economic.historical'),'');
 b.releases[0].price_type='prezzo riportato';b.releases.push({...b.releases[0],price:300});
 assert.equal(text(run([a,b]),'economic.historical'),'');assert.match(text(run([a,b]),'economic.reported'),/200 USD.*300 USD/);
 b.releases.pop();b.configurations.push({id:21,variant_name:'Espansa',specifications:[]});
 assert.equal(text(run([a,b],{2:21}),'economic.historical'),'');assert.match(text(run([a,b],{2:21}),'economic.reported'),/non collegato/);
 b.configurations.pop();b.facts=[{type:'Contesto del prezzo',sources:[source],statement:'Prezzo al lancio: 200; Valuta: USD; Affidabilità fonte: Bassa'}];
 assert.equal(text(run([a,b]),'economic.historical'),'');
});
test('same currency works before FX coverage and warns about differing offers without hiding their amounts',()=>{
 const a=machine(1,100,'ITL',1960),b=machine(2,200,'ITL',1965);
 const r=run([a,b]);assert.match(text(r,'economic.historical'),/100 ITL.*200 ITL.*100%.*dotazioni possono differire/s);assert.equal(text(r,'economic.limits'),'');
});
test('all offline exchange series contain positive finite observations, clear quotation directions and reference URLs',()=>{
 assert.equal(Object.keys(exchange.series).length,14);
 for(const s of Object.values(exchange.series)) {
  assert.match(s.source.url,/^https:\/\/fred.stlouisfed.org\/series\//);assert.match(s.csv_sha256,/^[a-f0-9]{64}$/);
  assert(['usd_per_unit','units_per_usd'].includes(s.direction));
  for(const [year,rate] of Object.entries(s.rates)){assert(Number(year)>=1971&&Number(year)<=2025);assert(Number.isFinite(rate)&&rate>0);}
 }
 assert.equal(exchange.series.GBP.rates[1989],1.6382);
 assert.equal(exchange.series.DEM.frequency,'mean_of_12_months');
 assert.equal(historicalUsd(100,'USD',null).amount,100);
});
test('rich summaries stay deterministic, bounded, safe with small clocks, and free from duplicate topics',()=>{
 const a=machine(1),b=machine(2);
 a.configurations[0].specifications.push(spec('CPU','Frequenza',0.001,'Hz'));
 b.configurations[0].specifications.push(spec('CPU','Frequenza',0.002,'Hz'));
 const r=run([a,b]);assert.match(text(r,'technical.clock'),/0,001 Hz/);assert(r.observations.length<=12);
 assert.equal(new Set(r.observations.map(o=>o.topic)).size,r.observations.length);
 assert.deepEqual(r,run([b,a]));assert.equal(run([a,b],{},{limit:3}).observations.length,3);
});
