import tempfile
import unittest
from pathlib import Path

from evaluate_coverage import evaluate


class CoverageTest(unittest.TestCase):
    def make_submission(self, root: Path, observations: str) -> Path:
        submission = root / "submission_D"
        evidence = submission / "evidence"
        evidence.mkdir(parents=True)
        (submission / "data_manifest.csv").write_text(
            "sample_id,group_id,role,rights_status\n"
            "a,s1,pool,allowed\n"
            "b,s1,pool,allowed\n"
            "c,unknown,pool,allowed\n"
            "d,s1,pool,allowed\n"
            "e,unknown,pool,allowed\n",
            encoding="utf-8",
        )
        (evidence / "quota.csv").write_text(
            "cell_id,target\nA,3\nB,2\n", encoding="utf-8"
        )
        (evidence / "observations.csv").write_text(
            "sample_id,cell_id,scene_id\n" + observations, encoding="utf-8"
        )
        return submission

    def test_scene_is_counted_once_per_cell_and_unknown_is_a_range(self):
        with tempfile.TemporaryDirectory() as directory:
            submission = self.make_submission(
                Path(directory),
                "a,A,s1\nb,A,s1\nc,A,unknown\nd,B,s1\ne,unknown,unknown\n",
            )
            rows, unknown_cells, included = evaluate(submission)
        self.assertEqual((unknown_cells, included), (1, 5))
        self.assertEqual(rows[0]["n_images"], 3)
        self.assertEqual(rows[0]["n_scenes_known"], 1)
        self.assertEqual(rows[0]["gap_scenes_min"], 1)
        self.assertEqual(rows[0]["gap_scenes_max"], 2)
        self.assertEqual(rows[1]["n_scenes_known"], 1)
        self.assertEqual(rows[1]["gap_images"], 1)

    def test_undefined_cell_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            submission = self.make_submission(
                Path(directory),
                "a,C,s1\nb,A,s1\nc,A,unknown\nd,B,s1\ne,unknown,unknown\n",
            )
            with self.assertRaisesRegex(ValueError, "không có trong quota"):
                evaluate(submission)


if __name__ == "__main__":
    unittest.main()
