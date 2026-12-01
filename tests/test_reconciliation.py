import unittest, sys, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'models'))
from macro_reconciliation import cagr, decompose, run, load, OBS

class Reconciliation(unittest.TestCase):
    def test_cagr_uses_explicit_elapsed_years(self):
        self.assertAlmostEqual(cagr(50, 500, 17), 10 ** (1 / 17) - 1)
        with self.assertRaises(ValueError):
            cagr(50, 500, 0)

    def test_decomposition_identity(self):
        g, dep = decompose(5.0, 4.0, 3780, 3600)
        self.assertAlmostEqual(dep, 0.05)
        self.assertAlmostEqual(g, 1.05 * 1.04 / 1.05 - 1)

    @unittest.skipUnless(OBS.exists(), 'observations not built')
    def test_observed_decomposition_closes(self):
        rows, resid = run(load())
        self.assertTrue(resid)
        self.assertLess(max(abs(x) for x in resid), 1e-9)

    @unittest.skipUnless(OBS.exists(), 'observations not built')
    def test_missing_values_are_null_not_zero(self):
        import json
        raw = ROOT / 'data' / 'raw' / '2026-11-28' / 'wdi_NY.GDP.MKTP.CD.json'
        nulls = {o['date'] for o in json.loads(raw.read_text())[1] if o['value'] is None}
        with open(OBS) as f:
            for r in csv.DictReader(f):
                if r['indicator'] == 'NY.GDP.MKTP.CD' and r['period'] in nulls:
                    self.assertEqual(r['value'], '', r)
                for k in ('source', 'period', 'unit', 'retrieval_date', 'verification_status'):
                    self.assertTrue(r[k], (k, r))

if __name__ == '__main__':
    unittest.main()
