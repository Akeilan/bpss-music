"""Fetching from the internet for radio and podcasts: plain HTTPS GETs with Music Player's name as
the user agent, nothing else sent. Runs off the main thread (in_thread)."""
import json
import threading
import urllib.parse
import urllib.request

from . import VERSION

AGENT = "BpssChord/%s" % VERSION
TIMEOUT = 20
WEB = ("http", "https")
FETCH_LIMIT = 10 * 1000 * 1000          # a feed, a directory's answer, a picture (SR-67)
DOWNLOAD_LIMIT = 2 * 1000 * 1000 * 1000   # one episode (SR-67)
SPACE_MARGIN = 64 * 1000 * 1000         # left free on the disk after a download


class NotWeb(ValueError):
    """An address that isn't on the web (file:, ftp:, data: ...): never fetched (SR-67)."""


def check_web(url_):
    scheme = urllib.parse.urlsplit(url_ or "").scheme.lower()
    if scheme not in WEB:
        raise NotWeb("only web addresses (http:// or https://) can be used, not “%s”" % ((url_ or "")[:80]))
    return url_


class _Redirects(urllib.request.HTTPRedirectHandler):
    """Remembers where a permanent redirect (301, 308) led, so a podcast feed that has moved can
    be kept at its new address (C8-32)."""

    def __init__(self):
        self.moved_to = None

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_web(newurl)       # a redirect to a file on this computer, or to ftp:, is refused (SR-67)
        if code in (301, 308):
            self.moved_to = newurl
        return super().redirect_request(req, fp, code, msg, headers, newurl)

    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302


