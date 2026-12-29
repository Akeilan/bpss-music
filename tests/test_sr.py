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

# ---------------------------------------------------------------- stress-test hardening
from bpss_music import cast, library as libmod, podcasts, radio, sharing, skin  # noqa: E402
import http.client  # noqa: E402
import zipfile  # noqa: E402

secret_xml = os.path.join(TMP, "device.xml")
with open(secret_xml, "w") as f:
    f.write('<root><friendlyName>SECRET</friendlyName><service><serviceType>urn:schemas-upnp-org:service:AVTransport:1</serviceType><controlURL>/av</controlURL></service></root>')
check(cast.describe("file://" + secret_xml) is None, "cast.describe refuses file:// URLs")
check(cast.soap("file://" + secret_xml, cast.AVTRANSPORT, "Play", []) is None, "cast.soap refuses file:// URLs")

try:
    radio.resolve("file://" + secret_xml, look_inside=False)
    res_ok = True
except Exception:
    res_ok = False
check(res_ok and radio.resolve("file://" + secret_xml, look_inside=True) == "file://" + secret_xml,
      "radio.resolve skips non-web URLs")

zp = os.path.join(TMP, "bomb.wsz")
with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr("viscolor.txt", b"0 0 0\n" * 400000)  # > 1 MiB uncompressed
with zipfile.ZipFile(zp) as z:
    try:
        skin._read_capped(z, "viscolor.txt", skin.MAX_TEXT_BYTES)
        capped = False
    except ValueError:
        capped = True
check(capped, "skin._read_capped refuses oversized .wsz entries")

sk = skin.load_wsz(zp)
check(sk.vis == skin.own_skin().vis, "skin.load_wsz ignores oversized viscolor.txt safely")

lib = libmod.Library(os.path.join(TMP, "lib.db"))
pods = podcasts.Podcasts(lib, os.path.join(TMP, "pods"))
pid = pods.subscribe("https://example.invalid/feed.xml",
                     data=b'<rss><channel><title>T</title><item><title>E</title><guid>g1</guid><enclosure url="https://example.invalid/ep.mp3#foo.exe" type="audio/mpeg"/></item></channel></rss>')
ep = pods.episodes(pid)[0]
check(pods.file_for(ep).endswith(".mp3"), "podcasts.file_for ignores URL fragment in extension", pods.file_for(ep))

# HEAD /bpss/art/<id> returns headers with no body
art_song = os.path.join(TMP, "art.flac")
mkaudio.tone(art_song, 1.0, 440)
tags.set_artwork(art_song, open(os.path.join(HERE, "art.png"), "rb").read(), "image/png")
lib.add_file(art_song)
tid = lib.tracks()[0]["id"]
sh = sharing.Share(lib, port=0, host="127.0.0.1")
port = sh.start()
try:
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.request("HEAD", "/bpss/art/%d" % tid)
    r = c.getresponse()
    body = r.read()
    cl = int(r.getheader("Content-Length") or "0")
    check(r.status == 200 and cl > 0 and body == b"", "HEAD /bpss/art returns no body", (r.status, cl, len(body)))
    c.close()
finally:
    sh.stop()

print("%d checks, %d failed" % (N[0], len(FAILS)))
print("all passed" if not FAILS else "FAILED")
sys.stdout.flush()
sys.exit(1 if FAILS else 0)
