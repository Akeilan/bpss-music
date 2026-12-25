#!/bin/bash
# Music Player release checks, run on the release PC itself (Ubuntu 24.04; releases are 24.04
# only). Everything is relative to this repository; no chroots, no root.
#
#   tools/release.sh                  every engine suite and every UI test from source, the desktop-
#                                     theme run and the command walk (written to docs/command-walk.tsv),
#                                     then the .deb (into ../build beside the suite's other debs;
#                                     OUT=... overrides)
#   INSTALLED_ONLY=1 tools/release.sh the same against the installed package (install the candidate
#                                     first: sudo apt install ../build/bpss-music_V_all.deb)
#   XD=<display>                      the Xvfb display to use (default 96; started if not running)
#   UI_TESTS="..." / ENGINE="..."     run only these
#
# The tests never touch the desktop: they run on their own Xvfb display (DISPLAY is replaced,
# WAYLAND_DISPLAY dropped) with a private session bus and no printer (a fake lp, CUPS_SERVER
# pointed nowhere); sound goes to a fakesink and every
# internet service is a stand-in on 127.0.0.1.
#
# Not run here (each is printed as SKIP), because it needs root or systems this PC doesn't keep:
#   - installing the .deb over the last folio-chord and cleanly (dpkg, as root);
#   - X4-05, the suite's compare-release.sh against the app this replaces: it installs into a
#     chroot (/srv/jammy). It runs only when that exists or X405=1 is set (with OLD_SRC, PREV).
#   - the Wayland pass: the suite's tests/wl.sh needs weston, which isn't installed.
set -u
R="$(cd "$(dirname "$0")/.." && pwd)"
if [ -z "${RELEASE_PRIVATE_BUS:-}" ] && command -v dbus-run-session >/dev/null; then
  # a session bus of its own, and a runtime folder of its own for what that bus starts (portals,
  # keyring, gvfs), so nothing reaches the desktop's session
  RT="$(mktemp -d)"; chmod 700 "$RT"
  RELEASE_PRIVATE_BUS=1 XDG_RUNTIME_DIR="$RT" GIO_USE_VFS=local dbus-run-session -- bash "$0" "$@"; rc=$?
  rm -rf "$RT"; exit $rc
fi
XD=${XD:-96}
OUT="${OUT:-$(dirname "$R")/build}"
V=$(sed -n 's/^Version: //p' "$R/packaging/DEBIAN/control")
mkdir -p "$OUT"
unset WAYLAND_DISPLAY PRINTER LPDEST
# and never the printer: CUPS pointed nowhere, and lp/lpr/lpstat that only say what they were asked
SHIM="$(mktemp -d)"
for c in lp lpr lpstat; do printf '#!/bin/sh\necho "(test: %s $*)" >&2\nexit 0\n' "$c" > "$SHIM/$c"; chmod +x "$SHIM/$c"; done
export PATH="$SHIM:$PATH" CUPS_SERVER=/nonexistent/socket
DISPLAY=:$XD xdpyinfo >/dev/null 2>&1 || { rm -f /tmp/.X$XD-lock /tmp/.X11-unix/X$XD
  setsid -f Xvfb :$XD -screen 0 1600x1000x24 -nolisten tcp </dev/null >/dev/null 2>&1; sleep 1; }
export DISPLAY=:$XD BPSS_MUSIC_AUDIOSINK=fakesink
ENGINE=${ENGINE:-test_engine.py test_net.py test_more.py test_sharing.py test_cast.py test_backlog8.py test_backlog11.py test_video.py test_rename.py test_sr.py test_sr67.py}
UI=${UI_TESTS:-ui_library.py ui_play.py ui_net.py ui_cd.py ui_more.py ui_shared.py ui_cast.py ui_classic.py ui_backlog8.py ui_backlog11.py ui_video.py}
# C8-39: a suite that dies or never finishes prints nothing; say so instead of passing in silence
judge() {  # name: reads the suite's output on stdin
  out=$(cat); echo "$out" | grep -E '^FAIL|UI all|UI FAILS|Traceback|WALK|checks, |all passed'
  echo "$out" | grep -qE 'UI all passed|all passed|^[0-9]+ checks, 0 failed' || echo "FAIL $1 did not finish"
}
throwaway() {  # a HOME and XDG folders of its own for each suite, gone afterwards
  T="$(mktemp -d)"; mkdir -p "$T/home/.config"
  env HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_CACHE_HOME="$T/cache" XDG_DATA_HOME="$T/data" \
      XDG_STATE_HOME="$T/state" "$@"; rc=$?
  rm -rf "$T"; return $rc
}

