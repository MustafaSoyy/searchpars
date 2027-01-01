"""Compare metadata plans on a disposable synthetic index."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

from searchpars.indexer import SearchIndex
from searchpars.models import SearchIntent


def measure(index):
    samples = []
    for _ in range(21):
        start = perf_counter()
        rows = index.search(SearchIntent('pdf', file_type='pdf'))
        samples.append(1000 * (perf_counter() - start))
    print(f'{median(samples):.3f} ms median')
    return [row.target for row in rows]


if __name__ == '__main__':
    with TemporaryDirectory() as folder, patch('searchpars.indexer.user_data_dir', return_value=Path(folder)):
        index = SearchIndex(Path(folder) / 'bench.db')
        db = index.connection
        db.executemany('INSERT INTO files(path,name,extension,size,mtime) VALUES (?,?,?,?,?)',
                       ((str(i), str(i), '.pdf' if i % 3 else '.txt', 123, i % 900) for i in range(50000)))
        print('Indexed')
        expected = measure(index)
        db.execute('DROP INDEX files_type_recent')
        db.execute('DROP INDEX files_recent')
        print('Unindexed')
        assert measure(index) == expected
        index.close()
