import unittest, tkinter as tk
from pathlib import Path
from main import load, compare, make_app
P=Path(__file__).parent
class Tests(unittest.TestCase):
    def test_compare(self):
        rows=compare(load(P/'baseline.csv'),load(P/'candidate.csv'),.05)
        self.assertEqual({r[0]:r[-1] for r in rows},{'A':'PASS','B':'FAIL','C':'MISSING'})
    def test_boundary(self):
        self.assertEqual(compare({'A':5},{'A':5.05},.05)[0][-1],'PASS')
    def test_gui(self):
        root=tk.Tk(); root.withdraw()
        try:
            paths,tol,tree,run=make_app(root)
            paths[0].set(str(P/'baseline.csv')); paths[1].set(str(P/'candidate.csv'))
            run(); self.assertEqual(len(tree.get_children()),3)
        finally: root.destroy()
if __name__=='__main__': unittest.main()
