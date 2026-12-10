from pathlib import Path
import pandas as pd

def build_report(source, target):
    df = pd.read_csv(source)
    required = {'item', 'quantity', 'unit_price'}
    if not required <= set(df.columns):
        raise ValueError('Missing required columns')
    for col in ['quantity', 'unit_price']:
        df[col] = pd.to_numeric(df[col], errors='raise')
        if df[col].isna().any() or not df[col].between(0, 1e9).all():
            raise ValueError('Invalid numeric value')
    if df['item'].isna().any():
        raise ValueError('Missing item')
    df['total'] = df.quantity * df.unit_price
    summary = df.groupby('item', as_index=False)['total'].sum()
    with pd.ExcelWriter(target, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Detail', index=False)
        summary.to_excel(writer, sheet_name='Summary', index=False)
        for sheet in writer.sheets.values():
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
    return summary

if __name__ == '__main__':
    base = Path(__file__).parent
    print(build_report(base / 'sample.csv', base / 'report.xlsx'))
