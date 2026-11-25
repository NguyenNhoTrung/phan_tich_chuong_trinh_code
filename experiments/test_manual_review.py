import json
import pathlib
import tempfile
import unittest

import manual_review_tool as mrt


class TestManualReviewTool(unittest.TestCase):
    def test_parse_real_manual_review_file(self) -> None:
        md = pathlib.Path(__file__).resolve().parent.parent / "final" / "MANUAL_REVIEW.md"
        cases = mrt.parse_manual_review(md)
        self.assertEqual(len(cases), 51)
        strata = {c.stratum for c in cases}
        self.assertEqual(len({c.key for c in cases}), 51)  # khóa không trùng dù 4 instance nằm ở 2 tầng
        self.assertEqual(
            strata,
            {"disagree_ok", "agree_fail", "C_win", "C_loss", "A_fail_move", "inline_mis"},
        )

    def test_cohens_kappa_and_wilson(self) -> None:
        res = mrt.cohens_kappa(
            ["HỢP_LÝ", "HỢP_LÝ", "KHÔNG_HỢP_LÝ", "KHÔNG_HỢP_LÝ"],
            ["HỢP_LÝ", "HỢP_LÝ", "KHÔNG_HỢP_LÝ", "KHÔNG_HỢP_LÝ"],
        )
        self.assertAlmostEqual(res["kappa"], 1.0)
        lo, hi = mrt.wilson_ci(7, 10)
        self.assertGreater(lo, 0.35)
        self.assertLess(hi, 0.95)

    def test_score_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = pathlib.Path(tmp)
            a1 = t / "a1.json"
            a2 = t / "a2.json"
            out = t / "report.md"
            a1.write_text(
                json.dumps(
                    {
                        "annotator": "P1",
                        "annotations": {
                            "id1": {"stratum": "disagree_ok", "label": "HỢP_LÝ", "error_class": "none"},
                            "id2": {"stratum": "disagree_ok", "label": "KHÔNG_HỢP_LÝ", "error_class": "other"},
                        },
                    }
                ),
                encoding="utf-8",
            )
            a2.write_text(
                json.dumps(
                    {
                        "annotator": "P2",
                        "annotations": {
                            "id1": {"stratum": "disagree_ok", "label": "HỢP_LÝ", "error_class": "none"},
                            "id2": {"stratum": "disagree_ok", "label": "HỢP_LÝ", "error_class": "none"},
                        },
                    }
                ),
                encoding="utf-8",
            )

            class Args:
                pass

            args = Args()
            args.a1 = str(a1)
            args.a2 = str(a2)
            args.output = str(out)
            mrt.cmd_score(args)
            txt = out.read_text(encoding="utf-8")
            self.assertIn("Cohen's κ toàn tập", txt)
            self.assertIn("disagree_ok", txt)


if __name__ == "__main__":
    unittest.main()
