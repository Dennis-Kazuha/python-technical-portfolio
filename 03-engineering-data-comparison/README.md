# Building a Python GUI for Automated Engineering Data Comparison

AI-assisted draft for author review | Independent synthetic example

## Setup

Use Python 3.10 or newer. From this project directory, create a virtual environment if desired and install dependencies with `python -m pip install -r requirements.txt`.

## The problem

Comparing baseline and candidate measurements manually is slow and error-prone. This tutorial builds a desktop tool that matches synthetic voltage readings by signal name, calculates signed differences and highlights missing measurements through explicit status labels. It is a data comparison example, not a hardware qualification standard.

## Define the comparison rule

Both CSV files contain signal and voltage columns. The tolerance is an absolute difference in volts, not a percentage. A reading passes when the absolute candidate-minus-baseline difference is at most the tolerance. A tiny numerical allowance handles floating-point representation at the boundary. A missing signal is neither a pass nor a zero reading. Duplicate identifiers and nonfinite values are rejected.

## Separate logic from the interface

load converts each file into a dictionary keyed by signal. compare uses the union of keys so that signals missing from either file remain visible. Neither function depends on a window, making the engineering rule easy to test independently. The signed delta preserves direction even though the pass rule uses its magnitude.

## Build the interface

Tkinter is included with many Python distributions; Linux users may need the python3-tk system package. StringVar binds entries to Python values. The Browse callbacks capture their index using a default argument so that each button updates the correct path. Treeview presents the comparison in columns. The Compare callback validates input before replacing existing results and reports common input errors in a dialog.

## Run and verify

Run python main.py, select baseline.csv and candidate.csv, leave the tolerance at 0.05 V, and click Compare. A should pass, B should fail, and C should be marked MISSING. The tests cover the comparison, a floating-point boundary and the GUI callback using a virtual display. A production tool should add per-signal limits, measurement uncertainty, units, audit trails and a separate export function. Large inputs should be processed outside the GUI event loop.

## Complete implementation

```python
import csv, math, tkinter as tk
from tkinter import filedialog, messagebox, ttk

def load(path):
    result = {}
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            key = row['signal'].strip()
            value = float(row['voltage'])
            if not key or key in result or not math.isfinite(value):
                raise ValueError('Invalid or duplicate signal')
            result[key] = value
    return result

def compare(old, new, tolerance):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError('Invalid tolerance')
    rows = []
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key), new.get(key)
        if a is None or b is None:
            rows.append((key, a, b, None, 'MISSING'))
        else:
            delta = b - a
            status = 'PASS' if abs(delta) <= tolerance or math.isclose(
                abs(delta), tolerance, rel_tol=0, abs_tol=1e-12) else 'FAIL'
            rows.append((key, a, b, delta, status))
    return rows

def make_app(root):
    root.title('Voltage comparison')
    paths = [tk.StringVar(), tk.StringVar()]
    tol = tk.StringVar(value='0.05')
    for i, label in enumerate(['Baseline CSV', 'Candidate CSV']):
        ttk.Label(root, text=label).grid(row=i, column=0)
        ttk.Entry(root, textvariable=paths[i], width=45).grid(row=i,column=1)
        ttk.Button(root, text='Browse', command=lambda j=i: paths[j].set(
            filedialog.askopenfilename(filetypes=[('CSV','*.csv')]) or paths[j].get()
        )).grid(row=i,column=2)
    ttk.Label(root,text='Tolerance (V)').grid(row=2,column=0)
    ttk.Entry(root,textvariable=tol).grid(row=2,column=1)
    cols = ('Signal','Baseline','Candidate','Delta','Status')
    tree = ttk.Treeview(root,columns=cols,show='headings')
    for col in cols:
        tree.heading(col,text=col); tree.column(col,width=110)
    tree.grid(row=4,column=0,columnspan=3)
    def run():
        try:
            rows = compare(load(paths[0].get()),load(paths[1].get()),float(tol.get()))
        except (OSError, ValueError, KeyError) as exc:
            messagebox.showerror('Input error',str(exc)); return
        tree.delete(*tree.get_children())
        for row in rows:
            tree.insert('', 'end', values=[f'{x:.4f}' if isinstance(x,float)
                        else '' if x is None else x for x in row])
    ttk.Button(root,text='Compare',command=run).grid(row=3,column=1)
    return paths, tol, tree, run

if __name__ == '__main__':
    root = tk.Tk(); make_app(root); root.mainloop()
```

## Run the example

```sh
python main.py
python -m unittest -v
```

See TEST_RESULTS.txt for the actual test run. The example uses synthetic data only.
