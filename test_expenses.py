import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis import Expenses, MovingAverage
from source import CsvSource


class Tests(unittest.TestCase):
    def setUp(self):
        self.model = MovingAverage()
        self.data = [(2011 + i, 100 + i) for i in range(15)]

    def read(self, rows):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            lines = [f"{y};{v}" for y, v in rows]
            text = "\n".join(["year;expenses"] + lines)
            path.write_text(text, encoding="utf-8-sig")
            return CsvSource().read(path)

    def test_sort_and_decimal_comma(self):
        self.data[0] = (2011, "100,5")
        self.assertEqual(self.read(self.data[::-1])[0],
                         (2011, 100.5))

    def test_missing_year(self):
        with self.assertRaises(ValueError):
            self.read(self.data[:-1])

    def test_duplicate_year(self):
        self.data[-1] = self.data[-2]
        with self.assertRaises(ValueError):
            self.read(self.data)

    def test_gap(self):
        self.data[-1] = (2026, 100)
        with self.assertRaises(ValueError):
            self.read(self.data)

    def test_bad_values(self):
        for bad in (0, -2, "nan", "inf", "", "abc"):
            self.data[0] = (2011, bad)
            with self.assertRaises(ValueError):
                self.read(self.data)

    def test_manual_example(self):
        values = [60, 85, 80, 92, 88, 96]
        result = self.model.predict(values, 5, 2)
        self.assertAlmostEqual(result[0], 88.2)
        self.assertAlmostEqual(result[1], 88.84)
        self.assertEqual(len(values), 6)

    def test_change(self):
        x = Expenses([(2011, 100), (2012, 80), (2013, 100)])
        self.assertEqual(x.extremes(),
                         ((-20, 2012), (25, 2013)))
        self.assertNotIn(2011, x.rates)

    def test_invalid_options(self):
        for n, years in [(0, 3), (16, 1), (3, 0), (1, 101)]:
            with self.assertRaises(ValueError):
                Expenses(self.data).future(self.model, n, years)

    def test_single_year(self):
        result = Expenses(self.data).future(self.model, 1, 2)
        self.assertEqual(result, [(2026, 114), (2027, 114)])

    def test_full_window(self):
        result = Expenses(self.data).future(self.model, 15, 1)
        self.assertEqual(result, [(2026, 107)])

    def test_sample(self):
        path = Path(__file__).with_name("expenses.csv")
        x = Expenses(CsvSource().read(path))
        (lo, a), (hi, b) = x.extremes()
        self.assertEqual((a, b), (2020, 2021))
        self.assertAlmostEqual(lo, -1.42815, places=5)
        self.assertAlmostEqual(hi, 13.23471, places=5)
        before = x.extremes()
        prediction = x.future(self.model, 3, 3)
        self.assertAlmostEqual(prediction[0][1], 19821.759, 3)
        self.assertEqual(before, x.extremes())


if __name__ == "__main__":
    unittest.main()
