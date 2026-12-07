#!/usr/bin/env python3
"""Explicit maintainer tool; the app never downloads FX at runtime.

Official Federal Reserve series distributed by FRED. Annual series are used
unchanged; retired currencies use the arithmetic mean of 12 monthly averages.
Only complete calendar years are included; no interpolation or CPI adjustment.
"""
import argparse
import csv
from datetime import date
import hashlib
import io
import json
import math
from pathlib import Path
import urllib.request

SERIES = [
    ('GBP', 'AEXUSUK', 'usd_per_unit'), ('JPY', 'AEXJPUS', 'units_per_usd'),
    ('CAD', 'AEXCAUS', 'units_per_usd'), ('CHF', 'AEXSZUS', 'units_per_usd'),
    ('AUD', 'AEXUSAL', 'usd_per_unit'), ('NZD', 'AEXUSNZ', 'usd_per_unit'),
    ('SEK', 'AEXSDUS', 'units_per_usd'), ('NOK', 'AEXNOUS', 'units_per_usd'),
    ('DKK', 'AEXDNUS', 'units_per_usd'), ('HKD', 'AEXHKUS', 'units_per_usd'),
    ('EUR', 'AEXUSEU', 'usd_per_unit'), ('DEM', 'EXGEUS', 'units_per_usd'),
    ('ITL', 'EXITUS', 'units_per_usd'), ('FRF', 'EXFRUS', 'units_per_usd'),
]


def observations(raw, series, through_year):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    if reader.fieldnames != ['observation_date', series]:
        raise ValueError(f'Unexpected CSV columns for {series}: {reader.fieldnames}')
    monthly = not series.startswith('A')
    years, seen = {}, set()
    for row in reader:
        stamp = date.fromisoformat(row['observation_date'])
        if stamp in seen:
            raise ValueError(f'Duplicate observation in {series}: {stamp}')
        seen.add(stamp)
        if stamp.year < 1971 or stamp.year > through_year or row[series] in ('', '.'):
            continue
        value = float(row[series])
        if not math.isfinite(value) or value <= 0 or stamp.day != 1 or (not monthly and stamp.month != 1):
            raise ValueError(f'Invalid observation in {series}: {row}')
        years.setdefault(stamp.year, []).append((stamp.month, value))
    result = {}
    for year, entries in sorted(years.items()):
        expected = set(range(1, 13)) if monthly else {1}
        if {month for month, _ in entries} != expected:
            continue  # An incomplete year is not extrapolated.
        result[str(year)] = round(sum(value for _, value in entries) / len(entries), 8)
    if not result:
        raise ValueError(f'No complete years for {series}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retrieved', type=date.fromisoformat, default=date.today())
    parser.add_argument('--through-year', type=int, default=date.today().year - 1)
    parser.add_argument('--csv-dir', type=Path, help='Read previously downloaded SERIES.csv files instead of accessing the network')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'frontend/src/historical-exchange-data.js')
    args = parser.parse_args()
    if not 1971 <= args.through_year < args.retrieved.year:
        parser.error('Only complete years preceding the retrieval year are allowed')
    result = {}
    for currency, series, direction in SERIES:
        url = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=' + series
        if args.csv_dir:
            raw = (args.csv_dir / (series + '.csv')).read_bytes()
        else:
            request = urllib.request.Request(url, headers={'User-Agent': 'HardwareHistoryExplorer (historical research)'})
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                raise ValueError('Unexpected CSV size')
        result[currency] = {
            'series': series, 'direction': direction,
            'frequency': 'annual' if series.startswith('A') else 'mean_of_12_months',
            'source': {'title': 'Federal Reserve / FRED — ' + series, 'url': 'https://fred.stlouisfed.org/series/' + series},
            'download_url': url, 'csv_sha256': hashlib.sha256(raw).hexdigest(),
            'rates': observations(raw, series, args.through_year),
        }
        print(currency, min(result[currency]['rates']), max(result[currency]['rates']))
    data = {'retrieved': args.retrieved.isoformat(),
            'publisher': 'Board of Governors of the Federal Reserve System (US), retrieved from FRED, Federal Reserve Bank of St. Louis',
            'base': 'USD', 'series': result}
    # Write only after all inputs pass validation, so a failed download changes nothing.
    args.output.write_text('// Historical observations, not current exchange rates. See docs/comparison-insights.md.\nexport default '
                           + json.dumps(data, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')


if __name__ == '__main__':
    main()
