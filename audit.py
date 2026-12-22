import argparse
import json
import math
from pathlib import Path
from urllib.request import urlopen

import pyarrow.parquet as pq

BASE = "https://huggingface.co/datasets/hellorobotinc/stretch4_measuring_tape_pick_place/resolve/main/meta/"
EPISODES = "episodes/chunk-000/file-000.parquet"


def audit(info, rows):
    fps = info["fps"]
    streams = [name for name, spec in info["features"].items() if spec["dtype"] == "video"]
    if not streams or not math.isfinite(fps) or fps <= 0:
        raise ValueError("Expected video streams and a positive frame rate")
    issues = []
    offset = 0
    for index, row in enumerate(sorted(rows, key=lambda item: item["episode_index"])):
        length = row["length"]
        if (row["episode_index"], row["dataset_from_index"], row["dataset_to_index"]) != (
            index, offset, offset + length
        ) or length <= 0:
            issues.append(f"Episode {index}: inconsistent frame indices")
        offset += length
        for stream in streams:
            prefix = f"videos/{stream}/"
            start, end = (row.get(prefix + field) for field in ("from_timestamp", "to_timestamp"))
            if (start is None or end is None or not math.isfinite(start)
                or not math.isfinite(end) or start < 0 or end <= start
                or abs((end - start) * fps - length) > 1.000001):
                issues.append(f"Episode {index}: invalid video span for {stream}")
    if len(rows) != info["total_episodes"] or offset != info["total_frames"]:
        issues.append("Dataset totals do not match episode metadata")
    return {"episodes": len(rows), "frames": offset, "streams": streams, "issues": issues}


def main():
    parser = argparse.ArgumentParser(description="Audit Stretch 4 LeRobot episode metadata")
    parser.add_argument("--metadata-dir", type=Path, help="Use local meta/ directory instead of Hugging Face")
    args = parser.parse_args()
    if args.metadata_dir:
        info = json.loads((args.metadata_dir / "info.json").read_bytes())
        rows = pq.read_table(args.metadata_dir / EPISODES).to_pylist()
    else:
        from io import BytesIO

        with urlopen(BASE + "info.json", timeout=30) as response:
            info = json.load(response)
        with urlopen(BASE + EPISODES, timeout=30) as response:
            rows = pq.read_table(BytesIO(response.read())).to_pylist()
    report = audit(info, rows)
    print(json.dumps(report, indent=2))
    return bool(report["issues"])


if __name__ == "__main__":
    raise SystemExit(main())
