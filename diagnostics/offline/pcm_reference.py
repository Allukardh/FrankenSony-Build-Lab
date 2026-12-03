#!/usr/bin/env python3
"""Host-only PCM reference check. No device or network access."""
import argparse
import hashlib
import random
import struct
import subprocess
import tempfile
from pathlib import Path

RATE = 44100
FRAMES = RATE * 6


def reference():
    rng = random.Random(563)
    return b''.join(struct.pack('<hh', (i * 197 % 65536) - 32768,
                               rng.randrange(-32768, 32768))
                    for i in range(FRAMES))


def compare(expected, actual):
    if len(expected) != len(actual):
        raise ValueError(f'length mismatch: {len(expected)} != {len(actual)}')
    if len(actual) % 4:
        raise ValueError('incomplete stereo frame')
    if expected != actual:
        offset = next(i for i, pair in enumerate(zip(expected, actual))
                      if pair[0] != pair[1])
        raise ValueError(f'PCM mismatch at byte {offset}, frame {offset // 4}')
    return hashlib.sha256(actual).hexdigest()


def roundtrip(ffmpeg):
    expected = reference()
    with tempfile.TemporaryDirectory() as directory:
        src = Path(directory) / 'input.pcm'
        encoded = Path(directory) / 'encoded.m4a'
        decoded = Path(directory) / 'decoded.pcm'
        src.write_bytes(expected)
        common = [ffmpeg, '-nostdin', '-hide_banner', '-loglevel', 'error', '-y']
        subprocess.run(common + ['-f', 's16le', '-ar', str(RATE), '-ac', '2',
                                  '-i', str(src), '-c:a', 'alac', str(encoded)],
                       check=True, timeout=60)
        subprocess.run(common + ['-i', str(encoded), '-map', '0:a:0',
                                  '-c:a', 'pcm_s16le', '-f', 's16le', str(decoded)],
                       check=True, timeout=60)
        digest = compare(expected, decoded.read_bytes())
    print(f'PASS: {FRAMES} frames, {len(expected)} bytes, SHA256 {digest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg', default='ffmpeg')
    args = parser.parse_args()
    roundtrip(args.ffmpeg)
