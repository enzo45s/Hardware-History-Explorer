"""Regressions on the curated public catalog: model identity and evidence scope."""
from app.catalog_bundle import DEFAULT_PATH, read_bundle


def data():
    manifest, payload, tables = read_bundle(DEFAULT_PATH)
    makers = {row['id']: row for row in tables['manufacturers']}
    computers = {(makers[row['manufacturer_id']]['name'], row['model_name']): row for row in tables['computers']}
    return manifest, payload, tables, makers, computers


def test_olympia_boss_reuses_manufacturer_and_keeps_production_year_qualified():
    _, _, tables, _, computers = data()
    boss = computers['Olympia', 'BOSS']
    assert len(boss['description']) > 500
    configurations = [c for c in tables['configurations'] if c['computer_id'] == boss['id']]
    assert len(configurations) == 1
    specs = [s for s in tables['specifications'] if s['configuration_id'] == configurations[0]['id']]
    assert len(specs) == 14
    by_field = {(s['component_type'], s['property_name']): s for s in specs}
    assert by_field['CPU', 'Modello']['text_value'] == 'Zilog Z80'
    assert by_field['CPU', 'Frequenza']['numeric_value'] == 4
    assert by_field['RAM', 'Capacità']['numeric_value'] == 64
    assert by_field['Video', 'Risoluzione']['text_value'].startswith('320 × 96')
    linked = {link['target_id'] for link in tables['specification_sources']}
    assert all(s['id'] in linked for s in specs)
    releases = [r for r in tables['releases'] if r['computer_id'] == boss['id']]
    assert len(releases) == 1 and releases[0]['release_date'].isoformat() == '1980-01-01'
    assert releases[0]['catalog_details']['date_scope'] == 'reference'
    assert releases[0]['catalog_details']['date_evidence']['kind'] == 'reference'
    assert releases[0]['price'] == 8000 and releases[0]['currency'] == 'DEM'
    assert releases[0]['price_type'] == 'prezzo indicativo (circa)'
    price_sources = releases[0]['catalog_details']['price_sources']
    assert set(price_sources).isdisjoint(releases[0]['catalog_details']['date_sources'])
    sources = {s['id']: s for s in tables['sources']}
    assert all('harzretro.de/' in sources[sid]['url'] for sid in price_sources)
    assert 'non è un prezzo di lancio verificato' in releases[0]['catalog_details']['commercialization_notes'][0]
    photo = next(i for i in tables['computer_images'] if i['computer_id'] == boss['id'])
    assert photo['license_name'] == 'CC BY-NC-SA 4.0'
    assert photo['source_url'].startswith('https://iser.wisski.data.fau.de/')
    assert photo['author'].startswith('Informatiksammlung Erlangen')


def test_lawrie_master_enrichment_does_not_copy_specimen_hardware_to_bplus():
    _, payload, tables, makers, computers = data()
    lawrie = computers['Lawrie T&M Ltd.', 'LTM Portable']
    maker = makers[lawrie['manufacturer_id']]
    assert len(maker['description']) > 400
    assert maker['description_author'].startswith('Chris Whytehead')
    assert maker['description_license_url'] == 'https://creativecommons.org/licenses/by-sa/3.0/'
    assert maker['founded'] is None
    assert maker['logo_url'].startswith('/media/lawrie-ltm-redraw-')
    assert maker['logo_license_url'] == 'https://creativecommons.org/licenses/by-sa/3.0/'
    assert 'generata con IA' in maker['logo_author']
    configurations = {c['variant_name']: c for c in tables['configurations'] if c['computer_id'] == lawrie['id']}
    assert set(configurations) == {'BBC B+', 'BBC Master'}
    master = [s for s in tables['specifications'] if s['configuration_id'] == configurations['BBC Master']['id']]
    bplus = [s for s in tables['specifications'] if s['configuration_id'] == configurations['BBC B+']['id']]
    assert len(master) == 18 and len(bplus) == 7
    assert not any(s['component_type'] == 'Peso' for s in bplus)
    ram = next(s for s in master if s['component_type'] == 'RAM' and s['property_name'] == 'Capacità')
    assert ram['numeric_value'] == 128 and ram['catalog_details']['resolution_state'] == 'reported'
    assert configurations['BBC B+']['catalog_details']['configuration_ids'] == [712]
    assert configurations['BBC Master']['catalog_details']['configuration_ids'] == [713]
    photo = next(i for i in tables['computer_images'] if i['computer_id'] == lawrie['id'])
    assert photo['author'].startswith('Chris Whytehead') and photo['license_name'] == 'CC BY-SA 3.0'
    credit = next(c for c in payload['description_attributions'] if c['computer_id'] == lawrie['id'])
    assert credit['license_url'] == photo['license_url']
    assert credit['url'] == photo['source_url']
    release = next(r for r in tables['releases'] if r['computer_id'] == lawrie['id'])
    assert release['release_date'].isoformat() == '1985-01-01'
    assert release['catalog_details']['date_evidence']['kind'] == 'reference'
