import unittest, tempfile
from pathlib import Path
import pandas as pd
from main import build_report
class Tests(unittest.TestCase):
    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.xlsx'
            s=build_report(Path(__file__).with_name('sample.csv'),p)
            self.assertEqual(dict(zip(s.item,s.total)),{'Adapter':25,'Cable':50})
            self.assertEqual(pd.read_excel(p,sheet_name='Detail').total.sum(),75)
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv'; p.write_text('item,quantity,unit_price\nA,-1,2\n')
            with self.assertRaises(ValueError): build_report(p,Path(d)/'out.xlsx')
if __name__=='__main__': unittest.main()
