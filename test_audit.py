import unittest

from audit import audit


class EpisodeAuditTests(unittest.TestCase):
    def setUp(self):
        self.info = {"fps": 30, "features": {"camera": {"dtype": "video"}},
                     "total_episodes": 1, "total_frames": 30}
        self.row = {"episode_index": 0, "dataset_from_index": 0, "dataset_to_index": 30,
                    "length": 30, "videos/camera/from_timestamp": 2,
                    "videos/camera/to_timestamp": 3}

    def test_accepts_consistent_episode(self):
        self.assertEqual(audit(self.info, [self.row])["issues"], [])

    def test_flags_bad_frame_bounds(self):
        self.row["dataset_to_index"] = 29
        self.assertIn("inconsistent frame indices", audit(self.info, [self.row])["issues"][0])

    def test_flags_short_camera_span(self):
        self.row["videos/camera/to_timestamp"] = 2.9
        self.assertIn("invalid video span", audit(self.info, [self.row])["issues"][0])

    def test_flags_missing_camera_span(self):
        del self.row["videos/camera/to_timestamp"]
        self.assertIn("invalid video span", audit(self.info, [self.row])["issues"][0])


if __name__ == "__main__":
    unittest.main()
