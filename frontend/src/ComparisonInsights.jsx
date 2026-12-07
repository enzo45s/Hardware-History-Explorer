import React, { useId, useMemo } from 'react';
import { Clock3, Cpu, Coins } from 'lucide-react';
import { comparisonInsights } from './comparison-insights.js';
import './comparison-insights.css';
const icons = { history: Clock3, technical: Cpu, economic: Coins };

export default function ComparisonInsights({ computers, configurations }) {
  const title = useId();
  const result = useMemo(() => comparisonInsights(computers, configurations), [computers, configurations]);
  if (computers.length < 2) return null;
  return <section className="panel comparison-insights" aria-labelledby={title}>
    <h2 id={title}>Considerazioni comparative</h2>
    <p className="comparison-insights-intro">Basate sui dati riportati nelle schede e sulle configurazioni selezionate. Non sono misure delle prestazioni reali.</p>
    {!result.observations.length ? <p className="muted">I dati documentati non sono sufficienti per formulare considerazioni comparative attendibili.</p>
      : <div className="comparison-insights-groups">{result.categories.map(category => {
        const Icon = icons[category.id];
        return <section key={category.id} aria-label={category.title}>
          <h3><Icon size={18} aria-hidden="true" />{category.title}</h3>
          <ul>{category.observations.map(item => <li key={item.id}>{item.text}</li>)}</ul>
        </section>;
      })}</div>}
    {!!result.sources.length && <details className="comparison-insights-sources"><summary>Fonti dei dati utilizzati ({result.sources.length})</summary>
      <ul>{result.sources.map(source => <li key={JSON.stringify(source)}>{source.url
        ? <a href={source.url} target="_blank" rel="noopener noreferrer">{source.title}</a> : source.title}</li>)}</ul>
    </details>}
  </section>;
}
