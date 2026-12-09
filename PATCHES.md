# Patch tables (no Python needed)

Everything `sf2v_patcher.py` does is listed here, derived from `patches.json`. You can apply the same edits
by hand in any hex editor (HxD, ImHex, ...).

* **Offsets are 0-based FILE offsets, in hex** (not RVAs / virtual addresses).
* Check that the *Original* bytes are there before you change anything. If they are not, you do not have the
  supported build - stop.
* Overwrite (do not insert) the bytes, so the file size never changes. Back up the files first.
* The four patches never overlap, so you can apply any subset in any order.

## Supported files (stock)

| File (relative to the Strike Fighters 2 folder) | Size (bytes) | SHA-256 |
|---|---|---|
| `StrikeFighters2 Vietnam.exe` | 336704 | `36393c76c75ce88248fb8f0082ed1b35b073ebb86028b4296796ee30fdc0cb6a` |
| `Menu/OptionsScreen.dll` | 159744 | `a00d3f01c9fc54f21d9e6f02ee3547ebbc057a3c24360650fab8de006ad6b09c` |
| `Core/GraphicsEngineDX10.dll` | 490496 | `c4b734be7facfa866a774d8f7b89f5f6e218d7d2a5f6db8cd35f5b2db0df5012` |
| `Core/ViewManager.dll` | 219136 | `31b6fb82a5c4ec13a557b8bd4a0e295e6f9316d18142fcf0f722a46a73c5306c` |

## `--ultrawide` - Ultrawide Options fix

Touches: `Menu/OptionsScreen.dll` (helper function, call site, relocation table) and the exe.

### `Menu/OptionsScreen.dll` @ `0x184` (1 byte)

| Original | Patched |
|---|---|
| `78` | `8C` |

### `Menu/OptionsScreen.dll` @ `0x40C4` (79 bytes)

Original:
```
45 08 83 E8 00 74 38 83 E8 02 74 23 48 74 10 D9 05 70 E6 01 10 D9 5D 08 D9 45 08 5D C2 04 00 D9 05 6C E6 01 10 D9 5D 08 D9 45 08 5D C2 04 00 D9 05 68 E6 01 10 D9 5D 08 D9 45 08 5D C2 04 00 D9 05 64 E6 01 10 D9 5D 08 D9 45 08 5D C2 04 00
```
Patched:
```
41 58 83 F8 03 75 25 DB 41 10 DA 71 14 D9 05 6C E6 01 10 DE D9 DF E0 F6 C4 01 74 08 DB 41 10 DA 71 14 EB 27 D9 05 6C E6 01 10 EB 1F 85 C0 74 15 83 F8 02 74 08 D9 05 70 E6 01 10 EB 0E D9 05 68 E6 01 10 EB 06 D9 05 64 E6 01 10 5D C3 90 90
```

### `Menu/OptionsScreen.dll` @ `0x47AD` (45 bytes)

Original:
```
46 58 83 E8 00 74 20 83 E8 02 74 13 48 74 08 D9 05 70 E6 01 10 EB 16 D9 05 6C E6 01 10 EB 0E D9 05 68 E6 01 10 EB 06 D9 05 64 E6 01 10
```
Patched:
```
CE E8 0D F9 FF FF EB 25 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90 90
```

### `Menu/OptionsScreen.dll` @ `0x24EFE` (8 bytes)

| Original | Patched |
|---|---|
| `D5 3C E5 3C F5 3C 05 3D` | `00 00 00 00 00 00 00 00` |

### `Menu/OptionsScreen.dll` @ `0x24FA6` (8 bytes)

| Original | Patched |
|---|---|
| `BE 33 C6 33 CE 33 D6 33` | `00 00 00 00 00 00 00 00` |

### `Menu/OptionsScreen.dll` @ `0x26379` (17 bytes)

Original:
```
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```
Patched:
```
40 00 00 14 00 00 00 D3 3C EA 3C FB 3C 03 3D 0B 3D
```

### `StrikeFighters2 Vietnam.exe` @ `0x33AC` (6 bytes)

| Original | Patched |
|---|---|
| `D9 05 80 0A 43 00` | `D9 45 F0 90 90 90` |

## `--nominimize` - No-minimize on focus loss

Touches: The exe: the focus-loss handler's first byte `56` (push esi) becomes `C3` (ret).

