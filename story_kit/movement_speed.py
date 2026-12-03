#!/usr/bin/env python3
"""How fast does a repeated body movement go (running, dancing, rowing, push-ups ...)?

    movement_speed.py [--axis x|y] part_001.mkv [part_002.mkv ...]

Dense optical flow of the 10% fastest pixels per frame, along one axis (x = sideways, y = up/down or toward/away
from the camera). Prints the strongest repetition rate (cycles per second, 0.3-5 Hz) and the movement speed.
Compare takes of the SAME shot and camera: the numbers depend on the framing, and the rate does not say whether the
right body part moves, so look at the clip as well (a 1 fps contact sheet hides the speed completely).
"""
import sys

import cv2
import numpy as np


def measure(path, axis):
    cap = cv2.VideoCapture(path)
    fps, prev, v = cap.get(cv2.CAP_PROP_FPS), None, []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(frame, (320, 176)), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            flow = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 3, 15, 3, 5, 1.2, 0)
            m = np.hypot(flow[..., 0], flow[..., 1])
            v.append(flow[..., axis][m >= np.percentile(m, 90)].mean())
        prev = g
    if len(v) < 24:
        raise ValueError(f'{path}: not a readable clip, or shorter than about a second')
    v = np.array(v) - np.mean(v)
    power = abs(np.fft.rfft(v * np.hanning(len(v)), 4096)) ** 2
    freq = np.fft.rfftfreq(4096, 1 / fps)
    keep = (freq > .3) & (freq < 5)
    return freq[keep][power[keep].argmax()], v.std() * fps


if __name__ == '__main__':
    args = sys.argv[1:]
    axis = 0
    if args[:1] == ['--axis']:
        axis = {'x': 0, 'y': 1}[args[1]]
        args = args[2:]
    if not args:
        sys.exit(__doc__)
    for path in args:
        rate, speed = measure(path, axis)
        print(f'{path}: {rate:.2f} cycles/s, speed {speed:.1f} px/s (at 320 px wide)')
