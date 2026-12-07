/** Pure, offline rules over the existing /compare payload. Never parse rendered cells. */
import { displayConfigurations, displaySpecification, displayConfigurationName } from './catalog-display.js';
import { selectedConfiguration } from './comparison-specs.js';
import { memorySpecifications, memoryText } from './ram-display.js';

export const CATEGORIES = [
  { id: 'history', title: 'Evoluzione storica' },
  { id: 'technical', title: 'Differenze tecniche' },
  { id: 'economic', title: 'Confronto economico' }
];
const clean = value => typeof value === 'string' ? value.trim().replace(/\s+/g, ' ') : '';
const key = value => clean(value).normalize('NFKC').toLocaleLowerCase('it');
const order = (a, b) => String(a).localeCompare(String(b), 'it', { numeric: true });
const fmt = value => new Intl.NumberFormat('it-IT', Math.abs(value) > 0 && Math.abs(value) < 0.01
  ? { maximumSignificantDigits: 4, notation: Math.abs(value) < 1e-6 ? 'scientific' : 'standard' }
  : { maximumFractionDigits: 2 }).format(value);
const near = (a, b) => a === b || (!Number.isSafeInteger(a) || !Number.isSafeInteger(b))
  && Math.abs(a-b) <= Math.min(1e-9, Math.max(Math.abs(a),Math.abs(b)) * Number.EPSILON * 4);
const unique = values => [...new Set(values)];
const joined = values => values.length <= 1 ? values[0] || '' : values.slice(0, -1).join(', ') + ' e ' + values.at(-1);
const blocked = value => /^(?:conflicting|conflict|ambiguous|unknown|rejected)$/.test(value || '');
const reference = value => /riferimento|reference|predefinita/.test(key(value));
function sources(values = []) {
  const map = new Map();
  for (const s of (Array.isArray(values) ? values : [])) {
    if (!s || !clean(s.title)) continue;
    let url = null;
    try { const u = new URL(s.url); if (['http:', 'https:'].includes(u.protocol) && !u.username && !u.password) url = u.href; } catch { /* Bibliographic references need not have an URL. */ }
    const id = JSON.stringify([url, s.title]);
    map.set(id, { title: clean(s.title), url });
  }
  return [...map.values()].sort((a, b) => order(a.title, b.title) || order(a.url, b.url));
}

