"""Re-derive bunji/ from an existing tangloo/ snapshot.

Runs the FHL → PFS + IPA conversion pipeline against the raw archive CSV
without re-fetching from the FHL site. Useful when the conversion logic in
scraper.py changes but the upstream data has not.

Default target is the latest version listed in public/manifest.json; pass a
version id (e.g. `python3 script/reconvert.py 20260515-0215`) to override.

Destructive: overwrites the target version's bunji/HakfaFHLDict.csv and .json
in place. tangloo/ is read-only. Re-run is safe — output is a pure function
of tangloo input + current scraper.py logic.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scraper import BUNJI_COLUMNS, build_bunji_row, csv_to_json


def resolve_version(arg):
    if arg:
        return arg
    with open('public/manifest.json', 'r', encoding='utf-8') as f:
        return json.load(f)['latest_version']


def reconvert(version_id):
    tangloo_csv = f'public/{version_id}/tangloo/HakfaFHLDict.csv'
    bunji_dir = f'public/{version_id}/bunji'
    bunji_csv = os.path.join(bunji_dir, 'HakfaFHLDict.csv')
    bunji_json = os.path.join(bunji_dir, 'HakfaFHLDict.json')

    if not os.path.exists(tangloo_csv):
        raise SystemExit(f"tangloo source not found: {tangloo_csv}")
    os.makedirs(bunji_dir, exist_ok=True)

    print(f"Re-converting {tangloo_csv} → {bunji_csv}")
    rows_in = 0
    with open(tangloo_csv, 'r', encoding='utf-8', newline='') as tf, \
         open(bunji_csv, 'w', encoding='utf-8', newline='') as bf:
        reader = csv.DictReader(tf)
        writer = csv.writer(bf)
        writer.writerow(BUNJI_COLUMNS)
        for row in reader:
            rows_in += 1
            writer.writerow(build_bunji_row(
                row.get('ID', ''),
                row.get('FHL_DICT_Numeric', ''),
                row.get('FHL_DICT_Unicode', ''),
                row.get('Hanzi', ''),
                row.get('Tai-gi', ''),
                row.get('Hakfa-exp', ''),
                row.get('Hua-gi', ''),
                row.get('Eng-gi', ''),
            ))

    print(f"Wrote {rows_in} rows. Generating JSON...")
    csv_to_json(bunji_csv, bunji_json)
    print(f"Done. Updated {bunji_csv} and {bunji_json}")


if __name__ == '__main__':
    version = resolve_version(sys.argv[1] if len(sys.argv) > 1 else None)
    reconvert(version)
