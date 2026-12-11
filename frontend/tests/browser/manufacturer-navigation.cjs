/* Real app with read-only intercepted data: manufacturer Back/Forward and scroll. */
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const base=process.env.HHE_BASE_URL||'http://127.0.0.1:4173/';
assert(['localhost','127.0.0.1','[::1]'].includes(new URL(base).hostname));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
 const page=await browser.newPage({viewport:{width:1440,height:950}}),origin=new URL(base).origin;
 const makers=Array.from({length:42},(_,i)=>({id:i+1,name:'Navigator '+String(i+1).padStart(2,'0'),country:'Testland',computer_count:60-i,description:'Profilo sintetico per verificare la navigazione.',sources:[]}));
 const requests=[],errors=[],writes=[];let revision=0;
 function computer(maker,i=0){return {id:maker.id*100+i,model_name:maker.name+' system '+i,manufacturer:maker.name,manufacturer_id:maker.id,description:'Scheda sintetica di navigazione.',categories:['Personal computer'],images:[],configurations:[],releases:[],facts:[],sources:[],year:1985,first_release:'1985'};}
 page.on('pageerror',e=>errors.push(e.message));
 await page.route('**/*',async route=>{
  const r=route.request(),u=new URL(r.url());if(u.origin!==origin)return route.abort();
  if(!u.pathname.startsWith('/api/'))return route.continue();
  requests.push(u.pathname);
  if(r.method()!=='GET'){writes.push(u.pathname);return route.abort();}
  let body;
  if(u.pathname==='/api/catalog/revision')body={revision:'navigation:'+revision};
  else if(u.pathname==='/api/meta')body={manufacturers:makers,categories:[],markets:[]};
  else if(u.pathname==='/api/home')body={summary:{systems:500,manufacturers:makers.length},spotlight:null,featured:[]};
  else if(u.pathname==='/api/manufacturers')body=makers;
  else if(u.pathname==='/api/sources')body=[];
  else if(/^\/api\/manufacturers\/\d+\/profile$/.test(u.pathname)){
   const id=Number(u.pathname.split('/')[3]);body={...makers.find(m=>m.id===id),catalog_year_range:[1980,1990]};
   await new Promise(resolve=>setTimeout(resolve,150));
  }else if(u.pathname==='/api/computers'){
   const maker=makers.find(m=>m.id===Number(u.searchParams.get('manufacturer_id')));
   const items=maker?Array.from({length:12},(_,i)=>computer(maker,i)):makers.map(m=>computer(m));
   body={items,total:items.length};
  }else if(/^\/api\/computers\/\d+$/.test(u.pathname)){
   const id=Number(u.pathname.split('/').at(-1)),maker=makers.find(m=>m.id===Math.floor(id/100));body=computer(maker,id%100);
  }else throw Error('Unexpected request: '+u.pathname);
  await route.fulfill({contentType:'application/json',body:JSON.stringify(body)});
 });
 try{
  await page.goto(base);const nav=page.getByRole('navigation',{name:'Navigazione principale'});
  await nav.getByRole('button',{name:'Esplora produttori',exact:true}).click();
  await page.getByRole('textbox',{name:'Cerca un produttore',exact:true}).fill('Navigator');
  await page.getByRole('combobox',{name:'Paese del produttore'}).selectOption('Testland');
  await page.getByRole('combobox',{name:'Ordina produttori'}).selectOption('count');
  const cards=page.locator('.manufacturer-card');await cards.nth(25).waitFor();
  async function open(index){
   const button=cards.nth(index).getByRole('button',{name:/Esplora Navigator/});
   const name=await cards.nth(index).getByRole('heading').innerText();
   await button.scrollIntoViewIfNeeded();
   await button.evaluate(b=>b.addEventListener('click',()=>window.navigationClickY=scrollY,{capture:true,once:true}));
   await button.click();const y=await page.evaluate(()=>window.navigationClickY);assert(y>500);
   await page.getByRole('heading',{name,level:1,exact:true}).waitFor();assert.equal(await page.evaluate(()=>scrollY),0);
   return {name,y};
  }
  async function restored(y){
   await cards.nth(25).waitFor();await page.waitForFunction(y=>Math.abs(scrollY-y)<3,y);
   assert.equal(await page.getByRole('textbox',{name:'Cerca un produttore',exact:true}).inputValue(),'Navigator');
   assert.equal(await page.getByRole('combobox',{name:'Paese del produttore'}).inputValue(),'Testland');
   assert.equal(await page.getByRole('combobox',{name:'Ordina produttori'}).inputValue(),'count');
  }
  let position=await open(25);
  await page.getByRole('button',{name:'Tutti i produttori',exact:true}).click();await restored(position.y);
  position=await open(25);await page.goBack();await restored(position.y);
  await page.goForward();await page.getByRole('heading',{name:position.name,level:1,exact:true}).waitFor();assert.equal(await page.evaluate(()=>scrollY),0);
  // A system detail nested in the profile has its own independent list position.
  const systems=page.locator('.catalog-card');const detailButton=systems.nth(8).getByRole('button',{name:'Dettagli',exact:true});
  await detailButton.scrollIntoViewIfNeeded();await detailButton.evaluate(b=>b.addEventListener('click',()=>window.systemClickY=scrollY,{capture:true,once:true}));
  await detailButton.click();const systemY=await page.evaluate(()=>window.systemClickY);
  await page.getByRole('button',{name:"Torna all'esplorazione"}).waitFor();
  await page.getByRole('button',{name:position.name,exact:true}).click();
  await systems.nth(8).waitFor();await page.waitForFunction(y=>Math.abs(scrollY-y)<3,systemY);
  await page.getByRole('button',{name:'Tutti i produttori',exact:true}).click();await restored(position.y);
  // Background metadata refresh does not reset a restored list.
  revision++;await page.waitForTimeout(3000);assert(Math.abs(await page.evaluate(()=>scrollY)-position.y)<3);
  await page.setViewportSize({width:390,height:844});
  await page.getByRole('button',{name:'Tema: Fosfori verdi',exact:true}).click();
  position=await open(25);await page.goBack();await restored(position.y);
  // Choosing a section explicitly starts at the top, rather than acting as Back.
  await open(25);await nav.getByRole('button',{name:'Esplora produttori',exact:true}).click();await cards.first().waitFor();assert.equal(await page.evaluate(()=>scrollY),0);
  await nav.getByRole('button',{name:'Amministrazione',exact:true}).click();
  await page.getByRole('button',{name:'Produttori',exact:true}).click();
  await page.getByRole('button',{name:'Nuovo produttore',exact:true}).waitFor();
  assert.equal(await page.getByRole('heading',{name:'Stato dei profili',exact:true}).count(),0);
  assert.equal(await page.getByRole('button',{name:'Scarica resoconto produttori',exact:true}).count(),0);
  assert(!requests.some(p=>p.endsWith('/manufacturers/report')));assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
  console.log('PASS manufacturer navigation: filters and scroll preserved on button/Back/Forward, nested system details, live refresh, mobile/dark; explicit section navigation starts at top; profile report absent; no writes.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
