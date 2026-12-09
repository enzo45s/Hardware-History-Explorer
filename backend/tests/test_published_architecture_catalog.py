"""Quality checks on the actual distributed research data, not a synthetic seed."""
from collections import defaultdict
from app.catalog_bundle import DEFAULT_PATH, read_bundle


def catalog():
    _,_,tables=read_bundle(DEFAULT_PATH)
    models={c['id']:c for c in tables['computers']}
    makers={m['id']:m for m in tables['manufacturers']}
    specs=defaultdict(list)
    for s in tables['specifications']:specs[s['configuration_id']].append(s)
    refs=defaultdict(set)
    for link in tables['specification_sources']:refs[link['target_id']].add(link['source_id'])
    return tables,models,makers,specs,refs


def test_every_published_configuration_has_a_canonical_cpu_architecture():
    tables,models,_,specs,refs=catalog()
    assert {cfg['computer_id'] for cfg in tables['configurations']}==set(models)
    for cfg in tables['configurations']:
        fields=[s for s in specs[cfg['id']] if s['component_type']=='CPU' and s['property_name']=='Architettura']
        assert len(fields)==1,(models[cfg['computer_id']]['model_name'],fields)
        field=fields[0]
        if field['numeric_value'] is not None:
            assert field['numeric_value'] in (4,8,12,16,18,32,64)
            assert field['unit']=='bit' and field['text_value'] is None
            assert refs[field['id']],(cfg['id'],'numeric width without supporting bibliography')
        else:
            assert field['text_value'] in ('Decimale','Non documentata','8 / 16 bit','8 / 32 bit')
            if field['text_value']!='Non documentata':assert refs[field['id']]


def test_new_researched_models_have_profiles_images_and_sources_without_a_fake_alto_price():
    tables,models,makers,specs,refs=catalog()
    expected={('Mattel','Aquarius'),('Xerox','Alto'),('Xerox','Star 8010'),('Xerox','820'),('Xerox','6085 (Daybreak)')}
    found={}
    for c in models.values():
        identity=(makers[c['manufacturer_id']]['name'],c['model_name'])
        if identity not in expected:continue
        found[identity]=c
        assert c['announcement_date'] and len(c['description'])>250
        assert any(link['target_id']==c['id'] for link in tables['computer_sources'])
        images=[i for i in tables['computer_images'] if i['computer_id']==c['id']]
        assert images and all(i['author'] and i['source_url'] and i['license_name'] and i['license_url'] for i in images)
        for cfg in [f for f in tables['configurations'] if f['computer_id']==c['id']]:
            assert len(specs[cfg['id']])>=8
            assert all(refs[s['id']] for s in specs[cfg['id']])
    assert set(found)==expected
    alto=found[('Xerox','Alto')]
    assert not any(r['computer_id']==alto['id'] and r['price'] is not None for r in tables['releases'])
    for name in ('Mattel','Xerox'):
        maker=next(m for m in makers.values() if m['name']==name)
        assert maker['description'] and maker['description_source_url'] and maker['description_license_url']
        assert all(maker[k] for k in ('logo_url','logo_author','logo_license','logo_source_url'))
    daybreak=found[('Xerox','6085 (Daybreak)')]
    cfg=next(f for f in tables['configurations'] if f['computer_id']==daybreak['id'])
    ram=next(s for s in specs[cfg['id']] if s['component_type']=='RAM' and s['property_name']=='Capacità')
    assert ram['numeric_value']==640 and ram['unit']=='KiB'


def test_cpu_width_uses_architecture_not_bus_or_character_size_and_keeps_context():
    tables,models,_,specs,refs=catalog()
    expected={'Commodore 64':8,'Amstrad PPC640':16,'QL':32,'DECmate II':12,'PDP-1':18,'P652':4,'Programma 101':'Decimale','HP 2100':16,'PC-88VA':16}
    for name,width in expected.items():
        c=next(c for c in models.values() if c['model_name']==name)
        for cfg in [f for f in tables['configurations'] if f['computer_id']==c['id']]:
            arch=next(s for s in specs[cfg['id']] if s['component_type']=='CPU' and s['property_name']=='Architettura')
            assert (arch['numeric_value'] if isinstance(width,int) else arch['text_value'])==width,name
    c=next(c for c in models.values() if c['model_name']=='Power Macintosh 5500')
    cfg=next(f for f in tables['configurations'] if f['computer_id']==c['id'])
    context=next(s for s in specs[cfg['id']] if s['component_type']=='CPU' and s['property_name']=='Organizzazione')
    assert 'percorso dati a 64 bit' in context['text_value'] and refs[context['id']]
    assert next(s for s in specs[cfg['id']] if s['property_name']=='Architettura')['numeric_value']==32