### `StrikeFighters2 Vietnam.exe` @ `0x4B70` (1 byte)

| Original | Patched |
|---|---|
| `56` | `C3` |

## `--borderless` - Borderless windowed

Touches: `Core/GraphicsEngineDX10.dll` and the exe.

### `Core/GraphicsEngineDX10.dll` @ `0x21264` (1 byte)

| Original | Patched |
|---|---|
| `74` | `EB` |

### `Core/GraphicsEngineDX10.dll` @ `0x265B6` (3 bytes)

| Original | Patched |
|---|---|
| `0F 94 C1` | `B1 01 90` |

### `Core/GraphicsEngineDX10.dll` @ `0x2666D` (6 bytes)

| Original | Patched |
|---|---|
| `89 9D E8 FE FF FF` | `90 90 90 90 90 90` |

### `Core/GraphicsEngineDX10.dll` @ `0x26B93` (1 byte)

| Original | Patched |
|---|---|
| `74` | `EB` |

### `StrikeFighters2 Vietnam.exe` @ `0x6A4` (6 bytes)

| Original | Patched |
|---|---|
| `0F 85 F3 00 00 00` | `90 90 90 90 90 90` |

### `StrikeFighters2 Vietnam.exe` @ `0x780` (1 byte)

| Original | Patched |
|---|---|
| `08` | `00` |

## `--fov` - FOV zoom

Touches: `Core/ViewManager.dll`: a code cave that polls `GetAsyncKeyState`, default MaxFOV 60 -> 120, one branch changed, plus an added relocation block and bumped section sizes.

### `Core/ViewManager.dll` @ `0x18C` (1 byte)

| Original | Patched |
|---|---|
| `64` | `7C` |

### `Core/ViewManager.dll` @ `0x1E8` (2 bytes)

| Original | Patched |
|---|---|
| `6A 60` | `00 61` |

### `Core/ViewManager.dll` @ `0x210` (1 byte)

| Original | Patched |
|---|---|
| `4C` | `81` |

### `Core/ViewManager.dll` @ `0x238` (1 byte)

| Original | Patched |
|---|---|
| `40` | `44` |

### `Core/ViewManager.dll` @ `0x8BB0` (7 bytes)

| Original | Patched |
|---|---|
| `55 8B EC 83 EC 0C 56` | `E9 B5 D8 01 00 90 90` |

### `Core/ViewManager.dll` @ `0x8C62` (1 byte)

| Original | Patched |
|---|---|
| `74` | `EB` |

### `Core/ViewManager.dll` @ `0x2646A` (150 bytes)

Original:
```
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```
Patched:
```
60 83 3D 40 77 03 10 00 75 24 68 4C 31 03 10 FF 15 84 80 02 10 85 C0 74 22 68 64 31 03 10 50 FF 15 90 80 02 10 85 C0 74 12 A3 40 77 03 10 A1 40 77 03 10 89 C3 8B 7C 24 18 EB 0D 61 55 8B EC 83 EC 0C 56 E9 05 27 FE FF 31 C9 BE 78 31 03 10 0F B6 16 84 D2 74 11 51 52 FF D3 59 F6 C4 80 74 03 8A 4E 01 46 46 EB E8 E3 D2 8B 47 0C 81 48 24 00 00 40 00 D9 87 B4 00 00 00 68 00 00 00 3F 80 F9 01 75 05 D8 04 24 EB 03 D8 24 24 83 C4 04 D9 9F B4 00 00 00 EB A5
```

### `Core/ViewManager.dll` @ `0x27112` (1 byte)

| Original | Patched |
|---|---|
| `70` | `F0` |

### `Core/ViewManager.dll` @ `0x3174C` (52 bytes)

Original:
```
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```
Patched:
```
75 00 73 00 65 00 72 00 33 00 32 00 2E 00 64 00 6C 00 6C 00 00 00 00 00 47 65 74 41 73 79 6E 63 4B 65 79 53 74 61 74 65 00 00 00 00 BD 02 6D 02 BB 01 6B 01
```

### `Core/ViewManager.dll` @ `0x34B65` (23 bytes)

Original:
```
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```
Patched:
```
70 02 00 18 00 00 00 6D 30 75 30 7B 30 84 30 8B 30 94 30 99 30 B5 30
```
