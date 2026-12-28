import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import area_score as asc

WHITE = "Whitefield:noise=4,water=3,power=5,transport=2,safety=4,green=4"
INDIRA = "Indiranagar:noise=2,water=4,power=4,transport=5,safety=4,green=2"
SARJ = "Sarjapur Road:noise=3,water=2,power=3,transport=3,safety=3,green=3"


class Case(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = asc.main(list(args))
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 2
        return code, out.getvalue(), err.getvalue()


class TestParsing(Case):
    def test_area_parsed(self):
        area = asc.parse_area(WHITE)
        self.assertEqual(area["name"], "Whitefield")
        self.assertEqual(area["scores"]["power"], 5)
        self.assertEqual(len(area["scores"]), 6)

    def test_missing_dimension(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:noise=4,water=3,power=5,transport=2,safety=4")
        self.assertIn("is missing green", str(caught.exception))

    def test_unknown_dimension(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:noise=4,water=3,power=5,transport=2,safety=4,green=3,price=5")
        self.assertIn("unknown dimension 'price'", str(caught.exception))

    def test_duplicate_dimension(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:noise=4,noise=5,water=3,power=5,transport=2,safety=4,green=3")
        self.assertIn("scores 'noise' twice", str(caught.exception))

    def test_score_out_of_range(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:noise=6,water=3,power=5,transport=2,safety=4,green=3")
        self.assertIn("from 1 to 5", str(caught.exception))

    def test_score_not_a_number(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:noise=high,water=3,power=5,transport=2,safety=4,green=3")
        self.assertIn("needs a whole number", str(caught.exception))

    def test_blank_name(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area(":noise=4,water=3,power=5,transport=2,safety=4,green=3")
        self.assertIn("needs a name", str(caught.exception))

    def test_no_scores(self):
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_area("X:")
        self.assertIn("no scores after the colon", str(caught.exception))

    def test_weight(self):
        self.assertEqual(asc.parse_weight("transport=3"), ("transport", 3))

    def test_bad_weight(self):
        with self.assertRaises(asc.UserError):
            asc.parse_weight("transport=0")
        with self.assertRaises(asc.UserError) as caught:
            asc.parse_weight("price=2")
        self.assertIn("is not one of", str(caught.exception))


class TestReport(Case):
    def test_ranking(self):
        code, out, err = self.run_cli("--area", WHITE, "--area", INDIRA, "--area", SARJ)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "3 areas, weighted score out of 5, best first")
        self.assertEqual(lines[1], "  Whitefield         3.67  noise 4 water 3 power 5 transport 2 safety 4 green 4")
        self.assertTrue(lines[2].startswith("  Indiranagar        3.50"))
        self.assertEqual(lines[4], "best Whitefield 3.67, worst Sarjapur Road 2.83, 0.83 apart")
        self.assertEqual(lines[5], "the widest gap between them is power (5 against 3)")

    def test_weights_change_order(self):
        _, out, _ = self.run_cli("--area", WHITE, "--area", INDIRA, "--weight", "transport=3", "--weight", "water=2")
        lines = out.strip().splitlines()
        self.assertIn("Indiranagar", lines[1])
        self.assertIn("Whitefield", lines[2])
        self.assertEqual(lines[4], "the widest gap between them is transport (5 against 2)")

    def test_single_area(self):
        _, out, _ = self.run_cli("--area", WHITE)
        self.assertIn("best Whitefield 3.67, worst Whitefield 3.67, 0.00 apart", out)

    def test_duplicate_area_names(self):
        code, _, err = self.run_cli("--area", WHITE, "--area", WHITE)
        self.assertEqual(code, 2)
        self.assertIn("same area name is listed twice", err)

    def test_no_areas(self):
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("--area", err)


if __name__ == "__main__":
    unittest.main()
