"""SR-67: podcast feeds and episodes come only from the web (http, https — never a file on this
computer, not even by a redirect), a feed is at most 10 MB (packed or unpacked), an episode at
most 2 GB and never more than the disk has room for, and a download goes through a .part file
that is gone if it is refused or stopped. Against a stand-in web server on 127.0.0.1."""
import gzip
import http.server
import os
import shutil
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "app"))
sys.path.insert(0, HERE)
T = tempfile.mkdtemp(prefix="music_sr67_")
os.environ["HOME"] = os.path.join(T, "home")
os.environ["XDG_CONFIG_HOME"] = os.path.join(T, "home", ".config")
os.environ["XDG_DATA_HOME"] = os.path.join(T, "home", ".local", "share")
os.environ["XDG_CACHE_HOME"] = os.path.join(T, "cache")
from bpss_music import library as L, net, podcasts as P  # noqa: E402

NotWeb = getattr(net, "NotWeb", Exception)
TooLarge = getattr(net, "TooLarge", Exception)
if not hasattr(net, "FETCH_LIMIT"):
    net.FETCH_LIMIT = net.DOWNLOAD_LIMIT = None
if not hasattr(net, "_free_space"):
    net._free_space = None
FAILS = []
N = [0]


def check(ok, what, info=None):
    N[0] += 1
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or info is None else "  -- %r" % (info,)))
    sys.stdout.flush()
    if not ok:
        FAILS.append(what)


SECRET = os.path.join(T, "secret.txt")
open(SECRET, "w").write("not for the internet")
FEED_ITEM = ("<item><title>Ep %d</title><guid>g%d</guid><enclosure url='%s' type='audio/mpeg' length='10'/></item>")


def feed(items, pad=0):
    return ("<?xml version='1.0'?><rss version='2.0'><channel><title>Show</title>%s%s</channel></rss>"
            % ("".join(items), "<!--%s-->" % ("x" * pad) if pad else "")).encode()


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype="application/rss+xml", extra=()):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = self.path
        base = "http://127.0.0.1:%d" % self.server.server_port
        if p == "/feed":
            self.send(feed([FEED_ITEM % (1, 1, base + "/ep.mp3"), FEED_ITEM % (2, 2, "file://" + SECRET),
                            FEED_ITEM % (3, 3, "ftp://example.com/ep.mp3")]))
        elif p == "/big":
            self.send(feed([], pad=11 * 1000 * 1000))
        elif p == "/big-nolength":
            body = feed([], pad=11 * 1000 * 1000)
            self.send_response(200)
            self.send_header("Content-Type", "application/rss+xml")
            self.end_headers()
            self.wfile.write(body)
            self.close_connection = True
        elif p == "/bomb":
            # 60 kB on the wire, 60 MB unpacked
            self.send(gzip.compress(feed([], pad=60 * 1000 * 1000)), extra=[("Content-Encoding", "gzip")])
        elif p == "/to-file":
            self.send_response(302)
            self.send_header("Location", "file://" + SECRET)
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif p == "/ep.mp3":
            self.send(b"ID3" + b"\0" * 5000, "audio/mpeg")
        elif p == "/huge.mp3":
            # says 3 GB, sends nothing of it
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(3 * 1000 * 1000 * 1000))
            self.end_headers()
            self.close_connection = True
        elif p == "/endless.mp3":
            # no length given, and more than the (test's) limit
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.end_headers()
            try:
                for _ in range(64):
                    self.wfile.write(b"\0" * 65536)
            except OSError:
                pass
            self.close_connection = True
        else:
            self.send_response(404)
            self.end_headers()