def _too_big(limit):
    return TooLarge("it is larger than %d MB, more than a podcast feed or a picture should be" % (limit // 1000000))


def _read_capped(r, limit):
    """The reply's body, never more than limit bytes of it kept (SR-67)."""
    try:
        if int(r.headers.get("Content-Length") or 0) > limit:
            raise _too_big(limit)
    except ValueError:
        pass
    out = bytearray()
    while True:
        b = r.read(65536)
        if not b:
            return bytes(out)
        out += b
        if len(out) > limit:
            raise _too_big(limit)


def fetch(url, headers=None, timeout=TIMEOUT, limit=FETCH_LIMIT):
    """(body, the address it has permanently moved to or None). A compressed reply is unpacked.
    Only web addresses, also after a redirect; at most limit bytes, packed or unpacked (SR-67)."""
    check_web(url)
    h = {"User-Agent": AGENT, "Accept": "*/*", "Accept-Encoding": "gzip"}
    h.update(headers or {})
    red = _Redirects()
    opener = urllib.request.build_opener(red)
    req = urllib.request.Request(url, headers=h)
    with opener.open(req, timeout=timeout) as r:
        check_web(r.geturl())
        data = _read_capped(r, limit)
        enc = (r.headers.get("Content-Encoding") or "").lower()
    if enc == "gzip" or data[:2] == b"\x1f\x8b":
        import zlib
        try:
            z = zlib.decompressobj(16 + zlib.MAX_WBITS)
            out = z.decompress(data, limit + 1)
            if len(out) > limit:
                raise _too_big(limit)
            data = out
        except zlib.error:
            pass
    return data, red.moved_to


def get(url, headers=None, timeout=TIMEOUT):
    return fetch(url, headers, timeout)[0]


def explain(e):
    """An error from the network in words a person can act on (C8-33)."""
    import socket
    import urllib.error
    import xml.etree.ElementTree as ET
    if isinstance(e, urllib.error.HTTPError):
        return {404: "the address wasn't found there (404)", 403: "the site refused (403)", 401: "the site asks for a sign-in",
                410: "it has been taken down (410)", 429: "the site asks to wait before trying again"}.get(
                    e.code, "the site answered with an error (%d)" % e.code)
    reason = getattr(e, "reason", e)
    if isinstance(reason, socket.gaierror):
        return "the address couldn't be found; check the internet connection"
    if isinstance(reason, ConnectionRefusedError):
        return "nothing answered there; check the internet connection"
    if isinstance(reason, (socket.timeout, TimeoutError)) or "timed out" in str(reason):
        return "it took too long to answer; try again later"
    if isinstance(reason, OSError) and getattr(reason, "errno", None) in (101, 113):
        return "this computer isn't connected to the internet"
    if "CERTIFICATE" in str(reason).upper():
        return "the site's security certificate isn't valid"
    if isinstance(e, ET.ParseError):
        return "the address doesn't lead to a podcast feed"
    if isinstance(e, (IncompleteDownload, NotWeb)):
        return str(e)
    return str(e)


class IncompleteDownload(OSError):
    pass


class TooLarge(IncompleteDownload):
    """More than the limit for what was asked for (SR-67)."""


def get_json(url, headers=None, timeout=TIMEOUT):
    return json.loads(get(url, headers, timeout).decode("utf-8", "replace"))


def url(base, path, **params):
    q = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    return base.rstrip("/") + path + ("?" + q if q else "")


def download(url_, dest, progress=None, stop=None, headers=None, limit=DOWNLOAD_LIMIT):
    """Save url_ to dest (through a .part file beside it). progress(done, total). Only web
    addresses, also after a redirect; never more than limit bytes, nor more than the disk can
    take with SPACE_MARGIN left over (SR-67)."""
    import os
    check_web(url_)
    h = {"User-Agent": AGENT}
    h.update(headers or {})
    req = urllib.request.Request(url_, headers=h)
    part = dest + ".part"
    try:
        return _download(req, dest, part, progress, stop, limit)
    except BaseException:
        if os.path.exists(part):
            os.remove(part)
        raise


def _free_space(folder):
    import shutil
    try:
        return shutil.disk_usage(folder).free
    except OSError:
        return None


def _download(req, dest, part, progress, stop, limit=DOWNLOAD_LIMIT):
    import os
    opener = urllib.request.build_opener(_Redirects())
    with opener.open(req, timeout=TIMEOUT) as r:
        check_web(r.geturl())
        if (r.headers.get("Content-Type") or "").lower().startswith("text/html"):
            raise IncompleteDownload("the site sent a web page instead of the episode (it may ask you to sign in)")
        try:
            total = int(r.headers.get("Content-Length") or 0)
        except ValueError:
            total = 0
        if total > limit:
            raise TooLarge("the episode is %.1f GB, more than the %.0f GB an episode may be" % (total / 1e9, limit / 1e9))
        folder = os.path.dirname(os.path.abspath(dest))
        free = _free_space(folder)
        if total and free is not None and free - total < SPACE_MARGIN:
            raise IncompleteDownload("there isn't room for it: the episode is %.0f MB and %.0f MB is free"
                                     % (total / 1e6, free / 1e6))
        done = 0
        look_at = 0
        with open(part, "wb") as f:
            while True:
                if stop and stop():
                    f.close()
                    os.remove(part)
                    return False
                b = r.read(65536)
                if not b:
                    break
                done += len(b)
                if done > limit:
                    raise TooLarge("the episode went on past %.0f GB, more than an episode may be; it was stopped"
                                   % (limit / 1e9))
                if not total and done >= look_at:
                    # no size given: the disk is looked at as it fills, every 64 MB
                    look_at = done + 64 * 1000 * 1000
                    free = _free_space(folder)
                    if free is not None and free < SPACE_MARGIN:
                        raise IncompleteDownload("the disk is full; the download was stopped")
                f.write(b)
                if progress:
                    progress(done, total)
    if total and done < total:
        # the connection ended early: a cut-off file is not a download (C8-07)
        os.remove(part)
        raise IncompleteDownload("the download stopped after %.1f of %.1f MB; try again" % (done / 1e6, total / 1e6))
    os.replace(part, dest)
    return True


def in_thread(work, done=None, error=None):
    """Run work() on a thread; done(result) or error(exception) on the main loop."""
    from gi.repository import GLib

    def run():
        try:
            res = work()
        except Exception as e:      # noqa: BLE001
            err = e
            if error:
                GLib.idle_add(lambda: (error(err), False)[1])
            return
        if done:
            GLib.idle_add(lambda: (done(res), False)[1])
    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t
