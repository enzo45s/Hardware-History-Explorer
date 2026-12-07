"""Validate the offline FX builder against malformed and incomplete inputs."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('historical_exchange', Path(__file__).resolve().parents[1] / 'update_historical_exchange.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class HistoricalExchangeTests(unittest.TestCase):
    def test_annual_series_preserves_values_and_excludes_unfinished_year(self):
        data = b'observation_date,AEXUSUK\n1989-01-01,1.6382\n2026-01-01,1.99\n'
        self.assertEqual(module.observations(data, 'AEXUSUK', 2025), {'1989': 1.6382})

    def test_monthly_series_requires_all_twelve_months(self):
        data = 'observation_date,EXGEUS\n' + ''.join(f'1989-{month:02}-01,{month}\n' for month in range(1, 13))
        self.assertEqual(module.observations(data.encode(), 'EXGEUS', 2025), {'1989': 6.5})
        with self.assertRaises(ValueError):
            module.observations(data.replace('1989-12-01,12\n', '').encode(), 'EXGEUS', 2025)

    def test_missing_month_is_not_interpolated(self):
        data = 'observation_date,EXGEUS\n' + ''.join(f'1989-{month:02}-01,{"." if month == 2 else month}\n' for month in range(1, 13))
        with self.assertRaises(ValueError):
            module.observations(data.encode(), 'EXGEUS', 2025)

    def test_duplicate_dates_are_rejected(self):
        data = b'observation_date,AEXUSUK\n1989-01-01,1.63\n1989-01-01,1.64\n'
        with self.assertRaises(ValueError):
            module.observations(data, 'AEXUSUK', 2025)

    def test_invalid_rates_dates_and_headers_are_rejected(self):
        for row in ['1989-01-01,0', '1989-01-01,-1', '1989-01-01,NaN', '1989-01-01,Infinity', '1989-01-02,1.6', '1989-02-01,1.6']:
            with self.subTest(row=row), self.assertRaises(ValueError):
                module.observations(('observation_date,AEXUSUK\n' + row + '\n').encode(), 'AEXUSUK', 2025)
        with self.assertRaises(ValueError):
            module.observations(b'<html>Error page</html>', 'AEXUSUK', 2025)


if __name__ == '__main__':
    unittest.main()
