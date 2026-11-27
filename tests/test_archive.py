"""核对本地记录在装载时完整保留了协议字段与输入顺序。"""
import json
import subprocess
import sys
import unittest

from device_replay import ROOT, load_profile, read_frames


class DeviceArchiveTest(unittest.TestCase):
    def test_envelopes_and_payload_widths(self):
        profile = load_profile()
        frames = list(read_frames())
        self.assertEqual(len(frames), 23)
        self.assertEqual(set(profile["wire_fields"]), {f["type"] for f in frames})
        self.assertEqual([f["arrival"] for f in frames], list(range(1, len(frames) + 1)))
        self.assertEqual([f["received"] for f in frames], sorted(f["received"] for f in frames))
        for frame in frames:
            with self.subTest(arrival=frame["arrival"]):
                self.assertIsInstance(frame["captured"], int)
                self.assertTrue(frame["source"])
                self.assertEqual(len(profile["wire_fields"][frame["type"]].split()), len(frame["args"]))

    def test_cli_matches_raw_archive(self):
        run = subprocess.run(
            [sys.executable, "device_replay.py"],
            cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual([json.loads(line) for line in run.stdout.splitlines()], list(read_frames()))

    def test_related_device_evidence_is_present_in_reception_order(self):
        frames = list(read_frames())
        indices = [0, 7, 8, 11]
        self.assertEqual([
            (frames[i]["source"], frames[i]["type"], frames[i]["args"][0]) for i in indices
        ], [('s1', 'level', 'W1'), ('cabinA', 'use', 'A'), ('cabinB', 'use', 'B'), ('truck1', 'truck', 'van')])
        indices = [12, 13, 14, 15, 16]
        self.assertEqual([
            (frames[i]["source"], frames[i]["type"], frames[i]["args"][0]) for i in indices
        ], [('pipe', 'couple', 'B'), ('truck1', 'truck', 'van'), ('s1', 'level', 'W1'), ('cabinA', 'use', 'A'), ('pipe', 'couple', 'A')])
        indices = [15, 16, 18, 20]
        self.assertEqual([
            (frames[i]["source"], frames[i]["type"], frames[i]["args"][0]) for i in indices
        ], [('cabinA', 'use', 'A'), ('pipe', 'couple', 'A'), ('cabinB', 'use', 'B'), ('pipe', 'couple', 'A')])
