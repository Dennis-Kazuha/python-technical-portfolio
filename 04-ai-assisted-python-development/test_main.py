import unittest, tempfile
from pathlib import Path
from main import summarize
class Tests(unittest.TestCase):
    def test_sample(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.csv'
            self.assertEqual(summarize(Path(__file__).with_name('sample.csv'),p,10),{'PASS':2,'FAIL':1,'INVALID':2})
            self.assertIn('INVALID,2',p.read_text())
    def test_same_path(self):
        with self.assertRaises(ValueError): summarize('a.csv','a.csv',10)
    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv'; p.write_text('wrong\n1\n')
            with self.assertRaises(ValueError): summarize(p,Path(d)/'out.csv',10)
    def test_nonfinite_threshold(self):
        with self.assertRaises(ValueError): summarize('a','b',float('nan'))
if __name__=='__main__': unittest.main()
