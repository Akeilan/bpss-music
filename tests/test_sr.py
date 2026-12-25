"""Fixes from the review (SR-nn): the launcher, CD imports."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, "..", "app"))
sys.path.insert(0, APP)
sys.path.insert(0, HERE)
TMP = tempfile.mkdtemp(prefix="chord-sr-")

FAILS = []
N = [0]


def check(ok, what, info=None):
    N[0] += 1
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or info is None else "  -- %r" % (info,)))
    sys.stdout.flush()
    if not ok:
        FAILS.append(what)


# ---------------------------------------------------------------- SR-25 the launcher
# a bpss_music (or gi) planted in the folder Music Player is started from never runs
with open(os.path.join(HERE, "..", "packaging", "root", "usr", "bin", "bpss-music")) as f:
    text = f.read().replace("/usr/lib/bpss-music", APP)
launcher = os.path.join(TMP, "launcher")
with open(launcher, "w") as f:
    f.write(text)
cwd = os.path.join(TMP, "planted")
os.makedirs(os.path.join(cwd, "bpss_music"))
mark = os.path.join(TMP, "planted-ran")
open(os.path.join(cwd, "bpss_music", "__init__.py"), "w").close()
for p in (os.path.join(cwd, "bpss_music", "__main__.py"), os.path.join(cwd, "gi.py")):
    with open(p, "w") as f:
        f.write("open(%r, 'w').write('x')\n" % mark)
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "BPSS_PYTHON")}
env.update(XDG_CONFIG_HOME=os.path.join(TMP, "config"), XDG_CACHE_HOME=os.path.join(TMP, "cache"))
p = subprocess.run(["sh", launcher, "--help"], cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
check(not os.path.exists(mark) and b"Usage" in p.stdout,
      "SR-25: the launcher ignores modules in the folder it's started from", (os.path.exists(mark), p.stdout[-200:], p.stderr[-300:]))

# ---------------------------------------------------------------- SR-43 CD imports never overwrite
os.environ["XDG_CONFIG_HOME"] = os.path.join(TMP, "config")
import gi  # noqa: E402
gi.require_version("Gst", "1.0")
from gi.repository import Gst  # noqa: E402
Gst.init(None)
import mkaudio  # noqa: E402
from bpss_music import cd, tags  # noqa: E402
discs = []
for k, freq in enumerate((262, 523)):            # two untitled discs: both "Unknown Artist/Unknown Album/01 Track 1"
    d = os.path.join(TMP, "disc%d" % k)
    os.makedirs(d)
    mkaudio.tone(os.path.join(d, "track01.wav"), 1.0 + k, freq)
    discs.append("fake:" + d)
media = os.path.join(TMP, "Media")
info = {"tracks": [], "lengths": [1.0]}
made = []
for dev in discs + [discs[0]]:
    dest = cd.dest_path(media, info, 1, "FLAC")
    p = cd.rip(dev, 1, dest, "FLAC")
    made.append(p)
want = [os.path.join(media, "Unknown Artist", "Unknown Album", n) for n in ("01 Track 1.flac", "01 Track 1 (2).flac", "01 Track 1 (3).flac")]
check(made == want and all(os.path.exists(p) for p in want), "SR-43: a second and third import of the same name are numbered", made)
durs = [round(tags.read(p)["duration"], 1) for p in want if os.path.exists(p)]
check(durs == [1.0, 2.0, 1.0], "SR-43: each import keeps its own sound, none written over", durs)
check(not [f for f in os.listdir(os.path.dirname(want[0])) if f.endswith(".part")], "SR-43: no .part files left")
long = cd.dest_path(media, {"tracks": [{"title": "曲" * 200}]}, 1, "FLAC")
os.makedirs(os.path.dirname(long), exist_ok=True)
open(long, "w").close()
nxt = cd.free_path(long)
check(nxt != long and nxt.endswith(" (2).flac") and len((os.path.basename(nxt) + ".part").encode()) <= 255,
      "SR-43: a numbered long name still fits, with its .part", (os.path.basename(nxt)[-20:], len(os.path.basename(nxt).encode())))
check(cd.free_path(os.path.join(media, "new.flac")) == os.path.join(media, "new.flac"), "SR-43: a free name stays as it is")

print("%d checks, %d failed" % (N[0], len(FAILS)))
print("all passed" if not FAILS else "FAILED")
sys.stdout.flush()
sys.exit(1 if FAILS else 0)
