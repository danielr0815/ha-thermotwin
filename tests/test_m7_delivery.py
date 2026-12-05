"""Exercise the local migration, deliverable and regular import boundaries."""

import fcntl
import json
import sqlite3
from zipfile import ZipFile

import pytest

from scripts import migrate_demo, observe_import, release_bundle
from custom_components.thermotwin.observe_store import ObserveStore


def demo_source(tmp_path):
    source = tmp_path / 'demo'
    store = source / '.storage'
    store.mkdir(parents=True)
    (source / '.ha_run.lock').touch()
    components = source / 'custom_components'
    components.mkdir()
    (components / migrate_demo.DOMAIN).symlink_to(release_bundle.COMPONENT)
    (source / 'configuration.yaml').write_text(json.dumps({'homeassistant': migrate_demo.CORE,
        'frontend': {}, 'history': {}, 'recorder': {'commit_interval': 1}}))
    (store / 'http').write_text(json.dumps({'data': {'pending': None, 'yaml_migration_done': True,
        'stable': {'server_host': ['127.0.0.1'], 'server_port': 18123}}}))
    for key in ('auth', 'auth_provider.homeassistant', 'onboarding'):
        (store / key).write_text(json.dumps({'fixture': key}))
    (store / 'core.config_entries').write_text(json.dumps({'data': {'entries': [{'domain': 'thermotwin'}]}}))
    with sqlite3.connect(source / 'home-assistant_v2.db') as conn:
        conn.execute('CREATE TABLE demo (value int)'); conn.execute('INSERT INTO demo VALUES (42)')
    return source


def test_clone_requires_stopped_complete_demo_and_installs_real_files(tmp_path):
    old = demo_source(tmp_path)
    new = tmp_path / 'container'
    with (old / '.ha_run.lock').open() as running:
        fcntl.flock(running, fcntl.LOCK_EX)
        with pytest.raises(ValueError, match='läuft noch'):
            migrate_demo.copy_config(old, new, release_bundle.COMPONENT)
    migrate_demo.copy_config(old, new, release_bundle.COMPONENT)
    migrate_demo.check_config(new, native=True)
    assert (old / 'custom_components/thermotwin').is_symlink()
    assert not (new / 'custom_components/thermotwin').is_symlink()
    assert (new / '.storage/auth').read_bytes() == (old / '.storage/auth').read_bytes()
    with sqlite3.connect(new / 'home-assistant_v2.db') as conn:
        assert conn.execute('SELECT value FROM demo').fetchone() == (42,)
    with pytest.raises(ValueError, match='migriertes'):
        migrate_demo.check_config(old, native=True)
    (old / '.storage/onboarding').unlink()
    with pytest.raises(ValueError, match='onboarding'):
        migrate_demo.copy_config(old, tmp_path / 'incomplete', release_bundle.COMPONENT)
    assert not (tmp_path / 'incomplete').exists()


def test_deterministic_integration_package(tmp_path):
    a, b = tmp_path / 'a.zip', tmp_path / 'b.zip'
    release_bundle.bundle(a); release_bundle.bundle(b)
    assert a.read_bytes() == b.read_bytes()
    with ZipFile(a) as package:
        names = package.namelist()
        assert all(name.startswith('custom_components/thermotwin/') for name in names)
        assert 'custom_components/thermotwin/manifest.json' in names
        assert 'custom_components/thermotwin/frontend/heating-panel.js' in names
        assert 'custom_components/thermotwin/compute/entrypoint.py' in names
        assert package.read('custom_components/thermotwin/LICENSE') == (release_bundle.ROOT / 'LICENSE').read_bytes()


def test_mapped_import_does_not_inventory_the_house_or_store_other_csv_rows(tmp_path, monkeypatch):
    entity = 'sensor.allowed'
    mapping = tmp_path / 'map.json'
    mapping.write_text(json.dumps([{'source': 'fixture', 'signal_id': 'allowed', 'entity_id': entity, 'kind': 'temperature'}]))
    tokens = tmp_path / 'fixture.token'; tokens.write_text('fixture'); tokens.chmod(0o600)
    begin, end = '2026-01-01T00:00:00Z', '2026-01-02T00:00:00Z'
    class OnlyHistory:
        def __init__(self, *_): pass
        def history(self, start, stop, entities):
            assert entities == [entity]
            return b'[]'
    monkeypatch.setattr(observe_import, 'HistoryClient', OnlyHistory)
    db = tmp_path / 'import.sqlite3'
    args = ['--db',str(db),'--source','fixture','--mapping',str(mapping),'--from',begin,'--until',end,'--zone','UTC']
    assert observe_import.main(['rest',*args,'--url','http://127.0.0.1','--token-file',str(tokens)]) == 0
    path = tmp_path / 'mixed.csv'
    path.write_text(f'entity_id,state,last_changed\n{entity},21,{begin}\nsensor.private,PASSWORD_CANARY,{begin}\n')
    assert observe_import.main(['csv',*args,'--input',begin,str(path)]) == 0
    store = ObserveStore(db)
    assert store.inventory()['inventories'] == []
    rows = store.events(begin, end)
    assert rows and all(row['entity_id'] == entity for row in rows)
    data = store.raw_input(rows[0]['source_sha256'][0]); assert b'PASSWORD_CANARY' not in data and b'sensor.private' not in data


def test_full_inventory_requires_a_separate_private_database(tmp_path):
    database = tmp_path / '.storage' / 'thermotwin_observe_demo' / 'observe.sqlite3'
    with pytest.raises(ValueError, match='separate private database'):
        with observe_import._project_import_lock(database, inventory=True):
            pytest.fail('A full inventory must stay outside the project backup')
    assert not database.parent.exists()


@pytest.mark.parametrize("name", ["home-assistant_v2.db", ".storage/fixture", "existing-report.json"])
def test_import_validates_report_destination_before_opening_journal(tmp_path, name):
    protected = tmp_path / name
    protected.parent.mkdir(exist_ok=True)
    protected.write_bytes(b"preserve")
    database = tmp_path / "import.sqlite3"
    with pytest.raises(SystemExit):
        observe_import.main(["inventory", "--db", str(database), "--source", "demo", "--output", str(protected)])
    assert protected.read_bytes() == b"preserve"
    assert not database.exists()
