# AI-Assisted Python Development: From Requirements to Reliable Automation Tools

AI-assisted draft for author review | Independent synthetic example

## Setup

Use Python 3.10 or newer. From this project directory, create a virtual environment if desired and install dependencies with `python -m pip install -r requirements.txt`.

## The problem

AI coding assistants can produce a plausible script quickly, but plausible code is not necessarily correct. This tutorial uses a fictional measurement classification task to demonstrate a requirements-first workflow. The example is intentionally small enough to review manually and test thoroughly before expanding it.

## Write a precise specification

The input is a CSV with id and value columns. A finite value at or below the threshold passes; a finite value above it fails. A malformed, missing or nonfinite reading is invalid. A missing identifier is also invalid. Missing headers and nonfinite thresholds must raise errors. Input and output must not be the same file. Duplicate identifiers are allowed because each row represents an observation, not a unique device.

## Use a constrained AI prompt

An illustrative prompt is: Write a Python standard-library function summarize(source, target, threshold). Follow the classification rules above. Return counts and write a CSV summary. Include tests for the exact boundary, NaN, malformed data, missing headers and identical paths. Do not use external services or private data. Treat the resulting code as a proposal, not an approved implementation. This prompt is an example, not a transcript of a separate model experiment.

## Review failure modes

A naive implementation might classify NaN as FAIL because NaN <= threshold is false. Explicit math.isfinite checks prevent that error. A second failure mode is silently accepting an incorrect header; validate the schema before iterating. Opening the output too early could truncate the input, so compare resolved paths first and finish reading before writing. Hard links and interrupted writes remain limitations; production systems should use atomic output replacement and stronger file identity checks.

## Test against independent expectations

Run python main.py sample.csv summary.csv --threshold 10. The expected counts are PASS=2, FAIL=1 and INVALID=2. The boundary value 10 must pass. Tests verify the output file, invalid threshold, missing header and same-path guard. Run python -m unittest -v after each change. A useful review practice is to derive expected values from the specification rather than ask the same AI to validate its own assumptions. Keep confidential code out of external tools unless explicitly authorized.

## Complete implementation

```python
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
```

## Run the example

```sh
python main.py sample.csv summary.csv --threshold 10
python -m unittest -v
```

See TEST_RESULTS.txt for the actual test run. The example uses synthetic data only.
