import os

# Run-length encode one line of lowercase letters as fast as possible.
#
# Whole-line SWAR (SIMD within a register) using Python big integers:
# the line is one big integer, one byte per letter, and every step below
# is a C loop over all positions at once -- there is no per-letter
# Python loop.  Byte i of each mask integer describes position i.
#
#   diff  byte i = data[i] ^ data[i-1]  (0 exactly at continuation
#         positions, where a run carries on; byte 0 is data[0])
#   s01   byte i = 1 at run starts, else 0.  diff bytes are < 128, so
#         adding 127 per byte sets the top bit exactly where diff != 0
#         and never carries into the next byte.
#   c01   byte i = 1 at continuations, else 0.
#
# Digits: D starts as '1' at every start and 0 elsewhere.  M_k is 1 at
# starts whose run is longer than k (start, and the next k positions
# all continuations); adding M_1..M_9 counts each run up to length 10,
# where the digit byte becomes ':' (58) as a marker for "10 or more".
# On very long lines whose runs are nearly all short, the count stops
# early at k=4 and marks the few longer runs with a 0xB5 byte instead;
# either marker is patched with the true length afterwards.
#
# Output template: letter/digit byte pairs for every position, with
# continuation pairs zeroed; deleting the zero bytes compacts it to
# exactly the run letters and their counts.  Long lines with very few
# runs skip all that and locate run starts with bytes.find instead.

_NUM = [str(i).encode() for i in range(100)]

indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = os.listdir(indir)[0]
with open(os.path.join(indir, name), "rb") as f:
    data = f.read().rstrip(b"\r\n")
n = len(data)

if n <= 1:
    out = data + b"1" if n else b""
elif data[0] == data[-1] and data == data[:1] * n:
    out = data[:1] + str(n).encode()
else:
    x = int.from_bytes(data)
    diff = x ^ (x >> 8)
    if n > 400000:
        # 0x0101... pattern by doubling (cheaper than from_bytes here);
        # it may overshoot n bytes, which the masks below tolerate.
        ones = 0x0101010101010101
        size = 8
        while size < n:
            ones |= ones << (8 * size)
            size *= 2
    else:
        ones = int.from_bytes(b"\x01" * n)
    s01 = ((diff + ones * 127) >> 7) & ones
    c01 = ones ^ s01
    if not c01:
        # Every run has length 1: just interleave the letters with '1'.
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
    elif n >= 300000 and s01.bit_count() * 12 <= n:
        # Few runs on a long line: locating each start with bytes.find
        # (a C scan) beats the digit rounds, template and patching
        # below, whose cost is proportional to n however few runs
        # there are.  The bit_count gate costs well under a
        # millisecond when it does not trigger.
        sb = s01.to_bytes(n)
        find = sb.find
        pieces = []
        append = pieces.append
        p = find(b"\x01")
        while p != -1:
            q = find(b"\x01", p + 1)
            length = (n if q == -1 else q) - p
            append(data[p:p + 1] +
                   (_NUM[length] if length < 100 else str(length).encode()))
            p = q
        out = b"".join(pieces)
    else:
        D = s01 * 49  # '1' at starts, 0 elsewhere
        M = s01
        cs = c01
        marker = 0
        for k in range(1, 10):
            cs <<= 8  # byte i of cs is now c01 at position i + k
            M &= cs
            if not M:
                break
            D += M
            if k == 9:
                marker = 58  # ':' = run of 10 or more
            elif k == 4 and n >= 850000 and M.bit_count() < 2000:
                D |= M << 7  # 0xB5 marker = run longer than 4, patch later
                marker = 181
                break
        digits = D.to_bytes(n)
        letters = (x & (s01 * 255)).to_bytes(n)
        template = bytearray(2 * n)
        template[0::2] = letters
        template[1::2] = digits
        out = template.translate(None, delete=b"\x00")
        if marker == 58 and not (M & (cs << 8)):
            # No run reaches 11, so every ':' is exactly a run of 10.
            out = out.replace(b":", b"10")
        elif marker:
            # Patch each marker with its true run length: the next run
            # start after the marker position ends the run.
            starts = digits.translate(b"\x00" + b"\x01" * 255)
            mb = bytes([marker])
            pieces = []
            prev = 0
            di = out.find(mb)
            p = digits.find(mb)
            while di != -1:
                end = starts.find(b"\x01", p + 1)
                length = n - p if end == -1 else end - p
                pieces.append(out[prev:di])
                pieces.append(_NUM[length] if length < 100 else str(length).encode())
                prev = di + 1
                di = out.find(mb, di + 1)
                p = digits.find(mb, p + 1)
            pieces.append(out[prev:])
            out = b"".join(pieces)

base = name[:-3] if name.endswith(".in") else name
with open(os.path.join(outdir, base + ".out"), "wb") as f:
    f.write(out)