/** No coercion of null/boolean, ranges, exponents, currencies or ambiguous 1,024. */
export function finiteNumber(value) {
  if (typeof value === 'number') return Number.isFinite(value) && Math.abs(value) <= Number.MAX_SAFE_INTEGER ? value : null;
  if (typeof value !== 'string') return null;
  let s = value.trim().replace(/[\u00a0\u202f]/g, ' ');
  if (/^[+-]?\d{1,3}(?: \d{3})+(?:[.,]\d+)?$/.test(s)) s = s.replaceAll(' ', '');
  if (s.includes(',') && s.includes('.')) {
    const decimal = s.lastIndexOf(',') > s.lastIndexOf('.') ? ',' : '.';
    const grouping = decimal === ',' ? '.' : ',';
    const [whole, fraction, extra] = s.split(decimal);
    if (extra !== undefined || !/^\d+$/.test(fraction) || !new RegExp('^[+-]?\\d{1,3}(?:\\' + grouping + '\\d{3})+$').test(whole)) return null;
    s = whole.replaceAll(grouping, '') + '.' + fraction;
  } else {
    if (/^[+-]?[1-9]\d{0,2}[.,]\d{3}$/.test(s)) return null;
    s = s.replace(',', '.');
  }
  return /^[+-]?\d+(?:\.\d+)?$/.test(s) ? finiteNumber(Number(s)) : null;
}
const exact = { B: 1, byte: 1, bytes: 1, KiB: 1024, MiB: 1048576, GiB: 1073741824 };
const hz = { Hz: 1, kHz: 1e3, MHz: 1e6, GHz: 1e9 };
function quantity(value, kind) {
  let number = finiteNumber(value.numeric_value), unit = clean(value.unit);
  if (value.numeric_value != null && number == null) return null;
  if (number == null) {
    const match = clean(value.text_value).match(/^([+\d][\d., \u00a0\u202f]*)\s*([A-Za-z]+)?$/);
    if (!match || (unit && match[2] && unit !== match[2])) return null;
    number = finiteNumber(match[1]); unit ||= match[2] || '';
  }
  if (number == null || number < 0 || kind === 'clock' && number === 0) return null;
  const scale = kind === 'clock' ? hz[unit] : exact[unit];
  // Historical KB/MB are opaque units in HHE, not evidence of binary or SI bytes.
  const domain = scale ? kind === 'clock' ? 'Hz' : 'bytes' : kind !== 'clock' && ['KB','kB','MB','GB'].includes(unit) ? 'reported:' + unit : null;
  const amount = number * (scale || 1);
  return domain && Number.isFinite(amount) && amount <= Number.MAX_SAFE_INTEGER ? { amount, domain, unit, number } : null;
}
function showQuantity(q) {
  if (q.domain === 'Hz') {
    const scale = [['GHz',1e9],['MHz',1e6],['kHz',1e3],['Hz',1]].find(([, f]) => q.amount >= f);
    return fmt(q.amount / scale[1]) + ' ' + scale[0];
  }
  if (q.domain === 'bytes') {
    // Reuse the catalog's historical reader-facing KB/MB labels for exact bytes.
    return memoryText([{ identity: 'quantity', role: '', qualifier: '', bytes: q.amount,
      number: q.amount, unit: 'B', shownNumber: q.amount, shownUnit: 'B', shownText: '' }].map(v => {
      const scale = [['GB',1073741824],['MB',1048576],['KB',1024],['B',1]].find(([, f]) => (q.amount > 0 ? q.amount >= f : f === 1024) && Number.isInteger(q.amount / f)) || ['B',1];
      return { ...v, shownNumber: q.amount / scale[1], shownUnit: scale[0] };
    }));
  }
  return fmt(q.amount) + ' ' + q.unit;
}
function supported(spec) {
  return !blocked(spec.verification_status) && !blocked(spec.resolution_state) && !spec.estimated && sources(spec.sources).length > 0;
}
function scalar(spec, kind) {
  const v = displaySpecification(spec);
  if (!supported(spec) || reference(v.property_name) || spec.resolution_state === 'reference') return null;
  if ((spec.memory_notes || []).some(n => /^(?:valore di riferimento|quantità diverse|capacità non quantificata)/i.test(n))) return null;
  const entries = spec.memory_values;
  if (entries) {
    if (entries.length !== 1 || entries[0].role || entries[0].qualifier || entries[0].text) return null;
    const e = entries[0];
    return quantity({ numeric_value: e.number, unit: e.unit }, kind);
  }
  return quantity(v, kind);
}
const capacity = /^(?:capacità|capacità riportata|capacità installata|ram installata|dotazione di base)$/;
const metrics = [
  { id: 'ram', label: 'RAM riportata', priority: 100, kind: 'memory', matches: v => v.component_type === 'RAM' && capacity.test(key(v.property_name)) },
  { id: 'clock', label: 'frequenza di clock riportata', priority: 83, kind: 'clock', matches: v => v.component_type === 'CPU' && key(v.property_name) === 'frequenza' },
  { id: 'rom', label: 'ROM riportata', priority: 69, kind: 'memory', matches: v => v.component_type === 'ROM' && capacity.test(key(v.property_name)) },
  { id: 'disk', label: 'capacità del disco rigido', priority: 88, kind: 'memory', matches: v => (v.component_type === 'Storage' && (key(v.property_name) === 'disco rigido' || capacity.test(key(v.property_name)) && /^(?:hdd|hard disk|disco rigido)$/.test(key(v.component_name)))) || ['HDD','Disco rigido'].includes(v.component_type) && capacity.test(key(v.property_name)) }
];
function commonQuantity(configs, metric) {
  const values = [];
  for (const cfg of configs) {
    const originals = cfg.specifications || [];
    if (originals.filter(s => metric.matches(displaySpecification(s))).some(s => !supported(s))) return null;
    const specs = memorySpecifications(originals).filter(s => metric.matches(displaySpecification(s)));
    if (!specs.length) return null;
    const quantities = specs.map(s => scalar(s, metric.kind));
    if (quantities.some(q => !q) || quantities.some(q => q.domain !== quantities[0].domain || !near(q.amount, quantities[0].amount))) return null;
    values.push({ ...quantities[0], sources: sources(specs.flatMap(s => s.sources || [])) });
  }
  if (!values.length || values.some(q => q.domain !== values[0].domain || !near(q.amount, values[0].amount))) return null;
  return { ...values[0], sources: sources(values.flatMap(q => q.sources)) };
}
function descriptor(configs, component, property) {
  const values = [];
  for (const cfg of configs) {
    const specs = (cfg.specifications || []).filter(s => {
      const v = displaySpecification(s);
      return v.component_type === component && v.property_name === property;
    });
    if (!specs.length || specs.some(s => !supported(s))) return null;
    const texts = specs.map(s => clean(displaySpecification(s).text_value));
    if (texts.some(t => !t || t.length > 200) || new Set(texts.map(key)).size !== 1) return null;
    values.push({ text: texts[0], sources: sources(specs.flatMap(s => s.sources || [])) });
  }
  return values.length && new Set(values.map(v => key(v.text))).size === 1
    ? { text: values[0].text, sources: sources(values.flatMap(v => v.sources)) } : null;
}
function cpuFamily(model) {
  const names = model.split(/\s+\/\s+|\s*;\s*/);
  const families = names.map(name => {
    const n = key(name).replace(/\s*\(famiglia\)$/, '');
    if (/^(?:(?:intel|amd|nec)\s+)?(?:x86|80[c]?86|8088|80[c]?186|80[c]?188|80[c]?286|[i]?80[34]86(?:sx|dx[24]?|sl|slc)?|[i]?[34]86(?:sx|dx[24]?|sl|slc)?|pentium(?:\s+(?:pro|ii|iii|[1-4]))?|v[234]0)$/.test(n)) return 'x86';
    if (/^(?:zilog\s+)?z80[a-z]?$/.test(n)) return 'Z80';
    if (/^(?:(?:mos(?: technology)?|commodore)\s+)?65(?:02|10|10t|c02|c12|sc12)$/.test(n)) return '6502';
    if (/^(?:motorola\s+)?(?:mc)?68(?:000|008|010|020|030|040|060|ec020|lc040)$/.test(n)) return 'Motorola 68000';
    if (/^(?:intel\s+)?8080[a-z]?$/.test(n)) return 'Intel 8080';
    return null;
  });
  return families.every(Boolean) && new Set(families).size === 1 ? families[0] : null;
}
function family(configs) {
  const result = configs.map(cfg => {
    const specs = (cfg.specifications || []).filter(s => { const v = displaySpecification(s); return v.component_type === 'CPU' && ['Modello','Famiglia'].includes(v.property_name); });
    if (!specs.length || specs.some(s => !supported(s))) return null;
    const values = specs.map(s => cpuFamily(clean(displaySpecification(s).text_value)));
    return values.every(Boolean) && new Set(values).size === 1 ? { text: values[0], sources: sources(specs.flatMap(s => s.sources || [])) } : null;
  });
  return result.length && result.every(Boolean) && new Set(result.map(v => v.text)).size === 1
    ? { text: result[0].text, sources: sources(result.flatMap(v => v.sources)) } : null;
}
export function historicalDate(value) {
  const match = clean(value).match(/^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$/);
  if (!match) return null;
  const year = +match[1], month = +(match[2] || 1), day = +(match[3] || 1);
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  if (year < 1 || month < 1 || month > 12 || day < 1 || day > [31,leap ? 29 : 28,31,30,31,30,31,31,30,31,30,31][month-1]) return null;
  return { year, text: match[0] };
}
function launch(computer, chosen) {
  const rows = (computer.display_releases ?? computer.releases ?? []).filter(r => {
    if (blocked(r.verification_status) || blocked(r.resolution_state) || r.estimated || r.date_scope === 'reference' || reference(r.date_evidence?.kind)) return false;
    if (r.date_evidence?.kind && !['documented','documented_launch'].includes(r.date_evidence.kind)) return false;
    if (r.model_variant && !matchesVariant(r, chosen)) return false;
    return sources(r.sources).length > 0 && historicalDate(r.release_date);
  });
  if (groups(rows, r => key(market(r.market)) + ':' + (r.model_variant || '')).some(([, entries]) => unique(entries.map(r => historicalDate(r.release_date).year)).length > 1)) return null;
  const dates = rows.map(r => ({ ...historicalDate(r.release_date), sources: dateSources(r) })).filter(d => d.sources.length);
  // Regional availability may differ; use the first documented year, not an unsourced overview year.
  return dates.sort((a, b) => a.year - b.year || order(a.text, b.text))[0] || null;
}
function dateSources(row) {
  const ids = row.date_sources ?? row.date_evidence?.source_ids ?? row.field_sources?.release_date;
  return sources((row.sources || []).filter(s => !ids || ids.includes(s.id)));
}
function matchesVariant(row, chosen) {
  if (!row.model_variant) return true;
  return Boolean(chosen && [chosen.variant_name, chosen.display_name, chosen.model_variant, chosen.display_model_variant].some(n => n && key(n) === key(row.model_variant)));
}
const marketAliases = new Map([
  ['usa','Stati Uniti'],['us','Stati Uniti'],['united states','Stati Uniti'],['stati uniti','Stati Uniti'],
  ['uk','Regno Unito'],['united kingdom','Regno Unito'],['regno unito','Regno Unito']
]);
function market(value) {
  if (/^(?:|unknown|unspecified|non specificato(?: dalla fonte)?|mercato non documentato|sconosciuto|non indicato)$/.test(key(value))) return null;
  return marketAliases.get(key(value)) || clean(value);
}
// ISO currencies encountered in historical catalogs, including retired European
// and Brazilian currencies. Unknown codes and XXX/XTS are never ranked.
const currencies = new Set(('AED AFN ALL AMD ANG AOA ARS AUD AWG AZN BAM BBD BDT BGN BHD BIF BMD BND BOB BRL BSD BTN BWP BYN BZD CAD CDF CHF CLP CNY COP CRC CUP CVE CZK DJF DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GNF GTQ GYD HKD HNL HTG HUF IDR ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KPW KRW KWD KYD KZT LAK LBP LKR LRD LSL LYD MAD MDL MGA MKD MMK MNT MOP MRU MUR MVR MWK MXN MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF SAR SBD SCR SDG SEK SGD SHP SLE SLL SOS SRD SSP STN SVC SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH UGX USD UYU UZS VED VES VND VUV WST XAF XCD XOF XPF YER ZAR ZMW ZWG ZWL ATS BEF BGL BOP BRB BRC BRE BRN BRR BRZ BYB BYR CSK CYP DDM DEM EEK ESP FIM FRF GRD HRD HRK IEP ITL LTL LVL MGF MRO MTL MXP NLG PEI PES PLZ PTE ROL RUR SIT SKK SRG STD SUR TMM TRL UAK VEB VEF XEU YUD YUM ZMK ZWD ZWR').split(' '));
function currencyCode(value) {
  const code = clean(value).toUpperCase();
  return currencies.has(code) ? code : null;
}
const launchType = value => /^(?:launch(?:_price)?|lancio|prezzo (?:di|al) lancio|listino di lancio)$/.test(key(value));
function factFields(fact) {
  const fields = new Set(['id','produttore','modello','anno lancio','prezzo al lancio','valuta',
    'mercato / paese','configurazione cui si riferisce','altri listini / varianti',
    'affidabilità fonte','stato ricerca','note']);
  const values = new Map();
  let current = null;
  for (const part of (fact.statement || '').split(';')) {
    const pair = part.match(/^\s*([^:]+):\s*(.*?)\s*$/);
    if (pair && fields.has(key(pair[1]))) {
      current = key(pair[1]);
      // The workbook format has one cell per field. Repeated labels are ambiguous.
      if (values.has(current)) return new Map();
      values.set(current, pair[2]);
    } else if (current) values.set(current, values.get(current) + '; ' + part.trim());
  }
  return values;
}

