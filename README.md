# Stretch 4 episode audit

Check a LeRobot v3 recording before spending time downloading video or training a policy. The audit flags inconsistent episode and frame indices, missing or malformed camera spans, spans that differ from the expected duration by more than one frame, and mismatched dataset totals. It exits with status 1 when the audit reports issues.

## Run

With Python 3.13:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python audit.py
```

The default run fetches only the metadata for [Hello Robot's measuring-tape pick-and-place dataset](https://huggingface.co/datasets/hellorobotinc/stretch4_measuring_tape_pick_place), as documented in [the Stretch 4 LeRobot integration](https://hello-robot.com/stretch-4-lerobot-integration/). For offline use, pass `--metadata-dir path/to/meta` containing `info.json` and `episodes/chunk-000/file-000.parquet`. The loader targets this dataset's single episode metadata shard.

The reference run passed with 100 episodes, 76,788 frames, and three camera streams. Four unit tests cover a valid episode, incorrect frame bounds, a short video span, and a missing timestamp. The audit checks declared metadata and does not decode video, measure per-frame synchronization, or validate policy performance.
