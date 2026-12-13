"""Short animation of the key calculations (Results 1 to 3).

Run:  python animation.py        (needs numpy, matplotlib and ffmpeg)
Output: output/thresholds.mp4 and output/thresholds.gif

The picture shows one comparison: the value of future cooperation, delta / (1 - delta) * v,
against what each side can gain by cheating today (its temptation). A threshold is the
discount factor at which the curve reaches a temptation line.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patheffects import withStroke

from model import P_LOW, c, e, threshold, yearly_value

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)
W, H, FPS = 1280, 720, 30

V = yearly_value(P_LOW)                                  # both kinds of years
V_NORMAL = yearly_value(P_LOW, normal_years_only=True)   # cooperation in normal years only
KEYS = ("UN", "DN", "UL", "DL")
Y0 = {"UN": c["N"], "DN": e["N"], "UL": c["L"], "DL": e["L"]}          # the four temptations
NAME = {"UN": "Upstream, normal year", "DN": "Downstream, normal year",
        "UL": "Upstream, low-water year", "DL": "Downstream, low-water year"}
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
COLOR = {"UN": BLUE, "DN": BLUE, "UL": ORANGE, "DL": ORANGE}
DASH = {"UN": (0, (5, 3)), "DN": "-", "UL": (0, (5, 3)), "DL": "-"}   # upstream dashed, downstream solid
TOP = 0.94                                               # the curve is drawn up to this discount factor

RULE = "A player keeps the deal if its temptation today is not larger than the value of the future."
R1 = "Result 1. Full cooperation needs $\\delta$ ≥ %.2f. The low-water year decides." % threshold(e["L"], V)
R2 = ("Result 2. Cooperation in normal years only: the future is worth less, so it needs $\\delta$ ≥ %.2f."
      % threshold(e["N"], V_NORMAL))
R3 = ("Result 3. Paid in six parts, downstream's threshold falls to %.2f. Upstream can still keep the water: %.2f."
      % (threshold(e["L"] / 6, V), threshold(c["L"], V)))


def num(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------
# What is on screen in every frame
# ---------------------------------------------------------------------------
def state(**changes):
    s = dict(sub=R1, sub_alpha=1.0, v=V, dmax=TOP, tip=False, line={k: 1.0 for k in KEYS}, mark={k: 1.0 for k in KEYS},
             y=dict(Y0), ring="DL", ring_alpha=1.0, parts=1, settled=True)
    s.update(changes)
    return s


def subtitle(i, old, new, at=0, fade=6):
    """Fade the subtitle from old to new around frame `at`."""
    if i < at:
        return old, 1.0
    if i < at + fade:
        return old, 1 - (i - at + 1) / fade
    return new, min(1.0, (i - at - fade + 1) / fade)


def scene_result1():
    poster = state()
    for _ in range(36):                                   # the finished picture (also the still frame)
        yield poster
    for i in range(60):                                   # the four temptations appear one by one
        yield state(sub=RULE, dmax=0.0, ring=None, mark={k: 0.0 for k in KEYS},
                    line={k: ease((i - 13 * j) / 12) for j, k in enumerate(KEYS)})
    n = 135                                               # the value of the future grows with the discount factor
    path = [0.905 * (1 - (1 - (i + 1) / n) ** 1.6) for i in range(n)]
    crossed = {k: next(i for i, d in enumerate(path) if d >= threshold(Y0[k], V)) for k in KEYS}
    for i in range(n):
        yield state(sub=RULE, dmax=path[i], tip=True, ring=None, mark={k: ease((i - crossed[k]) / 8) for k in KEYS})
    for i in range(60):
        text, alpha = subtitle(i, RULE, R1)
        yield state(sub=text, sub_alpha=alpha, ring_alpha=ease(i / 10))


def scene_result2():
    for i in range(105):
        text, alpha = subtitle(i, R1, R2)
        fade = 1 - ease(i / 20)
        yield state(sub=text, sub_alpha=alpha, v=V + (V_NORMAL - V) * ease((i - 15) / 45),
                    line={"UN": 1.0, "DN": 1.0, "UL": 0.18 + 0.82 * fade, "DL": 0.18 + 0.82 * fade},
                    mark={"UN": 1.0, "DN": 1.0, "UL": 1 - ease(i / 12), "DL": 1 - ease(i / 12)},
                    ring="DN", ring_alpha=ease((i - 60) / 10))


def scene_result3():
    low = e["L"]
    for i in range(30):                                   # back to full cooperation, low-water year only
        text, alpha = subtitle(i, R2, R3)
        a = ease(i / 30)
        yield state(sub=text, sub_alpha=alpha, v=V_NORMAL + (V - V_NORMAL) * a, ring=None,
                    line={"UN": 1 - a, "DN": 1 - a, "UL": 0.18 + 0.82 * a, "DL": 0.18 + 0.82 * a},
                    mark={"UN": 1 - a, "DN": 1 - a, "UL": ease((i - 15) / 15), "DL": ease((i - 15) / 15)})
    hidden = {"UN": 0.0, "DN": 0.0, "UL": 1.0, "DL": 1.0}
    for i in range(90):                                   # downstream pays in 2, 3, ... 6 parts
        m, j = 1 + i // 18, i % 18
        y = low / m + (low / (m + 1) - low / m) * ease(j / 11)
        yield state(sub=R3, ring=None, line=hidden, mark=hidden, y=dict(Y0, DL=y), parts=m + 1, settled=j >= 11)
    for i in range(30):
        yield state(sub=R3, line=hidden, mark=hidden, y=dict(Y0, DL=low / 6), parts=6, ring="UL", ring_alpha=ease(i / 10))


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------
installed = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ("TeX Gyre Termes", "Times New Roman", "Liberation Serif", "DejaVu Serif") if f in installed), "serif")
plt.rcParams.update({
    "font.family": FONT, "axes.edgecolor": "#c2c2c2", "axes.linewidth": 1.0, "xtick.color": INK2, "ytick.color": INK2,
    "axes.labelcolor": INK2, "text.color": INK, "mathtext.fontset": "custom", "mathtext.rm": FONT,
    "mathtext.it": FONT + ":italic", "mathtext.bf": FONT + ":bold", "mathtext.cal": FONT + ":italic",
    "mathtext.sf": FONT, "mathtext.tt": FONT, "mathtext.fallback": "stix",
})
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
ax = fig.add_axes([0.075, 0.13, 0.625, 0.63])
ax.set_xlim(0, 1)
ax.set_ylim(0, 70)
ax.set_xticks(np.arange(0, 1.01, 0.2))
ax.set_yticks(np.arange(0, 71, 10))
ax.yaxis.grid(True, color=GRID, lw=1.0)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.tick_params(length=0, pad=6, labelsize=15)
ax.set_xlabel("Discount factor, $\\delta$  (how much the future counts)", fontsize=17, labelpad=8)
ax.set_ylabel("US\\$ million per year", fontsize=17, labelpad=8)
fig.text(0.04, 0.925, "Water for Watts: when is the exchange kept?", fontsize=26, weight="bold", va="center")
fig.text(0.712, 0.80, "Temptation today", fontsize=15, color=INK2, va="center")
ax.plot([0.02, 0.07], [65.5, 65.5], color=INK, lw=3)

sub = fig.text(0.04, 0.855, "", fontsize=19, va="center", animated=True)
legend = ax.text(0.085, 65.5, "", fontsize=17, va="center", animated=True)
curve, = ax.plot([], [], color=INK, lw=3, solid_capstyle="round", zorder=4, animated=True)
tip, = ax.plot([], [], marker="o", ms=9, color=INK, ls="none", zorder=5, animated=True)
ring, = ax.plot([], [], marker="o", ms=25, mfc="none", mec=INK, mew=2.2, ls="none", zorder=7, animated=True)
line, label, dot, drop, value = {}, {}, {}, {}, {}
for k in KEYS:
    line[k], = ax.plot([0, 1], [0, 0], color=COLOR[k], lw=2.6, ls=DASH[k], zorder=2, animated=True)
    label[k] = ax.text(1.015, 0, "", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=17,
                       linespacing=1.15, clip_on=False, animated=True)
    drop[k], = ax.plot([], [], color=INK2, lw=1.2, ls=(0, (2, 3)), zorder=1, animated=True)
    dot[k], = ax.plot([], [], marker="o", ms=11, mfc=COLOR[k], mec="white", mew=2, ls="none", zorder=6, animated=True)
    value[k] = ax.annotate("", xy=(0, 0), xytext=(-9, 6), textcoords="offset points", ha="right", va="bottom", fontsize=18,
                           weight="bold", zorder=8, animated=True, path_effects=[withStroke(linewidth=4, foreground="white")])
fig.canvas.draw()
background = fig.canvas.copy_from_bbox(fig.bbox)
XS = np.linspace(0, TOP, 400)


def draw(s):
    """Draw one frame and return it as an RGB array."""
    fig.canvas.restore_region(background)
    v = s["v"]
    xs = XS[XS <= s["dmax"]]
    curve.set_data(xs, xs / (1 - xs) * v)
    legend.set_text("Value of the future:  $\\delta$ / (1 − $\\delta$) × v,  with v = %.2f" % v)
    for k in KEYS:
        y = s["y"][k]
        d = threshold(y, v)                               # where the curve reaches this temptation
        line[k].set_ydata([y, y])
        line[k].set_alpha(s["line"][k])
        text = "%s: %s" % (NAME[k], num(y))
        if k == "DL" and s["parts"] > 1:
            text = "%s,\npaid in %d parts" % (NAME[k], s["parts"]) + (": %.1f" % y if s["settled"] else "")
        label[k].set_text(text)
        label[k].set_y(y)
        label[k].set_alpha(min(1.0, s["line"][k] * 1.6))
        shown = s["mark"][k] if d <= s["dmax"] else 0.0
        dot[k].set_data([d], [y])
        drop[k].set_data([d, d], [0, y])
        value[k].xy = (d, y)
        value[k].set_text("%.2f" % d)
        for artist in (dot[k], drop[k], value[k]):
            artist.set_alpha(shown)
    if s["ring"]:
        k = s["ring"]
        ring.set_data([threshold(s["y"][k], v)], [s["y"][k]])
    ring.set_alpha(s["ring_alpha"] if s["ring"] else 0.0)
    if s["tip"] and len(xs):
        tip.set_data([xs[-1]], [xs[-1] / (1 - xs[-1]) * v])
    else:
        tip.set_data([], [])
    sub.set_text(s["sub"])
    sub.set_alpha(s["sub_alpha"])
    for k in KEYS:
        ax.draw_artist(line[k])
        ax.draw_artist(drop[k])
    for artist in (curve, tip, *dot.values(), ring, *value.values(), *label.values(), legend):
        ax.draw_artist(artist)
    fig.draw_artist(sub)
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()


def encode(name, frames):
    """One finished file per scene: an .mp4 for the video and a lossless copy for the GIF."""
    mp4, raw = OUT / (name + ".part.mp4"), OUT / (name + ".part.mkv")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(mp4),
           "-c:v", "ffv1", "-pix_fmt", "bgr0", str(raw)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    count = 0
    for frame in frames:
        proc.stdin.write(frame.tobytes())
        count += 1
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed for " + name)
    mp4.rename(OUT / (name + ".mp4"))
    raw.rename(OUT / (name + ".mkv"))
    return count


def with_fade_to_start(states, first_frame, fade=15):
    """Draw the states; the last frames fade into the first frame so that the loop has no jump."""
    last = None
    for s in states:
        last = draw(s)
        yield last
    last = last.astype(float)
    for i in range(fade):
        a = (i + 1) / fade
        yield (last * (1 - a) + first_frame * a).astype(np.uint8)


if __name__ == "__main__":
    if "--stills" in sys.argv:                            # a few frames to look at before the full render
        r1, r2, r3 = list(scene_result1()), list(scene_result2()), list(scene_result3())
        for name, s in (("still_1_result1", r1[0]), ("still_2_sweep", r1[36 + 60 + 100]), ("still_3_result2", r2[-1]),
                        ("still_4_parts", r3[30 + 40]), ("still_5_result3", r3[-1])):
            plt.imsave(str(OUT / (name + ".png")), draw(s))
        sys.exit()
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed to write the video")
    poster = draw(state())
    total = encode("scene1", (draw(s) for s in scene_result1()))
    total += encode("scene2", (draw(s) for s in scene_result2()))
    total += encode("scene3", with_fade_to_start(scene_result3(), poster.astype(float)))
    for ext in ("mp4", "mkv"):                             # join the scenes without encoding again
        (OUT / "scenes.txt").write_text("".join("file 'scene%d.%s'\n" % (i, ext) for i in (1, 2, 3)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "scenes.txt"),
                        "-c", "copy", str(OUT / ("joined." + ext))], check=True)
    (OUT / "joined.mp4").rename(OUT / "thresholds.mp4")
    palette = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "joined.mkv")]
    subprocess.run(palette + ["-vf", "fps=15,palettegen=max_colors=64:stats_mode=diff", str(OUT / "palette.png")], check=True)
    subprocess.run(palette + ["-i", str(OUT / "palette.png"), "-lavfi", "fps=15[x];[x][1:v]paletteuse=dither=none",
                              "-loop", "0", str(OUT / "thresholds.gif")], check=True)
    for leftover in ("scene1", "scene2", "scene3"):
        (OUT / (leftover + ".mp4")).unlink()
        (OUT / (leftover + ".mkv")).unlink()
    for leftover in ("joined.mkv", "palette.png", "scenes.txt"):
        (OUT / leftover).unlink()
    print("saved output/thresholds.mp4 and output/thresholds.gif: %d frames, %.1f seconds" % (total, total / FPS))