function offerComposition(text) {
  const t = key(text);
  if (!t || /(?:da verificare|incert|stim[ao]|famiglia|variante diversa|non documentat)/.test(t)) return null;
  const unitOnly = /(?:solo (?:computer|unità)|unità (?:di )?base)/.test(t);
  const bare = unitOnly || /(?:configurazione base|\bbase\b)/.test(t);
  const kit = /\bkit\b/.test(t), assembled = /assemblat|montat/.test(t);
  if (kit && assembled) return null;
  const withoutMonitor = /senza (?:il )?monitor|monitor (?:non incluso|escluso)/.test(t);
  const withMonitor = !withoutMonitor && /(?:(?:con|comprende|inclus[oi]|compreso|completo di)\b[^;]{0,40}\bmonitor|monitor (?:incluso|compreso))/.test(t);
  const withPrinter = /(?:con|comprende|inclus[ao]|compres[ao])\b[^;]{0,40}\bstampante|stampante (?:inclusa|compresa)/.test(t);
  // "Computer completo" alone does not identify which peripherals are included.
  if (!bare && !kit && !assembled && !withMonitor && !withPrinter) return null;
  if (/completo/.test(t) && !withMonitor && !withPrinter) return null;
  const extras = ['tastiera','mouse','floppy','disco','software'].filter(name => new RegExp('(?:con|include|inclus[oa]|comprende)\\b[^;]{0,20}\\b'+name+'\\b').test(t));
  const monitor = withMonitor ? true : withoutMonitor || unitOnly ? false : null;
  const printer = withPrinter ? true : /senza (?:la )?stampante|stampante (?:non inclusa|esclusa)/.test(t) || unitOnly ? false : null;
  return { kind: kit ? 'kit' : assembled ? 'assemblato' : 'base', monitor, printer, extras,
    label: [kit ? 'kit' : assembled ? 'computer assemblato' : 'configurazione base', withMonitor ? 'con monitor' : '', withPrinter ? 'con stampante' : '', extras.length ? 'con ' + extras.join(', ') : '', monitor === null && printer === null && !extras.length ? '(periferiche non precisate)' : ''].filter(Boolean).join(' ') };
}
function taxBasis(text) {
  const t = key(text).replaceAll(':', ' ');
  if (/(?:iva|vat|tass[ae])\s*(?:esclus[ae]|non inclus[ae])|(?:esclus[ae]|senza)\s*(?:iva|vat|tass[ae])/.test(t)) return 'tasse escluse';
  if (/(?:iva|vat|tass[ae])\s*(?:inclus[ae]|compres[ae])|(?:inclus[ae]|compres[ae])\s*(?:iva|vat|tass[ae])/.test(t)) return 'tasse incluse';
  return 'trattamento fiscale non specificato';
}
function priceOffers(computer, chosen, configs) {
  const releases = computer.display_releases ?? computer.releases ?? [];
  const offers = [];
  if (configs.length > 1 && !chosen) return offers;
  for (const r of releases) {
    const amount = finiteNumber(r.price), currency = currencyCode(r.currency), region = market(r.market);
    if (amount == null || amount <= 0 || !currency || !region || !sources(r.sources).length || blocked(r.verification_status) || blocked(r.resolution_state) || r.estimated || !matchesVariant(r, chosen)) continue;
    if (r.price_type && !launchType(r.price_type) && key(r.price_type) !== 'prezzo riportato') continue;
    const active = chosen || (configs.length === 1 ? configs[0] : null);
    if (active && !r.model_variant && !/^(?:scheda tecnica|dati generali del sistema|base|configurazione base)$/i.test(clean(active.variant_name))) continue;
    const contexts = [];
    const linked = (computer.facts || []).filter(f => key(f.type || f.fact_type) === 'contesto del prezzo' && !blocked(f.verification_status) && !f.estimated
      && (f.sources || []).some(s => (r.sources || []).some(other => s.id != null && s.id === other.id || s.url && s.url === other.url)));
    let contradicted = false;
    for (const f of linked) {
      const fields = factFields(f);
      if (finiteNumber(fields.get('prezzo al lancio')) !== amount || clean(fields.get('valuta')).toUpperCase() !== currency) continue;
      if (/(?:stimato|indicativo|incerto|variante diversa|famiglia|non lancio|da verificare|non verificato)/.test(key(fields.get('stato ricerca')))) contradicted = true;
      if (!/^prezzo (?:di|al) lancio (?:verificato|documentato|confermato|con fonte)$/.test(key(fields.get('stato ricerca')))) continue;
      if (/^bassa/.test(key(fields.get('affidabilità fonte')))) { contradicted = true; continue; }
      const composition = fields.get('configurazione cui si riferisce');
      if (composition) contexts.push({ text: composition, notes: fields.get('note') || '', region: market(fields.get('mercato / paese')) });
    }
    if (contradicted) continue;
    // Existing catalog details expose model_variant, not a standardized bundle enum.
    // A selected, explicitly scoped variant can supply composition if it says so.
    if (!contexts.length && launchType(r.price_type) && r.model_variant) contexts.push({ text: r.model_variant, notes: '', region });
    const parsed = contexts.map(c => ({ ...c, composition: offerComposition(c.text), tax: taxBasis(c.notes + '; ' + c.text) })).filter(c => c.composition);
    if (!parsed.length || parsed.length !== contexts.length) continue;
    const signatures = unique(parsed.map(c => JSON.stringify([c.composition,c.tax,c.region || region])));
    if (signatures.length !== 1) continue;
    const ctx = parsed[0];
    // Country scope is taken from the linked context, never inferred from GBP/USD.
    if (ctx.region && key(ctx.region) !== key(region)) {
      const declared = [...(r.price_countries || []), ...(r.original_markets || [])].map(v => key(market(v)));
      if (key(region) !== 'europa' || !declared.includes(key(ctx.region))) continue;
    }
    const scopedMarket = ctx.region || region;
    const countries = ctx.region && key(ctx.region) !== 'europa' ? [] : (r.price_countries || []).map(key).sort();
    const nature = key(r.price_type) === 'listino di lancio' ? 'listino di lancio' : 'prezzo dichiarato al lancio';
    const priceSources = sources((r.sources || []).filter(s => !r.field_sources?.price || r.field_sources.price.includes(s.id)));
    const dated = dateSources(r).some(d => priceSources.some(p => d.url ? d.url === p.url : d.title === p.title));
    const eventDate = !r.date_evidence?.kind || ['documented','documented_launch'].includes(r.date_evidence.kind);
    const year = eventDate && dated && r.date_scope !== 'model' && r.date_scope !== 'reference' ? historicalDate(r.release_date)?.year : null;
    offers.push({ amount, currency, market: scopedMarket, composition: ctx.composition, tax: ctx.tax, nature,
      year: year || null, sources: sources([...(r.sources || []), ...linked.flatMap(f => f.sources || [])]),
      group: JSON.stringify([currency,key(scopedMarket),countries,ctx.composition.kind,ctx.composition.monitor,ctx.composition.printer,ctx.composition.extras,ctx.tax,nature]) });
  }
  return offers;
}

