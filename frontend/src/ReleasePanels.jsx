import React from 'react';
import { commercializationSource } from './computer-sources.js';
import { releaseGroups } from './release-groups.js';

export default function ReleasePanels({ computer, renderSource }) {
  const releases = computer.display_releases ?? computer.releases;
  const dateTitles = {
    documented_production: 'Inizio produzione riportato dalla fonte; prima vendita non accertata.',
    documented_marketing: 'Modello documentato in un opuscolo commerciale di questo anno; primo lancio non accertato.',
    documented_presentation: 'Presentazione documentata; inizio delle vendite non accertato.',
  };
  const price = row => row.price != null ? `${row.price}${row.currency ? ' ' + row.currency : ''}` : 'Prezzo non disponibile';
  return <>
    {!releases.some(row => row.price != null) && <p className="muted">Nessun prezzo documentato presente in questa scheda. Le fonti importate possono non riportarlo; non viene stimato automaticamente.</p>}
    {releaseGroups(releases).map(group => <section className="panel" key={group.id} aria-label={'Commercializzazione · ' + group.market}>
      <b>{group.market}</b>
      {group.releases.map(row => {
        const source = commercializationSource(row);
        const countries = (row.price != null ? row.price_countries : row.countries)?.filter(country => country !== 'Europa');
        return <div key={row.id}>
          {row.model_variant && <p className="muted">Configurazione: {row.display_model_variant ?? row.model_variant}</p>}
          {group.releases.length > 1 && countries?.length > 0 && <p className="muted">{countries.join(', ')}</p>}
          <p><span title={dateTitles[row.date_evidence?.kind] ?? (row.date_scope === 'model' ? 'Data di lancio del modello; la disponibilità in questo mercato non è datata dalla fonte del prezzo.' : undefined)}>{row.release_date || 'Data non disponibile'}</span> · {price(row)}</p>
          {row.date_scope === 'reference' && <p className="muted">{row.reference_note || 'Anno di riferimento; data di lancio non documentata.'}</p>}
          {row.commercialization_notes?.map(note => <p className="muted" key={note}>{note}</p>)}
          {row.discontinuation_date && <p className="muted">Fine commercializzazione: {row.discontinuation_date}</p>}
          {row.price_type && <p className="muted">Tipo di prezzo: {row.price_type}</p>}
          {source && renderSource(source)}
        </div>;
      })}
    </section>)}
  </>;
}
