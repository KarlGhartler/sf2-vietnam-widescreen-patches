#!/usr/bin/env python3
"""
sf2v_patcher.py - widescreen / borderless / FOV patches for
Strike Fighters 2 Vietnam (Steam / ThirdWire build).

Python 3.6+, standard library only. Patch data lives in patches.json
(next to this script). See README.md and PATCHES.md.

Safety model
  * Every byte range of every selected patch is checked first. A range must
    equal either the ORIGINAL bytes (will be patched) or the PATCHED bytes
    (already applied, skipped). Anything else -> the tool refuses and changes
    nothing (not even the other files).
  * File sizes must match the supported build.
  * Before any write, every file that will change is copied into a new
    timestamped backup folder inside the game folder.
  * --restore puts the backed-up originals back.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP_PREFIX = "sf2v-patch-backup-"
EXE_NAME = "StrikeFighters2 Vietnam.exe"

PATCH_INFO = [
    ("ultrawide", "Ultrawide Options fix (Options screen no longer resets the aspect ratio to 16:9)"),
    ("nominimize", "No-minimize on focus loss (fixes the tiny/minimized window at startup)"),
    ("borderless", "Borderless windowed mode (fills the desktop resolution)"),
    ("fov", "FOV zoom keys (hold = / numpad + to widen, - / numpad - to zoom in; default MaxFOV 120)"),
]


def load_data():
    with open(os.path.join(HERE, "patches.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def native(rel):
    return os.path.join(*rel.split("/"))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_file(path):
    with open(path, "rb") as f:
        return f.read()


def classify(data, hunks_for_file):
    """Return (status, problems). status in applied/pending/mixed per hunk list."""
    pending, applied, bad = [], [], []
    for h in hunks_for_file:
        o = h["offset"]
        orig = bytes.fromhex(h["original"])
        pat = bytes.fromhex(h["patched"])
        cur = data[o:o + len(orig)]
        if cur == pat:
            applied.append(h)
        elif cur == orig:
            pending.append(h)
        else:
            bad.append((h, cur))
    return pending, applied, bad


def plan(game_dir, selected, data):
    """Check everything. Returns (per_file dict, errors list, notes list)."""
    errors, notes = [], []
    per_file = {}
    for name in selected:
        for h in data["patches"][name]:
            per_file.setdefault(h["file"], []).append((name, h))
    result = {}
    for rel, items in per_file.items():
        path = os.path.join(game_dir, native(rel))
        if not os.path.isfile(path):
            errors.append("Missing file: %s" % path)
            continue
        buf = read_file(path)
        info = data["files"][rel]
        if len(buf) != info["size"]:
            errors.append(
                "%s: size is %d bytes, expected %d. This is not the supported "
                "Steam/ThirdWire build of SF2 Vietnam (or the file was modified by "
                "something else). Refusing to touch it." % (rel, len(buf), info["size"]))
            continue
        stock = sha256(buf) == info["stock_sha256"]
        pending, applied, bad = classify(buf, [h for _, h in items])
        if bad:
            for h, cur in bad:
                errors.append(
                    "%s @ 0x%X: unexpected bytes %s (expected original %s or patched %s). "
                    "The file is not stock for this patch set; refusing." % (
                        rel, h["offset"], cur.hex(" ")[:48], h["original"][:24], h["patched"][:24]))
            continue
        result[rel] = {"path": path, "data": bytearray(buf), "pending": pending,
                       "applied": applied, "stock": stock}
    return result, errors, notes


def timestamp():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def do_apply(game_dir, selected, data, dry_run):
    result, errors, _ = plan(game_dir, selected, data)
    if errors:
        print("\nREFUSING TO PATCH - nothing was changed:")
        for e in errors:
            print("  - " + e)
        return 2
    todo = {rel: r for rel, r in result.items() if r["pending"]}
    for rel, r in result.items():
        if not r["pending"]:
            print("[skip] %s: selected patches already applied" % rel)
        else:
            print("[ok]   %s: %d range(s) to patch%s" % (
                rel, len(r["pending"]), " (stock SHA-256 matches)" if r["stock"] else ""))
    if not todo:
        print("\nNothing to do - everything selected is already patched.")
        return 0
    if dry_run:
        print("\nDry run: no files were changed.")
        return 0
    bdir = os.path.join(game_dir, BACKUP_PREFIX + timestamp())
    n = 1
    while os.path.exists(bdir):
        n += 1
        bdir = os.path.join(game_dir, BACKUP_PREFIX + timestamp() + "-%d" % n)
    # Backup all first, so a failure cannot leave us half-patched without backups.
    for rel, r in todo.items():
        dst = os.path.join(bdir, native(rel))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(r["path"], dst)
    print("\nBackup written to: " + bdir)
    for rel, r in todo.items():
        buf = r["data"]
        for h in r["pending"]:
            o = h["offset"]
            pat = bytes.fromhex(h["patched"])
            buf[o:o + len(pat)] = pat
        tmp = r["path"] + ".patching"
        with open(tmp, "wb") as f:
            f.write(buf)
        os.replace(tmp, r["path"])
        # verify
        _, _, bad = classify(read_file(r["path"]), r["pending"] + r["applied"])
        chk = classify(read_file(r["path"]), r["pending"])[0]
        if bad or chk:
            print("ERROR: verification failed for %s - restore with --restore" % rel)
            return 3
        print("[done] " + rel)
    print("\nPatched successfully. To undo: run again with --restore")
    return 0


def find_backups(game_dir):
    out = []
    for n in sorted(os.listdir(game_dir)):
        p = os.path.join(game_dir, n)
        if n.startswith(BACKUP_PREFIX) and os.path.isdir(p):
            out.append(p)
    return out


def do_restore(game_dir, data, which):
    backups = find_backups(game_dir)
    if which:
        cand = which if os.path.isabs(which) else os.path.join(game_dir, which)
        if not os.path.isdir(cand):
            print("Backup folder not found: " + cand)
            return 2
        backups = [cand]
    if not backups:
        print("No backups (%s*) found in %s" % (BACKUP_PREFIX, game_dir))
        return 2
    restored = 0
    for rel, info in data["files"].items():
        # oldest backup first = the original, un-patched file
        src = None
        for b in backups:
            p = os.path.join(b, native(rel))
            if os.path.isfile(p):
                src = p
                break
        if not src:
            continue
        buf = read_file(src)
        if sha256(buf) != info["stock_sha256"]:
            print("[warn] %s: backup %s is not the stock file (it was probably made after "
                  "other changes). Restoring it anyway." % (rel, os.path.dirname(src)))
        dst = os.path.join(game_dir, native(rel))
        shutil.copy2(src, dst)
        print("[restored] %s  <- %s" % (rel, src))
        restored += 1
    if not restored:
        print("Backups contained none of the patched files; nothing restored.")
        return 2
    print("\nRestored %d file(s)." % restored)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Patch Strike Fighters 2 Vietnam (Steam/ThirdWire build) for ultrawide, "
                    "borderless window and FOV zoom.")
    ap.add_argument("game_dir", nargs="?", default=".",
                    help='folder containing "%s" (default: current folder)' % EXE_NAME)
    for name, desc in PATCH_INFO:
        ap.add_argument("--" + name, action="store_true", help=desc)
    ap.add_argument("--all", action="store_true", help="apply all four patches")
    ap.add_argument("--restore", nargs="?", const="", metavar="BACKUP_FOLDER",
                    help="restore the original files from the backups (oldest backup of each "
                         "file, or the given backup folder)")
    ap.add_argument("--dry-run", action="store_true", help="check only; change nothing")
    args = ap.parse_args(argv)

    game_dir = os.path.abspath(args.game_dir.rstrip('"'))  # tolerate "C:\dir\" quoting on Windows
    if not os.path.isfile(os.path.join(game_dir, EXE_NAME)):
        print('"%s" not found in %s\nPass the Strike Fighters 2 folder as the first argument.' % (
            EXE_NAME, game_dir))
        return 2
    data = load_data()

    if args.restore is not None:
        return do_restore(game_dir, data, args.restore)

    selected = [n for n, _ in PATCH_INFO if args.all or getattr(args, n)]
    if not selected:
        ap.print_help()
        print("\nChoose at least one patch (or --all), or use --restore.")
        return 1
    print("Game folder: %s\nPatches: %s\n" % (game_dir, ", ".join(selected)))
    return do_apply(game_dir, selected, data, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
