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

    def test_align_bare_and_stratum_keys(self) -> None:
        # Bản xuất HTML khóa theo instance_id (gộp ca trùng tầng); CLI khóa theo tầng::instance_id.
        bare = {
            "p::a": {"stratum": "disagree_ok", "label": "HỢP_LÝ"},
            "p::b": {"stratum": "C_loss", "label": "KHÔNG_RÕ"},
        }
        keyed = {
            "disagree_ok::p::a": {"instance_id": "p::a", "stratum": "disagree_ok", "label": "HỢP_LÝ"},
            "C_win::p::a": {"instance_id": "p::a", "stratum": "C_win", "label": "HỢP_LÝ"},
            "C_loss::p::b": {"instance_id": "p::b", "stratum": "C_loss", "label": "HỢP_LÝ"},
        }
        a1, a2 = mrt._align(bare, keyed)
        self.assertEqual(set(a1), {"disagree_ok::p::a", "C_win::p::a", "C_loss::p::b"})
        self.assertEqual(a1["C_win::p::a"]["label"], "HỢP_LÝ")
        self.assertEqual(a1["C_win::p::a"]["stratum"], "C_win")
        self.assertEqual(a2["C_loss::p::b"]["label"], "HỢP_LÝ")

    def test_independent_label_kept_for_kappa(self) -> None:
        # Nhãn đổi sau đối chiếu: κ dùng label_independent, phần "sau đối chiếu" dùng label.
        r1 = {"p::a": {"stratum": "inline_mis", "label": "HỢP_LÝ", "label_independent": "KHÔNG_HỢP_LÝ"}}
        r2 = {"inline_mis::p::a": {"instance_id": "p::a", "stratum": "inline_mis", "label": "HỢP_LÝ"}}
        ind1, _ = mrt._align(r1, r2)
        fin1, _ = mrt._align(r1, r2, independent=False)
        self.assertEqual(ind1["inline_mis::p::a"]["label"], "KHÔNG_HỢP_LÝ")
        self.assertEqual(fin1["inline_mis::p::a"]["label"], "HỢP_LÝ")


if __name__ == "__main__":
    unittest.main()
