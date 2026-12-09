import data from './historical-exchange-data.js';

/** Offline annual nominal USD equivalent. No interpolation, current FX or CPI. */
export function historicalUsd(amount, currency, year) {
  if (!Number.isFinite(amount) || amount <= 0) return null;
  if (currency === 'USD') return { amount, year, rate: 1, source: null, method: 'USD' };
  if (!Number.isInteger(year)) return null;
  const series = data.series[currency], rate = series?.rates[year];
  if (!(rate > 0)) return null;
  const usd = series.direction === 'usd_per_unit' ? amount * rate : amount / rate;
  return Number.isFinite(usd) && usd > 0 ? {
    amount: usd, year, rate, source: series.source, method: series.frequency,
    direction: series.direction
  } : null;
}
