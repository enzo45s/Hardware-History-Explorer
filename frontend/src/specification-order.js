import { displaySpecification } from './catalog-display.js';

// Move only the primary architecture field; retain the order of every other
// assertion, including RAM/options and explicitly labelled auxiliary CPUs.
export function orderSpecifications(specifications, identify = displaySpecification) {
  const is = (row, property) => {
    const view = identify(row);
    return view.component_type === 'CPU' && view.property_name === property;
  };
  const architecture = specifications.filter(row => is(row, 'Architettura'));
  const rest = specifications.filter(row => !is(row, 'Architettura'));
  if (!architecture.length) return rest;
  let index = rest.findLastIndex(row => is(row, 'Frequenza'));
  if (index < 0) index = rest.findLastIndex(row => is(row, 'Modello'));
  const insertion = index >= 0 ? index + 1 : Math.max(0, rest.findIndex(row => identify(row).component_type === 'CPU'));
  rest.splice(insertion, 0, ...architecture);
  return rest;
}
