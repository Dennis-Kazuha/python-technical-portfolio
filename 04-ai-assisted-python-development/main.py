import csv, math, argparse
from pathlib import Path

def summarize(source, target, threshold):
    if not math.isfinite(threshold):
        raise ValueError('Threshold must be finite')
    if Path(source).resolve() == Path(target).resolve():
        raise ValueError('Input and output must differ')
    counts = {'PASS': 0, 'FAIL': 0, 'INVALID': 0}
    with open(source, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if not {'id','value'} <= set(reader.fieldnames or []):
            raise ValueError('Missing required columns')
        for row in reader:
            try:
                value = float(row['value'])
                if not math.isfinite(value) or not row['id'].strip():
                    raise ValueError('Invalid reading')
                status = 'PASS' if value <= threshold else 'FAIL'
            except (ValueError, TypeError, AttributeError):
                status = 'INVALID'
            counts[status] += 1
    with open(target, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['status','count'])
        writer.writerows(counts.items())
    return counts

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source'); p.add_argument('target')
    p.add_argument('--threshold', type=float, default=10)
    args = p.parse_args()
    print(summarize(args.source,args.target,args.threshold))
