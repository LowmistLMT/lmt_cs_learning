import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scores import mean, parse_score, save_results, summarize


class ScoreTests(unittest.TestCase):
    def test_score_boundaries_and_invalid_input(self):
        self.assertEqual(parse_score(" 0 "), 0)
        self.assertEqual(parse_score("100"), 100)
        for text in ["", "abc", "-1", "101", "nan", "inf"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_score(text)

    def test_average(self):
        self.assertEqual(mean([60, 80, 100]), 80)
        self.assertAlmostEqual(mean([0.1, 0.2]), 0.15)
        with self.assertRaises(ValueError):
            mean([])

    def test_csv_processing_and_save(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text("姓名,数学,英语\n甲,80,100\n乙,,70\n丙,nan,abc\n丁,0,100\n戊,100,80\n,90,90\n多,1,2,3\n", encoding="utf-8")
            rows, warnings = summarize(source)
            expected_names = sorted(["甲", "戊"]) + ["乙", "丁"]
            self.assertEqual([row["姓名"] for row in rows], expected_names)
            self.assertEqual([row["平均分"] for row in rows], [90, 90, 70, 50])
            self.assertEqual(rows[2]["有效科目数"], 1)
            self.assertTrue(any("字段过多" in warning for warning in warnings))
            self.assertTrue(any("姓名为空" in warning for warning in warnings))
            target = Path(directory) / "output" / "summary.csv"
            save_results(rows, target)
            self.assertIn("90.00", target.read_text(encoding="utf-8-sig"))

    def test_invalid_headers(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            for text in ["", "数学,英语\n1,2\n", "姓名\n甲\n", "姓名,数学,数学\n甲,1,2\n"]:
                source.write_text(text, encoding="utf-8")
                with self.subTest(text=text), self.assertRaises(ValueError):
                    summarize(source)


if __name__ == "__main__":
    unittest.main()
