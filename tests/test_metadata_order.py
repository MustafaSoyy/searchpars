import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from searchpars.indexer import SearchIndex
from searchpars.models import SearchIntent


class MetadataOrderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        with patch('searchpars.indexer.user_data_dir', return_value=Path(folder.name)):
            self.index = SearchIndex(Path(folder.name) / 'sample.db')
        self.addCleanup(self.index.close)
        self.index.connection.executemany(
            'INSERT INTO files(path,name,extension,size,mtime) VALUES (?,?,?,?,?)',
            [(name, name, Path(name).suffix, 12, time) for name, time in
             [('z.pdf', 5), ('a.pdf', 5), ('b.pdf', 6), ('x.txt', 7)]])

    def test_file_type_and_tie_breaker(self):
        results = self.index.search(SearchIntent('pdf', file_type='pdf'), limit=2)
        self.assertEqual([r.target for r in results], ['b.pdf', 'a.pdf'])

    def test_newest_across_extensions(self):
        results = self.index.search(SearchIntent(''), limit=3)
        self.assertEqual([r.target for r in results], ['x.txt', 'b.pdf', 'a.pdf'])

    def test_dated_query_excludes_undated_applications(self):
        db = self.index.connection
        db.execute("INSERT INTO applications(desktop_file,name,executable) VALUES ('demo','sample','demo')")
        db.execute("INSERT INTO applications_fts VALUES ('demo','sample','')")
        query = SearchIntent('sample', keywords=['sample'])
        self.assertEqual(self.index.search(query)[0].result_type, 'application')
        query.date_from = '2026-12-31'
        self.assertEqual(self.index.search(query), [])

    def test_nonpositive_limit(self):
        self.assertEqual(self.index.search(SearchIntent(''), limit=-1), [])

    def test_unrepresentable_date_end(self):
        from searchpars.nlp import date_bounds, parse_local
        self.assertIsNone(parse_local('31 aralık 9999 pdf').date_from)
        self.assertEqual(date_bounds(None, '9999-12-31'), (None, None))
