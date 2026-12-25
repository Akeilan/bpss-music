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

print("%d checks, %d failed" % (N[0], len(FAILS)))
print("all passed" if not FAILS else "FAILED")
sys.stdout.flush()
sys.exit(1 if FAILS else 0)
