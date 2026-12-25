"""Host-only test: build the C backend and check its policy matches the Python oracle.

Requires the zig toolchain via `python -m ziglang`; the test is skipped when it is
not available. It never talks to the Sony or to AirPlay.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend" / "frank_airplay_backend.c"

# The oracle (test_airplay_session_policy.py) defines the same matrix:
#   home_allowed(event, owns_audio, manual_override) -> only clean_teardown /
#   session_timeout with owns=1 and manual=0.
EXPECTED_REPLAY = [
    # (code, event, action, state)
    ("pbeg", 0, 1, 1),    # PLAYBACK_ACTIVATED -> ARM -> ARMED
    ("pfls", 3, 2, 1),    # TRACK_GAP -> STOP_FEED
    ("pend", 4, 3, 3),    # CLEAN_TEARDOWN -> TEARDOWN_HOME -> END
]


def have_zig():
    try:
        p = subprocess.run([sys.executable, "-c",
                            "import ziglang, sys; sys.exit(0)"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return p.returncode == 0
    except Exception:
        return False


def zig_cc(args):
    code = ("import sys, ziglang, subprocess;"
            "sys.exit(subprocess.call([sys.executable, '-m', 'ziglang', 'cc'] + sys.argv[1:]))")
    return subprocess.run([sys.executable, "-c", code] + args,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


@unittest.skipUnless(have_zig(), "ziglang not available")
class BackendPolicyMatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="frank-backend-test-")
        cls.exe = os.path.join(cls.tmp, "backend_host.exe" if os.name == "nt" else "backend_host")
        r = zig_cc(["-O2", "-o", cls.exe, str(BACKEND)])
        if r.returncode != 0:
            raise AssertionError(r.stderr.decode("utf-8", "replace")[-2000:])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_self_test_passes(self):
        r = subprocess.run([self.exe, "--self-test"], stdout=subprocess.PIPE)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(b"PASS", r.stdout)

    def test_replay_matches_oracle(self):
        tr = os.path.join(self.tmp, "replay.txt")
        with open(tr, "w", encoding="ascii") as f:
            for code, _, _, _ in EXPECTED_REPLAY:
                f.write("<item><type>ssnc</type><code>%s</code><data></data></item>\n" % code)
            f.write("<item><type>ssnc</type><code>mdst</code><data>x</data></item>\n")
        r = subprocess.run([self.exe, "--replay", tr], stdout=subprocess.PIPE)
        self.assertEqual(r.returncode, 0)
        lines = r.stdout.decode().strip().splitlines()
        self.assertEqual(len(lines), len(EXPECTED_REPLAY), lines)
        for line, (code, ev, act, state) in zip(lines, EXPECTED_REPLAY):
            want = f"event {ev} -> action {act} (state {state})"
            self.assertEqual(line, want, f"{code}: {line}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