export function normalizeComparison(computers, configurations = {}) {
  const seen = new Set();
  configurations ||= {};
  return (Array.isArray(computers) ? computers : []).filter(c => c && c.id != null && !seen.has(String(c.id)) && seen.add(String(c.id))).map(c => {
    const configs = displayConfigurations(c) || [], chosen = selectedConfiguration(c, configurations[c.id]);
    const active = chosen ? [chosen] : configs;
    const descriptors = new Map();
    for (const [component, prop] of [['CPU','Modello'],['CPU','Architettura'],['Sistema operativo','Nome'],['Video','Modalità testo'],['Video','Risoluzione'],['Video','Schermo']]) {
      const value = descriptor(active, component, prop);
      if (value) descriptors.set(component + ':' + prop, value);
    }
    return { id: c.id, name: clean(c.model_name) || 'Sistema senza nome', maker: clean(c.manufacturer), makerId: c.manufacturer_id,
      categories: unique((c.categories || []).map(clean).filter(v => v && key(v) !== 'calcolatore')).sort(order),
      launch: launch(c, chosen), metrics: Object.fromEntries(metrics.map(m => [m.id, commonQuantity(active,m)])),
      descriptors, family: family(active), offers: priceOffers(c,chosen,configs) };
  }).sort((a, b) => order(a.name,b.name) || order(a.id,b.id)).map((c, _, all) => ({ ...c,
    label: '«' + (all.some(other => other.id !== c.id && other.name === c.name) && c.maker ? c.name + ' (' + c.maker + ')' : c.name) + '»' }));
}
function scope(rows, total) {
  return rows.length === total ? 'Tra i sistemi selezionati' : `Tra i ${rows.length} sistemi con dati confrontabili su ${total} selezionati`;
}
function observation(rule, rows, all, text, evidence = []) {
  return { id: rule.id, ruleId: rule.id, category: rule.category, priority: rule.priority, topic: rule.topic || rule.id,
    text, computerIds: rows.map(c => c.id), coverage: { documented: rows.length, total: all.length }, sources: sources(evidence) };
}
function groups(rows, value) {
  const map = new Map();
  for (const c of rows) {
    const k = value(c); if (k == null) continue;
    if (!map.has(k)) map.set(k, []);
    map.get(k).push(c);
  }
  return [...map.entries()].sort((a,b) => b[1].length-a[1].length || order(a[0],b[0]));
}
function ratioText(ratio) {
  return near(ratio, Math.round(ratio)) ? fmt(Math.round(ratio)) + ' volte' : 'circa ' + fmt(ratio) + ' volte';
}
function priceRatio(ratio) {
  const rounded = Number(ratio.toFixed(2));
  if (rounded === 1 && ratio !== 1) return 'circa ' + new Intl.NumberFormat('it-IT', { maximumSignificantDigits: 17 }).format(ratio);
  return (near(ratio, rounded) ? '' : 'circa ') + fmt(rounded);
}
function numericObservation(rule, all, metric) {
  const known = all.filter(c => c.metrics[metric.id]);
  const comparable = groups(known,c => c.metrics[metric.id].domain).find(([, rows]) => rows.length >= 2)?.[1];
  if (!comparable) return [];
  const sorted = [...comparable].sort((a,b) => a.metrics[metric.id].amount-b.metrics[metric.id].amount || order(a.id,b.id));
  const min = sorted[0].metrics[metric.id], max = sorted.at(-1).metrics[metric.id];
  const lows = sorted.filter(c => near(c.metrics[metric.id].amount,min.amount)), highs = sorted.filter(c => near(c.metrics[metric.id].amount,max.amount));
  let text;
  if (near(min.amount,max.amount)) text = `${scope(comparable,all.length)}, ${joined(comparable.map(c => c.label))} riportano la stessa ${metric.label}: ${showQuantity(max)}.`;
  else {
    text = `${scope(comparable,all.length)}, la ${metric.label} maggiore è ${showQuantity(max)} per ${joined(highs.map(c => c.label))}; la minore è ${showQuantity(min)} per ${joined(lows.map(c => c.label))}. Differenza: ${showQuantity({...max,amount:max.amount-min.amount})}`;
    if (Number.isFinite(max.amount/min.amount) && max.amount/min.amount >= 1.2) text += `; il valore maggiore è ${ratioText(max.amount/min.amount)} quello di ${joined(lows.map(c => c.label))}`;
    text += '.';
    if (metric.id === 'clock') text += ' La frequenza, da sola, non misura le prestazioni tra architetture diverse.';
  }
  return [observation(rule,comparable,all,text,comparable.flatMap(c => c.metrics[metric.id].sources))];
}
function descriptorObservation(rule, all, field, label) {
  const known = all.filter(c => c.descriptors.has(field));
  if (known.length < 2) return [];
  const sets = groups(known,c => key(c.descriptors.get(field).text));
  const text = sets.length === 1 ? `${scope(known,all.length)}, ${joined(known.map(c => c.label))} riportano ${label}: ${known[0].descriptors.get(field).text}.`
    : `${scope(known,all.length)}, ${label} riportate nelle schede: ${sets.map(([,cs]) => joined(cs.map(c => c.label)) + ' — ' + cs[0].descriptors.get(field).text).join('; ')}.`;
  return [observation(rule,known,all,text,known.flatMap(c => c.descriptors.get(field).sources))];
}
function economicGroups(all) {
  const map = new Map();
  for (const c of all) for (const offer of c.offers) {
    if (!map.has(offer.group)) map.set(offer.group, new Map());
    const byComputer = map.get(offer.group);
    if (!byComputer.has(c.id)) byComputer.set(c.id, { computer: c, offers: [] });
    byComputer.get(c.id).offers.push(offer);
  }
  return [...map].map(([group, byComputer]) => ({ group, rows: [...byComputer.values()].filter(row => {
    return unique(row.offers.map(o => o.amount)).length === 1 && unique(row.offers.map(o => o.year).filter(Boolean)).length <= 1;
  }).map(row => ({ ...row.computer, offer: { ...row.offers[0], year: row.offers.find(o => o.year)?.year || null, sources: sources(row.offers.flatMap(o=>o.sources)) } })) })).filter(g => g.rows.length >= 2)
    .sort((a,b) => b.rows.length-a.rows.length || order(a.group,b.group));
}
const rules = [
  { id: 'history.chronology', category: 'history', priority: 97, requires: ['sourced release_date', 'date_evidence'], applies: all => all.filter(c => c.launch).length >= 2,
    generate(all) {
      const known=all.filter(c=>c.launch), sorted=[...known].sort((a,b)=>a.launch.year-b.launch.year || order(a.id,b.id));
      const first=sorted[0].launch.year,last=sorted.at(-1).launch.year;
      const earliest=sorted.filter(c=>c.launch.year===first),latest=sorted.filter(c=>c.launch.year===last);
      const text=first===last ? `${scope(known,all.length)}, le prime commercializzazioni documentate ricadono tutte nel ${first}. Questo non identifica una generazione hardware comune.`
        : `${scope(known,all.length)}, l’anno più antico di prima commercializzazione documentata è il ${first} (${joined(earliest.map(c=>c.label))}); il più recente è il ${last} (${joined(latest.map(c=>c.label))}). L’intervallo è di ${last-first} ${last-first===1?'anno':'anni'} di calendario.`;
      return [observation(this,known,all,text,known.flatMap(c=>c.launch.sources))];
    } },
  { id:'history.manufacturers',category:'history',priority:57,requires:['manufacturer identity'],applies:all=>all.filter(c=>c.maker).length>=2,
    generate(all) {
      const known=all.filter(c=>c.maker),sets=groups(known,c=>c.makerId != null ? String(c.makerId) : key(c.maker));
      let text;
      if(sets.length===1) text=`${scope(known,all.length)}, tutte le schede fanno capo a ${known[0].maker}.`;
      else if(sets[0][1].length>1) text=`${sets[0][1].length} dei ${all.length} sistemi selezionati sono censiti presso ${sets[0][1][0].maker}: ${joined(sets[0][1].map(c=>c.label))}.`;
      else text=`${scope(known,all.length)}, i produttori sono differenti: ${joined(known.map(c=>c.maker))}.`;
      return [observation(this,known,all,text)];
    } },
  { id:'history.categories',category:'history',priority:56,requires:['catalog categories'],applies:all=>all.filter(c=>c.categories.length).length>=2,
    generate(all) {
      const known=all.filter(c=>c.categories.length),sets=groups(known,c=>c.categories.map(key).join(' / '));
      const text=sets.length===1 ? `${scope(known,all.length)}, la classificazione condivisa nel catalogo è ${known[0].categories.join(' / ')}.`
        : `${scope(known,all.length)}, le classificazioni del catalogo differiscono: ${sets.map(([,cs])=>joined(cs.map(c=>c.label))+' — '+cs[0].categories.join(' / ')).join('; ')}.`;
      return [observation(this,known,all,text)];
    } },
  ...metrics.map(metric=>({id:'technical.'+metric.id,category:'technical',priority:metric.priority,requires:['sourced single '+metric.id,'same quantity domain in all active configurations'],applies:all=>all.filter(c=>c.metrics[metric.id]).length>=2,generate(all){return numericObservation(this,all,metric);}})),
  {id:'technical.cpu',category:'technical',priority:86,requires:['sourced CPU model or recognized CPU family'],applies:all=>all.filter(c=>c.family||c.descriptors.has('CPU:Modello')).length>=2,
    generate(all){
      const known=all.filter(c=>c.family),sets=groups(known,c=>c.family.text);
      const models=all.filter(c=>c.descriptors.has('CPU:Modello'));
      if(models.length>=2&&models.length>=known.length&&groups(models,c=>key(c.descriptors.get('CPU:Modello').text)).length===1) return descriptorObservation(this,all,'CPU:Modello','lo stesso modello di CPU');
      if(known.length<2)return descriptorObservation(this,all,'CPU:Modello','CPU');
      const text=`${scope(known,all.length)}, le famiglie dei processori riportati sono: ${sets.map(([label,cs])=>joined(cs.map(c=>c.label))+' — '+label).join('; ')}.`;
      return [observation(this,known,all,text,known.flatMap(c=>c.family.sources))];
    }},
  ...[['architecture','CPU:Architettura','architetture',68],['os','Sistema operativo:Nome','indicazioni sul sistema operativo',67],['video','Video:Modalità testo','modalità video testuali',63],['resolution','Video:Risoluzione','risoluzioni video',62],['screen','Video:Schermo','caratteristiche dello schermo',61]].map(([id,field,label,priority])=>({id:'technical.'+id,topic:id==='resolution'||id==='screen'?'technical.video':'technical.'+id,category:'technical',priority,requires:['same sourced descriptor in all active configurations'],applies:all=>all.filter(c=>c.descriptors.has(field)).length>=2,generate(all){return descriptorObservation(this,all,field,label);}})),
  {id:'technical.units',category:'technical',priority:52,requires:['multiple incompatible quantity domains'],applies:all=>all.filter(c=>c.metrics.ram).length>=2,
    generate(all){
      const known=all.filter(c=>c.metrics.ram),domains=unique(known.map(c=>c.metrics.ram.domain));
      if(domains.length<2)return [];
      return [observation(this,known,all,'Le quantità di RAM usano convenzioni di unità diverse. Il catalogo non consente di equiparare automaticamente KB/MB storici a byte esatti: i rapporti sono calcolati solo all’interno di gruppi confrontabili.',known.flatMap(c=>c.metrics.ram.sources))];
    }},
  {id:'economic.nominal',category:'economic',priority:105,requires:['launch price','currency','sourced comparable offer composition','market','tax basis'],applies:all=>economicGroups(all).length>0,
    generate(all){
      const rows=economicGroups(all)[0].rows, sorted=[...rows].sort((a,b)=>a.offer.amount-b.offer.amount||order(a.id,b.id));
      const low=sorted[0].offer,high=sorted.at(-1).offer,lows=sorted.filter(c=>near(c.offer.amount,low.amount)),highs=sorted.filter(c=>near(c.offer.amount,high.amount));
      if (!Number.isFinite(high.amount/low.amount) || !Number.isFinite((high.amount-low.amount)/low.amount*100)) return [];
      let text=`${scope(rows,all.length)}, prezzi nominali dichiarati al lancio in ${low.currency}, ${low.market}, ${low.composition.label} (${low.nature}; ${low.tax})`;
      const years=unique(rows.map(c=>c.offer.year).filter(Boolean)).sort((a,b)=>a-b);
      text+=years.length?`, date delle offerte documentate: ${joined(years.map(String))}`:'';
      text+='. Importi non corretti per l’inflazione. ';
      if(near(low.amount,high.amount)) text+=`Prezzo uguale per ${joined(rows.map(c=>c.label))}: ${fmt(low.amount)} ${low.currency}.`;
      else text+=`Minimo: ${fmt(low.amount)} ${low.currency} per ${joined(lows.map(c=>c.label))}; massimo: ${fmt(high.amount)} ${low.currency} per ${joined(highs.map(c=>c.label))}. Differenza nominale: ${fmt(high.amount-low.amount)} ${low.currency}, pari al ${fmt((high.amount-low.amount)/low.amount*100)}% del prezzo minimo di ${joined(lows.map(c=>c.label))} (rapporto ${priceRatio(high.amount/low.amount)}:1).`;
      if(rows.some(c=>!c.offer.year))text+=' La data del prezzo non è accertata per tutte queste offerte.';
      return [observation(this,rows,all,text,rows.flatMap(c=>c.offer.sources))];
    }},
  {id:'economic.limits',category:'economic',priority:60,requires:['at least two registered prices'],applies:(_all,raw)=>raw.filter(c=>(c.display_releases??c.releases??[]).some(r=>finiteNumber(r.price)>0&&currencyCode(r.currency))).length>=2,
    generate(all,raw){
      const currencies=unique(raw.flatMap(c=>(c.display_releases??c.releases??[]).filter(r=>finiteNumber(r.price)>0&&currencyCode(r.currency)).map(r=>currencyCode(r.currency)))).sort(order);
      const comparable=economicGroups(all).length>0;
      if(currencies.length>1)return [observation(this,all,all,`I prezzi nominali disponibili sono espressi in valute differenti (${joined(currencies)}): nessun confronto diretto tra valute e nessuna conversione con cambi attuali.`)];
      if(comparable)return [];
      return [observation(this,all,all,`Sono presenti importi nominali in ${currencies[0]}, ma i dati non documentano un gruppo di offerte al lancio confrontabili per configurazione, mercato, natura del prezzo e trattamento fiscale. Il confronto numerico è omesso.`)];
    }}
];
export const COMPARISON_RULES = rules.map(({id,category,requires,priority})=>Object.freeze({id,category,requires,priority}));

