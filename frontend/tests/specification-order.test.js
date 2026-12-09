import test from 'node:test';
import assert from 'node:assert/strict';
import { orderSpecifications } from '../src/specification-order.js';
import { comparisonRows } from '../src/comparison-specs.js';

const spec = (id,component_type,property_name) => ({id,component_type,property_name});

test('detail architecture follows displayed CPU clock without reordering RAM, options or auxiliary fields',()=>{
  const rows=[spec(1,'RAM','Capacità'),spec(2,'CPU','Modello'),
    {...spec(3,'main-cpu','clock-frequency'),normalized:spec(3,'CPU','Frequenza')},
    spec(4,'ROM','Capacità'),spec(5,'RAM','Opzioni di memoria'),
    spec(6,'CPU','Architettura (CPU 8 bit)'),spec(7,'CPU','Architettura')];
  const before=structuredClone(rows);
  assert.deepEqual(orderSpecifications(rows).map(s=>s.id),[1,2,3,7,4,5,6]);
  assert.deepEqual(rows,before);
  assert.deepEqual(orderSpecifications([rows[1],rows[0],rows[6]]).map(s=>s.id),[2,7,1]);
  assert.deepEqual(orderSpecifications([rows[0],rows[6]]).map(s=>s.id),[7,1]);
});

test('comparison architecture supplied by a later column follows clock while RAM options stay adjacent',()=>{
  const entry=(component,property)=>[JSON.stringify([component,property]),{label:component+' · '+property}];
  const a=new Map([entry('RAM','Capacità'),entry('CPU','Modello'),entry('CPU','Frequenza'),entry('ROM','Capacità')]);
  const b=new Map([entry('CPU','Architettura'),entry('RAM','Opzioni di memoria')]);
  const before=structuredClone([a,b]);
  assert.deepEqual(comparisonRows([a,b]).map(([,label])=>label),['RAM · Capacità','RAM · Opzioni di memoria','CPU · Modello','CPU · Frequenza','CPU · Architettura','ROM · Capacità']);
  assert.deepEqual([a,b],before);
});
