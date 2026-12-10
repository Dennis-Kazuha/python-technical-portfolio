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