/** Future inflation strategies must provide real historical indices; v1 accepts only nominal prices. */
export function comparisonInsights(computers, configurations = {}, { limit = 8, priceBasis = 'nominal' } = {}) {
  if(priceBasis!=='nominal')throw new RangeError('Sono disponibili solo prezzi nominali; mancano indici storici di inflazione.');
  computers = Array.isArray(computers) ? computers : [];
  const all=normalizeComparison(computers,configurations);
  if(all.length<2)return {observations:[],categories:[],sources:[]};
  const candidates=rules.flatMap(rule=>rule.applies(all,computers)?rule.generate(all,computers):[])
    .sort((a,b)=>b.priority-a.priority||order(a.id,b.id));
  const topics=new Set(),texts=new Set(),counts=new Map(),observations=[];
  const maximum=Number.isInteger(limit)?Math.max(0,Math.min(limit,8)):8;
  for(const candidate of candidates){
    if(observations.length>=maximum)break;
    if(topics.has(candidate.topic)||texts.has(candidate.text)||(counts.get(candidate.category)||0)>=(candidate.category==='technical'?4:3))continue;
    topics.add(candidate.topic);texts.add(candidate.text);counts.set(candidate.category,(counts.get(candidate.category)||0)+1);observations.push(candidate);
  }
  return {observations,categories:CATEGORIES.map(c=>({...c,observations:observations.filter(o=>o.category===c.id)})).filter(c=>c.observations.length),sources:sources(observations.flatMap(o=>o.sources))};
}
