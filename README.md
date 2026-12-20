[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=fastest-rle-01)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/nidieys9-cell/fastest-rle-01/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=fastest-rle-01)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/nidieys9-cell/fastest-rle-01/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=fastest-rle-01)

# fastest-rle-01

Run-length encoder for one line of lowercase letters: each maximal run
becomes the letter followed by its decimal length (`aaabbc` -> `a3b2c1`).
Reads the single file in `/input` (or `$MAKEFUN_INPUT_DIR`) and writes the
encoding to the same id in `/output` (or `$MAKEFUN_OUTPUT_DIR`).
Python 3 standard library only, single file `main.py`.

The encoder works on the whole line at once with big-integer (SWAR)
arithmetic: adjacent-byte XOR marks run starts, a parallel counter adds
one digit increment per extra letter in each run (capped, with long runs
patched afterwards), and a zero-deleting translate compacts the
letter/digit template into the answer; long lines with very few runs
instead locate run starts directly with `bytes.find`. No per-letter
Python loop on the dense path and no imports beyond `os`.
