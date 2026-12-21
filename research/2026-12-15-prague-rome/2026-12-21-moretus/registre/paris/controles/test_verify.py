"""Small synthetic controls for the Prague catalogue verifier, without network access."""
import contextlib
import csv
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

SOURCE = Path(__file__).resolve().parent
SPEC = spec_from_file_location('provenance_checks', SOURCE / 'verify.py')
v = module_from_spec(SPEC)
SPEC.loader.exec_module(v)


class Checks(unittest.TestCase):
    def test_tables(self):
        with contextlib.redirect_stdout(io.StringIO()):
            v.verify()

    def rejected_change(self, name, column, row, value):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for src in SOURCE.glob('*.csv'):
                (root / src.name).write_bytes(src.read_bytes())
            dest = root / (name + '.csv')
            with dest.open(encoding='utf-8', newline='') as f:
                rows = list(csv.DictReader(f))
            self.assertNotEqual(rows[row][column], value)
            rows[row][column] = value
            with dest.open('w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            with self.assertRaises(ValueError):
                v.verify(root)

    def test_mark_mistaken_for_imprint(self):
        self.rejected_change('livres', 'imprint', 0, '1684')

    def test_owner_inferred_from_silent_record(self):
        self.rejected_change('livres', 'former_owner_981', 1, 'Löw z Erlsfeldu, Jan František')

    def test_false_year(self):
        self.rejected_change('notices', 'date_first', 8, '1683')

    def test_homonym(self):
        self.rejected_change('notices', 'title', -1, 'Brief von Otto Mencke an Johann Cyprian')

    def test_mill_mistaken_for_house(self):
        self.rejected_change('michle', 'identifiers', 8, v.P36)

    def test_family_page_wrong_volume(self):
        obj = {'responseHeader': {'status': 0, 'params': {
            'q': 'Michle', 'fl': v.FIELDS, 'rows': '100', 'wt': 'json'}},
            'response': {'numFound': 1, 'start': 0, 'docs': [{
                'dostupnost': 'private', 'PID': v.P37, 'fedora.model': 'page',
                'dc.title': '37', 'root_pid': v.PRAHA}]}}
        self.assertEqual(v.parse_m(json.dumps(obj), 'Michle', '100'), [v.P37])
        obj['response']['docs'][0]['root_pid'] = v.P36
        with self.assertRaises(ValueError):
            v.parse_m(json.dumps(obj), 'Michle', '100')

    def test_malformed_page(self):
        self.rejected_change('maisons', 'identifiers', 1, 'uuid:abc')

    def test_invented_link(self):
        self.rejected_change('kalliope', 'url', 0, 'https://example.org/')

    def test_invalid_digest(self):
        self.rejected_change('pieces', 'sha256', 3, 'unknown')

    def test_incomplete_sru(self):
        with self.assertRaises(ValueError):
            v.parse_k(b'<response><numberOfRecords>1</numberOfRecords></response>')

    def test_xml_declaration(self):
        with self.assertRaises(ValueError):
            v.parse_k(b'<!DOCTYPE x><x><numberOfRecords>0</numberOfRecords></x>')

    def test_replay_cannot_ignore_params(self):
        obj = {'responseHeader': {'status': 0, 'params': {
            'q': 'Marci', 'fl': v.FIELDS, 'rows': '35', 'wt': ['json', 'json']}},
            'response': {'numFound': 0, 'start': 0, 'docs': []}}
        self.assertEqual(v.parse_m(json.dumps(obj), 'Marci'), [])
        with self.assertRaises(ValueError):
            v.parse_m(json.dumps(obj), 'Löw')
        obj['response']['numFound'] = 1
        with self.assertRaises(ValueError):
            v.parse_m(json.dumps(obj), 'Marci')

    def test_unpinned_bytes(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / 'M02.json'
            p.write_bytes(b'{}')
            with self.assertRaises(ValueError):
                v.read(p, '0' * 64)


if __name__ == '__main__':
    unittest.main()
