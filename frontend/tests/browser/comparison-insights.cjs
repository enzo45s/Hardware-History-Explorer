/* The real app/compare UI with synthetic intercepted API responses. No DB writes. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const base = process.env.HHE_BASE_URL || 'http://127.0.0.1:4173/';
assert(['localhost','127.0.0.1','[::1]'].includes(new URL(base).hostname));
const origin = new URL(base).origin;
const output = process.env.HHE_COMPARISON_ARTIFACTS || path.resolve('test-results/comparison-insights');
const source = {id: 1, title: 'Documento sintetico del test', url: 'https://example.org/hhe-fixture'};
const spec = (component,property,value,unit) => ({component_type:component,property_name:property,numeric_value:typeof value==='number'?value:null,text_value:typeof value==='number'?null:value,unit,sources:[source]});
function fixture(id) {
 const model_name='Museo test '+String.fromCharCode(64+id),price=id*100,currency=id===3?'GBP':'USD';
 return {id,model_name,manufacturer:id<4?'Marca Uno':'Marca Due',manufacturer_id:id<4?10:11,categories:['Personal computer'],year:1980+id,first_release:String(1980+id),images:[],image_url:null,
  configurations:[{id:id*10,variant_name:'Base',specifications:[spec('RAM','Capacità',id*64,'KiB'),spec('CPU','Frequenza',id,'MHz'),spec('CPU','Modello',id===1?'Intel 8086':'Zilog Z80'),spec('Sistema operativo','Nome','CP/M 2.2'),spec('CPU','Architettura',id===1?16:8,'bit')]}],
  releases:[{id,market:'Stati Uniti',release_date:String(1980+id),price,currency,price_type:'prezzo riportato',sources:[source]}],
  facts:[{id,type:'Contesto del prezzo',sources:[source],statement:`ID: ${id}; Prezzo al lancio: ${price}; Valuta: ${currency}; Mercato / Paese: Stati Uniti; Configurazione cui si riferisce: configurazione base; Stato ricerca: Prezzo di lancio con fonte`}],sources:[source]};
}
(async()=>{
 fs.mkdirSync(output,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
 const context=await browser.newContext({viewport:{width:1440,height:1000}}),page=await context.newPage();
 const models=Array.from({length:5},(_,i)=>fixture(i+1)),requests=[],errors=[],writes=[],external=[];
 let revision=0,empty=false;
 const current = id => empty ? {...models.find(c=>c.id===id),manufacturer:'',manufacturer_id:null,categories:[],releases:[],facts:[],sources:[],configurations:[]} : models.find(c=>c.id===id);
 page.on('pageerror',e=>errors.push(e.message));
 await context.route('**/*',async route=>{
  const request=route.request(),url=new URL(request.url());
  if(url.origin!==origin) {external.push(url.href);return route.abort();}
  if(!url.pathname.startsWith('/api/'))return route.continue();
  requests.push(url.pathname+url.search);
  if(request.method()!=='GET'){writes.push(url.pathname);return route.abort();}
  let body;
  if(url.pathname==='/api/catalog/revision')body={revision:'test:'+revision};
  else if(url.pathname==='/api/meta')body={manufacturers:[{id:10,name:'Marca Uno'},{id:11,name:'Marca Due'}],categories:[],markets:[]};
  else if(url.pathname==='/api/home')body={summary:{systems:5,manufacturers:2},spotlight:null,featured:[]};
  else if(url.pathname==='/api/computers')body={items:models,total:models.length};
  else if(url.pathname==='/api/computers/suggestions') {
   const excluded=url.searchParams.getAll('exclude_ids'),term=(url.searchParams.get('q')||'').toLowerCase();
   body={items:models.filter(c=>c.model_name.toLowerCase().includes(term)&&!excluded.includes(String(c.id))),has_more:false};
  } else if(url.pathname==='/api/compare')body=url.searchParams.get('ids').split(',').map(id=>current(Number(id)));
  else if(/^\/api\/computers\/\d+$/.test(url.pathname))body=current(Number(url.pathname.split('/').at(-1)));
  else throw Error('Unexpected API request: '+url.pathname);
  await route.fulfill({contentType:'application/json',body:JSON.stringify(body)});
 });
 try {
  await page.goto(base);await page.getByRole('navigation',{name:'Navigazione principale'}).getByRole('button',{name:/Confronta/}).click();
  const region=page.getByRole('region',{name:'Considerazioni comparative'});
  assert.equal(await region.count(),0);
  async function add(id) {
   const name=models.find(c=>c.id===id).model_name;
   await page.getByRole('combobox',{name:'Cerca un sistema da aggiungere'}).fill(name);
   await page.getByRole('option').filter({hasText:name}).click();
  }
  await add(1);assert.equal(await region.count(),0);
  await add(2);await region.waitFor();
  await region.getByRole('heading',{name:'Evoluzione storica',exact:true}).waitFor();
  await region.getByRole('heading',{name:'Differenze tecniche',exact:true}).waitFor();
  await region.getByRole('heading',{name:'Confronto economico',exact:true}).waitFor();
  assert.match(await region.innerText(),/64 KB.*2 volte/s);assert.match(await region.innerText(),/100% del prezzo minimo/);
  const cpu=region.locator('[data-rule-id="technical.cpu"]');
  assert.match(await cpu.locator('li').nth(0).innerText(),/Intel 8086; famiglia x86; architettura a 16 bit/);
  assert.match(await cpu.locator('li').nth(1).innerText(),/Zilog Z80; famiglia Z80; architettura a 8 bit/);
  assert.match(await cpu.locator('.comparison-insight-note').last().innerText(),/bus esterno.*non stabilisce da solo la velocità/s);
  const labels=await page.locator('.comparison tbody th').allTextContents();
  assert.equal(labels.indexOf('CPU · Architettura'),labels.indexOf('CPU · Frequenza')+1);
  // Every per-system summary is a real list, with notes outside its items.
  for(const id of ['technical.ram','technical.cpu','history.chronology','economic.nominal']) {
   const summary=region.locator(`[data-rule-id="${id}"]`);
   assert.equal(await summary.locator('h4').count(),1);
   assert.equal(await summary.locator('.comparison-insight-systems > li').count(),2,id);
   assert.equal(await summary.locator('.comparison-insight-systems > li > strong').count(),2,id);
   assert.equal(await summary.locator('li .comparison-insight-note').count(),0);
  }
  // Table first, considerations beneath it; unchanged table row behavior.
  assert(await page.getByRole('table').evaluate((table)=>table.compareDocumentPosition(document.querySelector('.comparison-insights'))&Node.DOCUMENT_POSITION_FOLLOWING));
  // The detail and the comparison share the same ordering, without changing
  // catalog values. Open a detail through the normal catalog navigation.
  const nav=page.getByRole('navigation',{name:'Navigazione principale'});
  await nav.getByRole('button',{name:'Catalogo',exact:true}).click();
  await page.locator('.catalog-card').filter({has:page.getByRole('heading',{name:models[0].model_name,exact:true})}).getByRole('button',{name:'Dettagli',exact:true}).click();
  const detail=page.getByRole('region',{name:'Configurazione · Base',exact:true});
  await detail.waitFor();
  const detailLabels=await detail.locator('tbody tr td:first-child').allTextContents();
  assert.equal(detailLabels.indexOf('CPU · Architettura'),detailLabels.indexOf('CPU · Frequenza')+1);
  await page.getByRole('button',{name:"Torna all'esplorazione"}).click();
  await nav.getByRole('button',{name:/Confronta/}).click();
  await region.waitFor();
  const before=await region.innerText();
  for(const mode of ['Tema: Chiaro','Tema: Fosfori verdi']) {
   await page.getByRole('button',{name:mode,exact:true}).click();
   for(const width of [320,390,768,1440]) {
    await page.setViewportSize({width,height:1000});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.equal(await region.innerText(),before);
    await region.scrollIntoViewIfNeeded();
    if(width===390||width===1440)await page.screenshot({path:path.join(output,mode.endsWith('verdi')?'dark-'+width+'.png':'light-'+width+'.png'),fullPage:true});
   }
  }
  // A normal catalog revision refresh supplies the existing table payload, not a new insights endpoint.
  models[1].configurations.push({id:21,variant_name:'Espansa',specifications:[spec('RAM','Capacità',512,'KiB'),spec('CPU','Frequenza',2,'MHz'),spec('CPU','Modello','Intel 80386'),spec('Sistema operativo','Nome','CP/M 2.2'),spec('CPU','Architettura',32,'bit')]});
  revision++;await page.getByRole('combobox',{name:'Configurazione di Museo test B'}).waitFor({timeout:15000});
  assert.equal(await region.locator('[data-rule-id="technical.ram"]').count(),0);
  const compareRequests=requests.filter(u=>u.startsWith('/api/compare')).length;
  await page.getByRole('combobox',{name:'Configurazione di Museo test B'}).selectOption('20');
  await page.waitForFunction(()=>document.querySelector('.comparison-insights')?.textContent.includes('128 KB'));
  assert.match(await region.innerText(),/100% del prezzo minimo/);
  await page.getByRole('combobox',{name:'Configurazione di Museo test B'}).selectOption('21');
  await page.waitForFunction(()=>document.querySelector('.comparison-insights')?.textContent.includes('8 volte'));
  assert.match(await cpu.locator('li').nth(1).innerText(),/Intel 80386; famiglia x86; architettura a 32 bit/);
  assert.match(await region.innerText(),/confronto numerico è omesso/);
  assert.equal(requests.filter(u=>u.startsWith('/api/compare')).length,compareRequests,'Selecting configurations computes observations locally.');
  await page.getByRole('combobox',{name:'Configurazione di Museo test B'}).selectOption('20');
  await add(3);await page.waitForFunction(()=>document.querySelector('.comparison-insights')?.textContent.includes('2 sistemi con dati confrontabili su 3'));
  assert.match(await region.innerText(),/GBP ≈/);
  assert.match(await region.innerText(),/cambi storici medi annuali/);
  await add(4);await add(5);
  await page.getByRole('columnheader',{name:/Museo test E/}).waitFor();
  assert(await page.getByRole('combobox',{name:'Cerca un sistema da aggiungere'}).isDisabled());
  assert(await region.locator('.comparison-insight').count()<=12,'At most twelve observations; system bullets are not observations.');
  for(const id of [3,4,5])await page.getByRole('button',{name:'Rimuovi '+models[id-1].model_name+' dal confronto',exact:true}).click();
  await page.waitForFunction(()=>document.querySelectorAll('.comparison thead th').length===3);
  empty=true;revision++;
  await region.getByText('I dati documentati non sono sufficienti per formulare considerazioni comparative attendibili.',{exact:true}).waitFor({timeout:15000});
  assert.equal(await region.getByRole('heading',{level:3}).count(),0);
  await page.getByRole('button',{name:'Rimuovi Museo test B dal confronto',exact:true}).click();
  assert.equal(await region.count(),0);
  await page.getByRole('button',{name:'Rimuovi Museo test A dal confronto',exact:true}).click();
  // Regression over the real, read-only catalog payload that motivated the richer rules.
  models.splice(0,models.length,...JSON.parse(fs.readFileSync(path.resolve('tests/fixtures/comparison-real-catalog.json'),'utf8')));
  empty=false;revision++;
  for(const id of [68,289,241])await add(id);
  await page.waitForFunction(()=>document.querySelector('.comparison-insights')?.textContent.includes('78,69%'));
  const richer=await region.innerText();
  for(const value of ['Memoria RAM','ARM','Motorola 68000','Grafica e schermo','Audio','Archiviazione','Collegamenti','Kickstart','649 GBP','1063,19 USD','799 USD','1,6382'])assert(richer.includes(value),value);
  assert(await region.locator('.comparison-insights-technical .comparison-insight').count()>=6);
  const memory=region.locator('[data-rule-id="technical.context.ram"]');
  assert.equal(await memory.locator('.comparison-insight-systems > li').count(),3);
  assert.deepEqual(await memory.locator('li > strong').allTextContents(),['«Amiga 500»','«BBC A3000»','«ST»']);
  assert.match(await memory.locator('.comparison-insight-note').innerText(),/Le configurazioni di riferimento/);
  for(const id of ['technical.cpu','technical.context.video','economic.reported','economic.historical','history.catalog-years']) {
   const summary=region.locator(`[data-rule-id="${id}"]`);
   assert.equal(await summary.locator('.comparison-insight-systems > li').count(),3,id);
  }
  await page.setViewportSize({width:1440,height:1000});
  const yearsBox=await region.locator('[data-rule-id="history.catalog-years"]').boundingBox();
  const makersBox=await region.locator('[data-rule-id="history.manufacturers"]').boundingBox();
  assert(makersBox.x>yearsBox.x,'Manufacturers appear to the right of catalog years.');
  assert(Math.abs(makersBox.y-yearsBox.y)<2,'Catalog years and manufacturers share a row.');
  await page.setViewportSize({width:390,height:1000});
  const mobileYears=await region.locator('[data-rule-id="history.catalog-years"]').boundingBox();
  const mobileMakers=await region.locator('[data-rule-id="history.manufacturers"]').boundingBox();
  assert(mobileMakers.y>=mobileYears.y+mobileYears.height,'History summaries stack on mobile.');
  for(const mode of ['Tema: Chiaro','Tema: Fosfori verdi']) {
   await page.getByRole('button',{name:mode,exact:true}).click();
   for(const width of [320,390,768,1440]) {
    await page.setViewportSize({width,height:1000});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.equal(await region.innerText(),richer);
    await region.scrollIntoViewIfNeeded();
    if(width===390||width===1440)await page.screenshot({path:path.join(output,'real-'+(mode.endsWith('verdi')?'dark-':'light-')+width+'.png'),fullPage:true});
   }
  }
  assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
  assert(!requests.some(u=>/assistant|openai|insights/.test(u)));
  assert(!external.some(u=>/openai|anthropic|generativelanguage/.test(u)));
  console.log('PASS comparative insights: per-system bullet lists and separate notes across history, technical and economic summaries; synthetic 2–5 systems and real BBC A3000/Amiga 500/Atari ST payloads, historical FX, variants, live updates, empty state, unchanged limit/table, sources and both themes at 320/390/768/1440px; no writes, AI or new insight requests.');
  fs.writeFileSync(path.join(output,'requests.json'),JSON.stringify({requests,externalRequestsBlocked:external,writes,errors},null,2));
 } catch(e) {await page.screenshot({path:path.join(output,'failure.png'),fullPage:true}).catch(()=>{});throw e;}
 finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
