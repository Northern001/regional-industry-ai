#!/usr/bin/env python3
"""One-command deterministic test runner and generated-artifact verification."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    suite=unittest.defaultTestLoader.discover(str(ROOT/"tests"))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        return 1
    ffprobe=shutil.which("ffprobe")
    if ffprobe:
        command=[ffprobe,"-v","error","-show_entries","stream=codec_type,codec_name","-of","json",str(ROOT/"ip/output/sample.mp4")]
        probe=subprocess.run(command,check=True,capture_output=True,text=True)
        streams=json.loads(probe.stdout)["streams"]
        kinds={stream["codec_type"] for stream in streams}
        assert {"video","audio","subtitle"}.issubset(kinds),streams
        print("FFPROBE PASS:",json.dumps(streams,ensure_ascii=False))
    else:
        print("FFPROBE SKIP: binary not in PATH; checked-in MP4 existence was still tested")
    print("VERIFY PASS: unit, integration, real HTTP, docs, compliance and generated artifacts")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
