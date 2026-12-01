#!/usr/bin/env python3
"""Make attention.mp4 from the drawings in content.py. Needs Google Chrome and ffmpeg; the result is committed."""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import FACTS, svg  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = ("body{margin:0;background:#f7f8f6;width:1280px;height:720px;font-family:'Helvetica Neue',Arial,sans-serif}svg{width:1280px;height:500px;display:block;padding-top:30px}"
       "text{font-size:18px;fill:#1b211f}.h{font-size:24px;font-weight:600}.v{font-weight:600}.good{fill:#5fbfa9}.bad{fill:#eeaa55}.rest{fill:#cfd6d2}.ar{stroke:#1b211f;stroke-width:2}.tip{fill:#1b211f}"
       "p{position:absolute;left:48px;right:48px;bottom:34px;margin:0;font-size:34px;line-height:1.25;color:#1b211f}")
SECONDS = 6
with tempfile.TemporaryDirectory() as d:
    for i, (_, t) in enumerate(FACTS):
        h = os.path.join(d, "%d.html" % i)
        with open(h, "w", encoding="utf-8") as o:
            o.write('<!doctype html><meta charset="utf-8"><style>%s</style>%s<p>%s</p>' % (CSS, svg(i), t))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1280,720", "--screenshot=" + os.path.join(d, "%d.png" % i), "file://" + h],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    args = []
    for i in range(len(FACTS)):
        args += ["-loop", "1", "-t", str(SECONDS), "-i", os.path.join(d, "%d.png" % i)]
    chain = "[0][1]xfade=duration=0.5:offset=%.1f[a];[a][2]xfade=duration=0.5:offset=%.1f[b];[b][3]xfade=duration=0.5:offset=%.1f,format=yuv420p[v]" % (
        SECONDS - .5, 2 * (SECONDS - .5), 3 * (SECONDS - .5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args + ["-filter_complex", chain, "-map", "[v]", "-r", "25", "-c:v", "libx264", "-crf", "26", "-movflags", "+faststart",
                    "-map_metadata", "-1", os.path.join(HERE, "attention.mp4")], check=True)
