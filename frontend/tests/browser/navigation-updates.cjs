/* Run against an isolated, seeded archive: creates and deletes its own fixtures. */
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const base = (process.env.HHE_BASE_URL || 'http://127.0.0.1:8080').replace(/\/$/,'');
assert(['localhost','127.0.0.1','[::1]'].includes(new URL(base).hostname),'Use an isolated local test server');
const name = 'HHE Live Navigation Fixture ' + Date.now();
(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
 const context = await browser.newContext({viewport:{width:1440,height:950}});
 const p = await context.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(e.message));
 let maker, computer; const fixtures=[];
 async function request(path,method='GET',data) {
  const r=await context.request.fetch(base+'/api'+path,{method,data});assert(r.ok(),await r.text());return r.status()===204?null:r.json();
 }
 try {
  maker=await request('/manufacturers','POST',{name,country:'Test only'});
  computer=await request('/computers','POST',{manufacturer_id:maker.id,model_name:name,description:'Original fixture description',configurations:[]});
  fixtures.push(computer);
  for(let i=0;i<15;i++) fixtures.push(await request('/computers','POST',{manufacturer_id:maker.id,model_name:name+' Card '+String(i).padStart(2,'0'),description:'Synthetic navigation fixture',configurations:[]}));
  await p.goto(base);
  const nav=p.getByRole('navigation',{name:'Navigazione principale'});
  await nav.getByRole('button',{name:'Catalogo',exact:true}).click();
  await p.getByPlaceholder('Cerca un sistema…',{exact:true}).fill(name);
  const cards=p.locator('.catalog-card:visible');
  await p.waitForFunction(n=>[...document.querySelectorAll('.catalog-card')].filter(e=>e.offsetParent!==null).length===n,fixtures.length);
  await cards.nth(12).waitFor();
  await cards.nth(12).scrollIntoViewIfNeeded();
  const y=await p.evaluate(()=>scrollY);assert(y>500);
  await cards.nth(12).getByRole('button',{name:'Dettagli',exact:true}).click();
  await p.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();
  assert.equal(await p.evaluate(()=>scrollY),0);
  await p.getByRole('button',{name:"Torna all'esplorazione"}).click();
  await cards.nth(12).waitFor();await p.waitForFunction(y=>Math.abs(scrollY-y)<3,y);
  assert.equal(await p.evaluate(()=>scrollY),y);
  // The actual browser Back button has the same behavior.
  await cards.nth(12).getByRole('button',{name:'Dettagli',exact:true}).click();
  await p.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();await p.goBack();
  await p.waitForFunction(y=>Math.abs(scrollY-y)<3,y);
  await p.goForward();await p.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();await p.goBack();
  await p.waitForFunction(y=>Math.abs(scrollY-y)<3,y);
  // A new section still starts at the top.
  await nav.getByRole('button',{name:'Timeline',exact:true}).click();
  assert.equal(await p.evaluate(()=>scrollY),0);
  await nav.getByRole('button',{name:'Catalogo',exact:true}).click();
  await p.getByPlaceholder('Cerca un sistema…',{exact:true}).fill(name);
  let card=p.locator('.catalog-card:visible').filter({has:p.getByRole('heading',{name,exact:true})});await card.waitFor();
  await card.getByRole('button',{name:'Dettagli',exact:true}).click();
  await p.getByRole('heading',{name,level:1,exact:true}).waitFor();
  // An external API edit updates an already-open detail in this browser.
  let draft=await request('/admin/computers/'+computer.id+'?readable=true');
  const {computerDraft,computerPayload}=await import('../../src/admin-data.js');
  draft=computerPayload(computerDraft(draft));
  await request('/computers/'+computer.id+'?readable=true','PUT',{...draft,description:'Changed outside this browser, no reload.'});
  await p.getByText('Changed outside this browser, no reload.',{exact:true}).filter({visible:true}).waitFor({timeout:15000});
  await p.getByRole('button',{name:"Torna all'esplorazione"}).click();
  await card.getByText('Changed outside this browser, no reload.',{exact:true}).waitFor();
  await card.locator('.manufacturer-link').click();
  await p.getByRole('heading',{name,level:1,exact:true}).waitFor();
  await cards.nth(12).scrollIntoViewIfNeeded();const manufacturerY=await p.evaluate(()=>scrollY);
  await cards.nth(12).getByRole('button',{name:'Dettagli',exact:true}).click();
  await p.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();
  await p.getByRole('button',{name:"Torna all'esplorazione"}).click();
  await p.waitForFunction(y=>Math.abs(scrollY-y)<3,manufacturerY);
  await request('/computers/'+computer.id+'?readable=true','PUT',{...draft,description:'Profile refreshed without scrolling.'});
  await p.getByText('Profile refreshed without scrolling.',{exact:true}).filter({visible:true}).waitFor({timeout:15000});
  assert.equal(await p.evaluate(()=>scrollY),manufacturerY);
  // Refreshes also reach an existing comparison and remove deleted selections.
  await nav.getByRole('button',{name:'Catalogo',exact:true}).click();
  await cards.nth(1).waitFor();
  await cards.filter({has:p.getByRole('heading',{name,exact:true})}).getByRole('button',{name:'+ Confronta',exact:true}).click();
  await cards.filter({has:p.getByRole('heading',{name:fixtures[1].model_name,exact:true})}).getByRole('button',{name:'+ Confronta',exact:true}).click();
  await nav.getByRole('button',{name:/Confronta/}).click();
  await p.getByRole('table').waitFor();
  await request('/computers/'+computer.id+'?readable=true','PUT',{...draft,model_name:name+' renamed'});
  await p.getByRole('table').getByText(name+' renamed',{exact:true}).waitFor({timeout:15000});
  await request('/computers/'+fixtures[1].id,'DELETE');fixtures.splice(1,1);
  await p.getByText('Aggiungi un altro sistema per visualizzare il confronto.',{exact:true}).waitFor({timeout:15000});
  // Mobile/dark list restoration uses the same mounted list and keeps filters.
  await p.setViewportSize({width:390,height:844});await p.emulateMedia({colorScheme:'dark'});
  await nav.getByRole('button',{name:'Catalogo',exact:true}).click();
  await p.waitForFunction(n=>[...document.querySelectorAll('.catalog-card')].filter(e=>e.offsetParent!==null).length===n,fixtures.length);
  await cards.nth(10).waitFor();
  await cards.nth(10).getByRole('button',{name:'Dettagli',exact:true}).scrollIntoViewIfNeeded();
  await cards.nth(10).getByRole('button',{name:'Dettagli',exact:true}).evaluate(button=>button.addEventListener('click',()=>window.hheTestClickY=scrollY,{once:true,capture:true}));
  await cards.nth(10).getByRole('button',{name:'Dettagli',exact:true}).click();
  const mobileY=await p.evaluate(()=>window.hheTestClickY);
  await p.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();await p.goBack();
  try { await p.waitForFunction(y=>Math.abs(scrollY-y)<3,mobileY); } catch(e) { console.error('Mobile scroll', {expected:mobileY,actual:await p.evaluate(()=>scrollY)}); throw e; }
  await p.setViewportSize({width:1440,height:950});
  // Administrative form remains mounted, and background changes never reset a draft.
  await nav.getByRole('button',{name:'Amministrazione',exact:true}).click();
  await p.getByLabel('Cerca calcolatori',{exact:true}).fill(name);
  await p.locator('.admin-records button').filter({hasText:name+' renamed'}).click();
  await p.getByLabel('Nome del modello',{exact:true}).waitFor();
  await request('/computers/'+computer.id+'?readable=true','PUT',{...draft,model_name:name+' renamed',description:'Pristine editor receives external changes.'});
  await p.waitForFunction(()=>document.querySelector('textarea')?.value==='Pristine editor receives external changes.');
  await p.getByRole('button',{name:'Nuovo calcolatore',exact:true}).click();
  const model=p.getByLabel('Nome del modello',{exact:true});await model.fill('Unsaved local draft');
  await request('/manufacturers/'+maker.id,'PUT',{name:name+' updated',country:'Test only'});
  await p.waitForFunction(value=>[...document.querySelectorAll('option')].some(o=>o.textContent===value),name+' updated');
  assert.equal(await model.inputValue(),'Unsaved local draft');
  // Optional native SQL edit tests the same revision path used by CLI imports.
  if(process.env.HHE_LIVE_TEST_DATABASE_URL) {
   const url=process.env.HHE_LIVE_TEST_DATABASE_URL;
   const database=new URL(url.replace('postgresql+psycopg:','postgresql:')).pathname.slice(1);
   assert(database==='hhe_usability_research_20261203' || database.endsWith('_test'),'SQL test requires a dedicated test database');
   execFileSync(process.env.HHE_PYTHON || 'python',['-c',`from sqlalchemy import create_engine,text; e=create_engine(${JSON.stringify(url)}); c=e.begin(); conn=c.__enter__(); conn.execute(text("UPDATE manufacturers SET name=:name WHERE id=:id"),{'name':${JSON.stringify(name+' SQL')},'id':${maker.id}}); c.__exit__(None,None,None)`]);
   await p.waitForFunction(value=>[...document.querySelectorAll('option')].some(o=>o.textContent===value),name+' SQL',{timeout:15000});
   assert.equal(await model.inputValue(),'Unsaved local draft');
  }
  assert.deepEqual(errors,[]);console.log('Browser: exact return position, browser Back, new-section top, live API/SQL edits, producer profile, comparison/deletion, mobile/dark, refreshed admin options and preserved draft.');
 } finally {
  for(const fixture of fixtures.reverse())await request('/computers/'+fixture.id,'DELETE');
  if(maker)await request('/manufacturers/'+maker.id,'DELETE');
  await browser.close();
 }
})().catch(e=>{console.error(e);process.exit(1)});
