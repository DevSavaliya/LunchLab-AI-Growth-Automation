"""Offline regression checks for the fictional portfolio data."""
from pathlib import Path
import sys
import unittest
from collections import Counter

desk = Path(__file__).resolve().parents[1] / 'launch-desk'
sys.path.insert(0, str(desk))
import pipeline
from agent import respond


class PortfolioTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(len(pipeline.db), 120)
        self.assertTrue(all(r['website'].endswith('.example.invalid') for r in pipeline.db))

    def test_funnel(self):
        for city, shortlist, review in [('Nürnberg', 53, 43), ('Hamburg', 14, 10)]:
            with self.subTest(city=city):
                rows = pipeline.rank(city)
                self.assertEqual(Counter(r['stage'] for r in rows),
                                 {'Shortlist': shortlist, 'Review': review})
                drafts = list(pipeline.drafts(rows, 'Office'))
                self.assertEqual(len(drafts), 60)
                self.assertEqual(len(set(d['company'] for d in drafts)), 10)
                self.assertTrue(all('blocked' in d['status'] for d in drafts))

    def test_temporary_evidence(self):
        top = pipeline.rank()[0]
        patch = dict(name=top['name'], note='Kantine', source='https://example.invalid')
        updated, _ = pipeline.market(patch=patch)
        changed = next(r for r in updated if r['name'] == top['name'])
        self.assertEqual(changed['stage'], 'Review')
        self.assertEqual(top['score'] - changed['score'], 30)
        self.assertEqual(pipeline.rank()[0], top)

    def test_mock_call(self):
        self.assertEqual(respond('We have a canteen', False)[0], 'canteen')
        self.assertEqual(respond('Too expensive', False)[0], 'cost')
        self.assertNotEqual(respond('Yes please', False)[0], 'book')
        self.assertEqual(respond('Yes please', True)[0], 'book')
        self.assertEqual(respond('Stop', True)[2], 'Suppressed')

    def test_gallery(self):
        for extension in ('png', 'pdf', 'mp4'):
            files = list((desk / 'creatives').glob('*.' + extension))
            self.assertEqual(len(files), 10)
            self.assertTrue(all(f.stat().st_size for f in files))


if __name__ == '__main__':
    unittest.main()
