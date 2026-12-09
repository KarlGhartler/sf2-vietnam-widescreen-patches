# Strike Fighters 2 Vietnam - widescreen patches

Small binary patches for **Strike Fighters 2 Vietnam** (the Steam / ThirdWire build) that make it behave on
ultrawide monitors:

| Patch | Flag | What it does |
|---|---|---|
| Ultrawide Options fix | `--ultrawide` | Stops the Options screen from resetting your aspect ratio to 16:9 every time you open it or change a setting. |
| No-minimize on focus loss | `--nominimize` | Stops the game from shrinking itself to a tiny minimized window when it loses focus (for example while Steam or another app grabs focus during startup). |
| Borderless windowed | `--borderless` | Runs the game in a borderless window that fills the desktop, so alt-tab works and there is no mode switch. |
| FOV zoom | `--fov` | Hold a key to widen or narrow the field of view in flight. Default max FOV raised from 60 to 120 degrees. |

Use `--all` to apply all four. The patches don't overlap, so any combination works.

> **Unofficial.** This project is not made, endorsed or supported by Third Wire Productions or Steam. It contains
> **no game files** - you need your own legitimate copy of Strike Fighters 2 Vietnam. Binary patching can break
> things: **back up your game folder first** (the patcher also makes its own backups). Use at your own risk.

## Why these are needed

* **Ultrawide.** The Options screen stores the aspect ratio when it opens. In the stock code any ratio wider than
  about 1.68 (16:10) is saved as `1.777778` (16:9), so even if `Options.ini` says `AspectRatio=2.370370`, merely
  visiting Options flattens it back to 16:9. The patch rewrites a small unused helper in `Menu\OptionsScreen.dll` to
  return the real ratio whenever it is wider than 16:9, and redirects the aspect-saving call to it. The exe gets a
  matching one-instruction change where it reads the ratio.
* **Minimize on focus loss.** The game minimizes itself whenever it loses focus, including during startup. With the
  borderless/ultrawide setup this showed up as a tiny window. The patch turns the minimize handler into an immediate
  return.
* **Borderless windowed** and **FOV zoom** are small changes to `Core\GraphicsEngineDX10.dll`, `Core\ViewManager.dll`
  and the exe. See [PATCHES.md](PATCHES.md) for the exact bytes.

## Target build

Only the stock files with these sizes and SHA-256 hashes are supported:

| File | Size |
|---|---|
| `StrikeFighters2 Vietnam.exe` | 336704 |
| `Menu\OptionsScreen.dll` | 159744 |
| `Core\GraphicsEngineDX10.dll` | 490496 |
| `Core\ViewManager.dll` | 219136 |

(Hashes are in [PATCHES.md](PATCHES.md).) If a file is a different size, or the bytes at a patch location aren't the
expected original (or already-patched) bytes, the patcher refuses and changes nothing. Other editions (the retail
disc build, other Strike Fighters 2 expansions, Project 1, etc.) are not supported - their code differs.

## Install

1. Close the game. Make your own copy of the whole `Strike Fighters 2` folder as a precaution.
2. Install [Python 3](https://www.python.org/downloads/) (3.6 or newer; nothing else needed).
3. Download this repository and run, with the path to your `Strike Fighters 2` folder (the one that contains
   `StrikeFighters2 Vietnam.exe`):

```
python sf2v_patcher.py "K:\Program Files (x86)\ThirdWire\Strike Fighters 2" --all
```

   Or pick patches: `--ultrawide --nominimize --borderless --fov`. Add `--dry-run` to only check the files.

   **Windows shortcut:** `apply_patches.bat "C:\path\to\Strike Fighters 2" --all`, or drag the game folder onto
   `apply_patches.bat` to apply everything.

4. Set your resolution and aspect ratio the way you normally would (the author tested 2560x1080 with
   `AspectRatio=2.370370` in `Options.ini`, i.e. width / height). For borderless mode use your desktop resolution.

What the patcher does: checks every patch location first; skips patches already applied (safe to re-run); copies
every file it is about to change into `sf2v-patch-backup-<date>-<time>` inside the game folder; then writes the
patches and verifies them.

No Python? Apply the edits with a hex editor using the tables in [PATCHES.md](PATCHES.md).

## Undo

```
python sf2v_patcher.py "C:\path\to\Strike Fighters 2" --restore
```

This copies the originals back from the oldest backup of each file. You can also name a specific backup folder
(`--restore sf2v-patch-backup-20261208-211057`), or just copy the files from a backup folder back by hand.
Verifying the game files in Steam also restores the stock files.

## FOV keys

Hold the key in a flight view:

| Key | Effect |
|---|---|
| `=` or numpad `+` | widen the field of view (up to 120 degrees) |
| `-` or numpad `-` | zoom in (narrow the field of view) |

## Known limits

* Tested at **2560x1080** only (the patch should work for other ratios wider than 16:9, but that is untested).
* Tested by launching the game executable directly. **Launching through Steam has not been confirmed yet.**
  Steam updating the game will overwrite the patched files; just run the patcher again (a new build with different
  bytes will be refused rather than corrupted).
* The patches are binary edits to closed-source files. They only make the minimal edits described in
  [PATCHES.md](PATCHES.md); other bugs or limits of the original game remain.
* Mods that replace `OptionsScreen.dll`, `GraphicsEngineDX10.dll`, `ViewManager.dll` or the exe will make the
  patcher refuse.

## Files

* `sf2v_patcher.py` - the patcher (Python 3, standard library only)
* `apply_patches.bat` - Windows wrapper
* `patches.json` - the patch data (offsets, original and patched bytes, stock sizes and hashes)
* `PATCHES.md` - the same data as human-readable hex tables

## Credits and license

The approach follows the author's earlier ultrawide fix for Strike Fighters 2: First Eagles 2, adapted to the
Vietnam build.

Strike Fighters 2 is the property of Third Wire Productions. Released under the [MIT License](LICENSE) (this
covers the patcher and patch data only, not the game).