class Quiet(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass        # a refused download hangs up on the server: that is the point


srv = Quiet(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_port


def refused(fn, kind=Exception):
    try:
        fn()
    except kind as e:
        return str(e) or True
    return False


def parts(folder):
    return [f for f in os.listdir(folder) if f.endswith(".part")] if os.path.isdir(folder) else []


# ---------------------------------------------------------------- only the web
r = refused(lambda: net.fetch("file://" + SECRET), NotWeb)
check(r, "a file:// feed address is refused, not read", r)
r = refused(lambda: net.get("data:text/plain,hello"), NotWeb)
check(r, "so is a data: address", r)
r = refused(lambda: net.fetch(B + "/to-file"))
check(r, "a web feed that redirects to a file:// address is refused", r)
D = os.path.join(T, "dl")
os.makedirs(D)
r = refused(lambda: net.download("file://" + SECRET, os.path.join(D, "a.mp3")), NotWeb)
check(r and not os.path.exists(os.path.join(D, "a.mp3")), "an episode at a file:// address isn't copied", r)
r = refused(lambda: net.download(B + "/to-file", os.path.join(D, "b.mp3")))
check(r and not os.path.exists(os.path.join(D, "b.mp3")) and not parts(D), "nor one that redirects to a file", r)
show, eps = P.parse_feed(feed([FEED_ITEM % (1, 1, B + "/ep.mp3"), FEED_ITEM % (2, 2, "file://" + SECRET),
                               FEED_ITEM % (3, 3, "/etc/passwd")]))
check([e["url"] for e in eps] == [B + "/ep.mp3"], "a feed's episodes that aren't on the web are left out",
      [e["url"] for e in eps])
lib = L.Library(os.path.join(T, "lib.db"))
pods = P.Podcasts(lib, os.path.join(T, "Podcasts"))
r = refused(lambda: pods.subscribe("file://" + SECRET), NotWeb)
check(r and not pods.shows(), "subscribing to a file:// address is refused", r)
pid = pods.subscribe(B + "/feed")
check([e["url"] for e in pods.episodes(pid)] == [B + "/ep.mp3"], "subscribing to a web feed keeps only its web episodes",
      [e["url"] for e in pods.episodes(pid)])
f = pods.download(pods.episodes(pid)[0]["id"])
check(f and os.path.getsize(f) == 5003 and not parts(os.path.dirname(f)), "and its episode downloads as before",
      f and os.path.getsize(f))
check(net.explain(NotWeb("only web addresses")) == "only web addresses", "the refusal is said in words")

# ---------------------------------------------------------------- the feed's size
r = refused(lambda: net.fetch(B + "/big"), TooLarge)
check(r, "an 11 MB feed is refused (it says its length)", r)
r = refused(lambda: net.fetch(B + "/big-nolength"), TooLarge)
check(r, "and when it doesn't say its length, reading stops past 10 MB", r)
r = refused(lambda: net.fetch(B + "/bomb"), TooLarge)
check(r, "a packed feed that unpacks to 60 MB is refused", r)
check(len(net.fetch(B + "/feed")[0]) > 100, "an ordinary feed is read")
check(net.FETCH_LIMIT == 10 * 1000 * 1000 and net.DOWNLOAD_LIMIT == 2 * 1000 * 1000 * 1000,
      "the limits: 10 MB a feed, 2 GB an episode", (net.FETCH_LIMIT, net.DOWNLOAD_LIMIT))

# ---------------------------------------------------------------- the episode's size and the disk
dest = os.path.join(D, "huge.mp3")
r = refused(lambda: net.download(B + "/huge.mp3", dest), TooLarge)
check(r and not os.path.exists(dest) and not parts(D), "an episode that says it is 3 GB isn't started", r)
dest = os.path.join(D, "endless.mp3")
r = refused(lambda: net.download(B + "/endless.mp3", dest, limit=1000000), TooLarge)
check(r and not os.path.exists(dest) and not parts(D),
      "one that doesn't say its size is stopped at the limit, and its .part is removed", (r, os.listdir(D)))
keep = net._free_space
net._free_space = lambda folder: 3000          # a full disk
dest = os.path.join(D, "nofit.mp3")
r = refused(lambda: net.download(B + "/ep.mp3", dest))
check(r and "room" in str(r) and not os.path.exists(dest) and not parts(D), "an episode the disk has no room for isn't started", r)
dest = os.path.join(D, "nofit2.mp3")
r = refused(lambda: net.download(B + "/endless.mp3", dest))
check(r and "full" in str(r) and not os.path.exists(dest) and not parts(D),
      "one of no stated size stops when the disk is full", (r, os.listdir(D)))
net._free_space = keep

srv.shutdown()
shutil.rmtree(T, ignore_errors=True)
print("%d checks, %d failed" % (N[0], len(FAILS)))
print("all passed" if not FAILS else "FAILED")
sys.exit(1 if FAILS else 0)
