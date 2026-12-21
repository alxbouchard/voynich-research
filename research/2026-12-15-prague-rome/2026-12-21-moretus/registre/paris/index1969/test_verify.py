"""Synthetic negative and positive controls. No network or library images."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = spec_from_file_location('locate_1969', Path(__file__).with_name('verify.py'))
v = module_from_spec(spec)
spec.loader.exec_module(v)


class LocatorTests(unittest.TestCase):
    def setUp(self):
        self.rows = v.table(v.HERE / 'pages.csv', v.CIDS)
        self.ids = v.mapping(self.rows)
        self.hit = {'PID': self.rows[3]['pid'], 'dc.title': '98',
                    'fedora.model': 'page', 'dostupnost': 'private',
                    'datum_str': '1969', 'root_pid': v.ROOT}
        self.query = {'id': 'fixture', 'terms': 'test', 'rows': '5',
                      'total_records': '1', 'A': '98', 'B': ''}
        params = {'q': v.FILTER + 'test', 'fl': v.FIELDS, 'rows': '5'}
        self.result = {'responseHeader': {'params': params, 'status': 0},
                       'response': {'numFound': 1, 'start': 0, 'docs': [self.hit]}}

    def test_correct_page(self):
        v.response(self.result, self.query, self.ids)

    def test_matching_page_label_in_another_volume(self):
        self.hit['PID'] = 'uuid:00000000-0000-0000-0000-000000000098'
        self.assertEqual(v.select([self.hit], self.ids), ['', ''])

    def test_matching_label_in_other_copy(self):
        self.hit['PID'] = self.rows[19]['pid']
        self.assertEqual(v.select([self.hit], self.ids), ['', '98'])
        with self.assertRaisesRegex(ValueError, 'page mismatch'):
            v.response(self.result, self.query, self.ids)

    def test_incomplete_mapping(self):
        with self.assertRaisesRegex(ValueError, 'page count'):
            v.mapping(self.rows[:-1])

    def test_duplicated_id(self):
        self.rows[19].update({k: self.rows[3][k] for k in ['pid', 'url']})
        with self.assertRaisesRegex(ValueError, 'page identifier'):
            v.mapping(self.rows)

    def test_repeated_hit(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            v.select([self.hit, self.hit], self.ids)

    def test_out_of_scope(self):
        for name, wrong in [('root_pid', self.rows[0]['issue']), ('datum_str', '1970')]:
            with self.subTest(field=name), self.assertRaisesRegex(ValueError, 'scope'):
                v.select([{**self.hit, name: wrong}], self.ids)

    def test_mislabelled_hit(self):
        self.hit['dc.title'] = '99'
        with self.assertRaisesRegex(ValueError, 'article metadata'):
            v.response(self.result, self.query, self.ids)

    def test_truncated_result(self):
        self.result['response']['docs'] = []
        with self.assertRaisesRegex(ValueError, 'incomplete result'):
            v.response(self.result, self.query, self.ids)

    def test_different_query(self):
        self.query['terms'] = 'another'
        with self.assertRaisesRegex(ValueError, 'query fixture'):
            v.response(self.result, self.query, self.ids)

    def test_stale_digest(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'fixture.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'digest'):
                v.read(path, 'fixture', '0' * 64)


if __name__ == '__main__':
    unittest.main()
