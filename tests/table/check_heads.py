#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""R-TABLE-4 (APA 7.12): every heading is centered over its column without the author asking, and
the body keeps its alignment. Usage: check_heads.py CHECK... (PDF in APAX_TEST_PDF), where CHECK is
  center:HEAD:ENTRY        HEAD centered on ENTRY (the widest entry, so its box is the column)
  center:HEAD:ENTRY:WIDTH  HEAD centered on a column of WIDTH bp that starts where ENTRY starts
  center:HEAD:A+B          HEAD centered from the left of word A to the right of word B
  left:A:B                 the words A and B start at the same x (flush-left body)"""
import os, re, subprocess, sys
pdf = os.environ["APAX_TEST_PDF"]
out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
boxes = {}
for m in re.finditer(r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>', out):
    boxes.setdefault(m.group(3), []).append((float(m.group(1)), float(m.group(2))))
bad = []
for check in sys.argv[1:]:
    kind, a, b, *width = check.split(":")
    if kind == "left":
        if abs(boxes[a][0][0] - boxes[b][0][0]) > 0.5:
            bad.append(f"{a} and {b} do not start at the same x: {boxes[a][0]} {boxes[b][0]}")
        continue
    first, *last = b.split("+")
    lo, hi = boxes[first][0]
    if last:
        hi = boxes[last[0]][0][1]
    if width:
        hi = lo + float(width[0])
    for x0, x1 in boxes[a]:  # a repeated longtable head is checked on every page
        if abs((x0 + x1) / 2 - (lo + hi) / 2) > 1.0:
            bad.append(f"{a} not centered: center {(x0 + x1) / 2:.1f}, column {(lo + hi) / 2:.1f}")
if bad:
    sys.exit("\n".join(bad))
print("ok")