if [ -n "${INSTALLED_ONLY:-}" ]; then
  have="$(dpkg-query -W -f='${Version}' bpss-music 2>/dev/null)"
  [ "$have" = "$V" ] && echo "installed: bpss-music $have" || echo "FAIL the installed bpss-music is '${have:-none}', not $V"
  echo "command: $(bpss-music --version 2>&1)"
  echo "== installed: engine"
  for t in $ENGINE; do
    echo "$t"; (cd "$R/tests" && throwaway env PYTHONPATH=/usr/lib/bpss-music timeout 900 python3 "$t" 2>&1) | judge "$t (installed)"
  done
  echo "== installed: ui"
  for u in $UI command_walk.py; do
    echo "$u"; (cd "$R/tests" && throwaway env UI_TIMEOUT=900 sh run_installed.sh "$R/tests/$u" 2>&1) | judge "$u (installed)"
  done
  echo "== installed: desktop themes"
  (cd "$R/tests" && UI_TIMEOUT=600 sh theme_run.sh run_installed.sh 2>&1) | grep -E '^--|^FAIL|UI all|Traceback'
  echo "SKIP the upgrade over folio-chord (needs root: dpkg)"
  echo "SKIP the Wayland pass (needs weston for the suite's tests/wl.sh)"
  exit 0
fi

echo "== engine"
for t in $ENGINE; do
  echo "$t"; (cd "$R" && throwaway timeout 900 python3 "tests/$t" 2>&1) | judge "$t"
done
echo "== ui (source)"
for u in $UI; do
  echo "$u"; (cd "$R" && throwaway env UI_TIMEOUT=600 sh tests/run_ui.sh "$u" 2>&1) | judge "$u"
done
echo "== X2-01 desktop themes"
(cd "$R" && UI_TIMEOUT=400 sh tests/theme_run.sh 2>&1) | grep -E '^--|^FAIL|UI all|Traceback'
echo "== walk"
WT="$(mktemp -d)"
(cd "$R" && throwaway env UI_TIMEOUT=900 WALK_OUT="$WT/walk.tsv" sh tests/run_ui.sh command_walk.py 2>&1) | grep -E 'WALK|^FAIL|Traceback|not available'
# a walk that hangs prints nothing at all, so say so rather than passing in silence
if [ -s "$WT/walk.tsv" ]; then mkdir -p "$R/docs"; cp "$WT/walk.tsv" "$R/docs/command-walk.tsv"; else echo "FAIL the command walk did not finish"; fi
rm -rf "$WT"
echo "== deb"
sh "$R/build-deb.sh" "$OUT" && ls -la "$OUT/bpss-music_${V}_all.deb"
echo "== X4-05: against the app it replaces"
if [ -d /srv/jammy ] || [ -n "${X405:-}" ]; then
  SUITE="${SUITE:-$(dirname "$R")/suite}"
  OLD_SRC=${OLD_SRC:?OLD_SRC: the source tree of the app it replaces} bash "$SUITE/tools/compare-release.sh" bpss-music "$R" \
    "$OUT/bpss-music_${V}_all.deb" ${PREV:-} || echo "X4-05 FAILED: this candidate shows less than the app it replaces"
else
  echo "SKIP X4-05 needs the suite's /srv/jammy chroot (set X405=1 to try anyway)"
fi
echo "== installed package"
echo "SKIP install the candidate (needs root), then: INSTALLED_ONLY=1 tools/release.sh"
echo "SKIP the upgrade over folio-chord (needs root: dpkg)"
echo "SKIP the Wayland pass (needs weston for the suite's tests/wl.sh)"
exit 0
