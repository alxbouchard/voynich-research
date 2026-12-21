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

    def test_inclusive_cutoff(self):
        rows = [dict(id='a', A='108 109', B='108'), dict(id='b', A='110', B='110')]
        self.assertEqual(v.select_range(rows, 108), ({'b'}, set(), 2))
        self.assertEqual(v.select_range(rows, 110), (set(), {'a'}, 5))

    def test_invalid_window_inputs(self):
        for value in ['94', '111', '109 109', '99 98']:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'selection'):
                v.select_range([dict(id='a', A=value, B='')], 108)

    def test_two_occurrences_one_identifier(self):
        index = {'S': [{'pid': self.hit['PID']}]}
        data = {'q': [self.hit], 'r': [self.hit]}
        self.assertEqual(v.classify(index, data), {'S': (2, 1)})

    def test_missing_and_cross_listed_page(self):
        item = {'pid': self.hit['PID']}
        with self.assertRaisesRegex(ValueError, 'unmapped'):
            v.classify({'S': []}, {'q': [self.hit]})
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            v.classify({'A': [item], 'S': [item]}, {'q': [self.hit]})

    def test_same_label_distinct_identifiers(self):
        other = dict(self.hit, PID=self.rows[19]['pid'])
        groups = {'A': [{'pid': self.hit['PID']}], 'B': [{'pid': other['PID']}]}
        self.assertEqual(v.classify(groups, {'q': [self.hit, other]}),
                         {'A': (1, 1), 'B': (1, 1)})

    def test_exclude_container_from_pages(self):
        hit = {'PID': v.EXTRA_PID, 'fedora.model': 'supplement'}
        item = {'pid': v.EXTRA_PID}
        self.assertEqual(v.classify({'T': [item]}, {'Q30': [hit]}), {'T': (1, 1)})
        with self.assertRaisesRegex(ValueError, 'page expected'):
            v.classify({'S': [item]}, {'Q30': [hit]})

    def test_wrong_exclusion(self):
        from unittest.mock import patch
        rows = v.table(v.HERE / 'barschaft.csv', v.COLUMNS)
        rows[2]['terms'] = rows[5]['terms']
        rows[2]['url'] = rows[5]['url']
        with patch.object(v, 'table', return_value=rows), self.assertRaisesRegex(ValueError, 'lexical query'):
            v.lexical_checks(self.ids)

    def test_missing_second_copy(self):
        from unittest.mock import patch
        rows = v.table(v.HERE / 'barschaft.csv', v.COLUMNS)
        rows[0].update(B='', total_records='1')
        with patch.object(v, 'table', return_value=rows), self.assertRaisesRegex(ValueError, 'lexical pages'):
            v.lexical_checks(self.ids)

    def test_stale_digest(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'fixture.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'digest'):
                v.read(path, 'fixture', '0' * 64)


if __name__ == '__main__':
    unittest.main()
