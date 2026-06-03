# pygamesbot — API Reference

## Import

```python
import pygamesbot as bot
from pygamesbot.games import roblox   # Roblox addon
```

---

## CoordMode — coordinate spaces

`bot.options.coord_mode` controls which coordinate space is used by **all**
mouse, image, and `region` parameters. This mirrors AHK's `CoordMode`
directive exactly.

```python
from pygamesbot import CoordMode

bot.options.coord_mode = CoordMode.SCREEN   # default — absolute screen coords
bot.options.coord_mode = CoordMode.WINDOW   # relative to game window top-left
bot.options.coord_mode = CoordMode.CLIENT   # relative to window's drawable area
```

| Mode | Origin | Notes |
|------|--------|-------|
| `SCREEN` | Top-left of primary monitor | Default. Matches OS native coordinates. |
| `WINDOW` | Top-left of the game window frame (incl. title bar) | Uniform across platforms. |
| `CLIENT` | Top-left of the window's client/drawable area | Strips title bar + borders on Windows via `ClientToScreen`. Falls back to `WINDOW` on macOS/Linux (borderless). |

Every coordinate-accepting function — `mouse_move`, `mouse_click_at`,
`find_image_position`, `click_image`, `image_is_visible`, `wait_for_image`,
`find_all_image_positions`, `pixel_get_color`, `pixel_search`,
`pixel_search_all`, and the `region` parameter on all image / pixel functions —
automatically applies the active `coord_mode`. You never need to add window
offsets manually.

> **Note:** `set_window_geometry`, `move_window`, `resize_window`, and
> `get_window_rect` always use **screen coordinates** (they operate on the OS
> window manager and are independent of `coord_mode`).

---

## Targeting

Set the game window all subsequent actions will target. Call this before anything else.

### `bot.target(title, process_name)`

Set the active game window by title and/or process name.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `title` | `str` | `None` | Window title to match (case-insensitive, partial). e.g. `"Roblox"`, `"Minecraft"` |
| `process_name` | `str` | `None` | Executable name to match. e.g. `"RobloxPlayerBeta.exe"`, `"javaw.exe"` |

```python
bot.target("Roblox")
bot.target(process_name="RobloxPlayerBeta.exe")
bot.target("Roblox", "RobloxPlayerBeta.exe")   # most precise
```

### `bot.get_target() → tuple`

Returns the current `(title, process_name)` targeting tuple.

---

## Window

### `bot.wait_for_focus(take_away_focus) → handle`

Block until the targeted game window gains focus.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `take_away_focus` | `bool` | `True` | If `True`, returns focus to the desktop once the game is focused |

**Returns:** Platform window handle (HWND int on Windows, process name str on macOS, window ID str on Linux).

```python
bot.target("Roblox")
print("Click on Roblox to start...")
bot.wait_for_focus()
```

### `bot.force_focus(take_away_focus) → handle`

Force game window focus.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `take_away_focus` | `bool` | `True` | If `True`, returns focus to the desktop once the game is focused |

**Returns:** Platform window handle (HWND int on Windows, process name str on macOS, window ID str on Linux).

```python
bot.target("Roblox")
bot.force_focus()
```

### `bot.restore_focus`

Context manager. Saves the currently focused window, runs the block, then restores focus to it on exit.

```python
with bot.restore_focus():
    bot.walk_forward(duration=2.0)
    bot.jump()
# focus is returned to wherever it was
```

### `bot.get_window_rect(hwnd=None) → tuple | None`

Get the current position and size of the game window in **screen coordinates**.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `hwnd` | handle | `None` | Explicit window handle. Uses `bot.target()` if omitted |

**Returns:** `(x, y, width, height)` in screen coordinates, or `None` if not found.

```python
rect = bot.get_window_rect()
print(rect)   # e.g. (0, 0, 800, 400)
```

### `bot.set_window_geometry(x, y, width, height, hwnd=None)`

Move **and** resize the targeted game window in one call. Coordinates are
**always in screen space** regardless of `coord_mode`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | Left edge screen coordinate |
| `y` | `int` | — | Top edge screen coordinate |
| `width` | `int` | — | Window width in pixels |
| `height` | `int` | — | Window height in pixels |
| `hwnd` | handle | `None` | Explicit window handle. Uses `bot.target()` if omitted |

```python
# Snap Roblox to 800×400 at the top-left before starting a macro
bot.target("Roblox")
bot.set_window_geometry(0, 0, 800, 400)
```

### `bot.move_window(x, y, hwnd=None)`

Move the window without changing its size. Coordinates are in **screen space**.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | Left edge screen coordinate |
| `y` | `int` | — | Top edge screen coordinate |
| `hwnd` | handle | `None` | Explicit window handle |

```python
bot.target("Roblox")
bot.move_window(0, 0)        # top-left corner
bot.move_window(100, 100)    # offset from top-left
```

### `bot.resize_window(width, height, hwnd=None)`

Resize the window without moving it.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `width` | `int` | — | New width in pixels |
| `height` | `int` | — | New height in pixels |
| `hwnd` | handle | `None` | Explicit window handle |

```python
bot.target("Roblox")
bot.resize_window(800, 400)
```

---

## Input

### `bot.press_key(*keys)`

Press one or more keys in sequence.

| Parameter | Type | Description |
|---|---|---|
| `*keys` | `KEYBOARD_KEYS` | Keys to press |

```python
bot.press_key("e")
bot.press_key("1", "2", "3")
```

### `bot.hold_key(*keys, duration)`

Hold keys down for a duration, then release.

| Parameter | Type | Description |
|---|---|---|
| `*keys` | `KEYBOARD_KEYS` | Keys to hold |
| `duration` | `float` | Seconds to hold |

```python
bot.hold_key("shift", duration=1.5)
bot.hold_key("w", "shift", duration=2.0)   # sprint forward
```

### `bot.key_down(*keys)`

Press and hold keys without releasing. Use `key_up()` to release.

| Parameter | Type | Description |
|---|---|---|
| `*keys` | `KEYBOARD_KEYS` | Keys to hold down |

### `bot.key_up(*keys)`

Release held keys.

| Parameter | Type | Description |
|---|---|---|
| `*keys` | `KEYBOARD_KEYS` | Keys to release |

```python
bot.key_down("w")
bot.wait(2.0)
bot.key_up("w")
```

### `bot.mouse_left_click()`

Left-click at the current mouse position.

### `bot.mouse_right_click()`

Right-click at the current mouse position.

### `bot.mouse_move(x, y, duration)`

Move the mouse cursor to a position in the **active coord-mode space**.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | X coordinate in the active coord-mode space |
| `y` | `int` | — | Y coordinate in the active coord-mode space |
| `duration` | `float` | `0` | Seconds to take for the move. `0` = instant |

```python
# SCREEN (default) — absolute screen position
bot.mouse_move(960, 540)

# WINDOW — relative to game window top-left
bot.options.coord_mode = CoordMode.WINDOW
bot.mouse_move(200, 400, duration=0.5)

# CLIENT — relative to the drawable area
bot.options.coord_mode = CoordMode.CLIENT
bot.mouse_move(200, 400, duration=0.5)
```

### `bot.mouse_click_at(x, y, button, clicks, duration, click_hold_duration, click_interval)`

Move to `(x, y)` and click using low-level game-compatible input.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | Target X in the active coord-mode space |
| `y` | `int` | — | Target Y in the active coord-mode space |
| `button` | `str` | `"left"` | `"left"`, `"right"`, or `"middle"` |
| `clicks` | `int` | `1` | Number of clicks |
| `duration` | `float` | `0` | Seconds for smooth move before clicking |
| `click_hold_duration` | `float \| None` | `None` | Seconds to hold the button down per click. `None` uses `bot.options.click_hold_duration` (33 ms). Increase to `0.05`–`0.1` if clicks are missed. |
| `click_interval` | `float \| None` | `None` | Seconds between clicks when `clicks > 1`. `None` uses `bot.options.click_interval` (50 ms). |

```python
bot.mouse_click_at(960, 540)
bot.mouse_click_at(960, 540, button="right", clicks=2)

bot.options.coord_mode = CoordMode.CLIENT
bot.mouse_click_at(200, 150)

# Override timing for a slow-responding game UI
bot.mouse_click_at(200, 150, clicks=3, click_hold_duration=0.05, click_interval=0.15)
```

### `bot.mouse_scroll(clicks)`

Scroll the mouse wheel.

| Parameter | Type | Description |
|---|---|---|
| `clicks` | `int` | Steps to scroll. Positive = up, negative = down |

```python
bot.mouse_scroll(3)    # scroll up 3
bot.mouse_scroll(-5)   # scroll down 5
```

### `bot.mouse_drag(x, y, pixel_x, pixel_y, button, duration)`

Click-and-drag from `(x, y)` by `(pixel_x, pixel_y)` pixels. Presses the mouse button at the start position, moves by the given offset, then releases. Coordinates follow `bot.options.coord_mode` (default `CoordMode.SCREEN`).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | Start X coordinate in the active coord-mode space |
| `y` | `int` | — | Start Y coordinate in the active coord-mode space |
| `pixel_x` | `int` | — | Horizontal offset in pixels. Positive = right, negative = left, `0` = no horizontal drag |
| `pixel_y` | `int` | — | Vertical offset in pixels. Positive = down, negative = up, `0` = no vertical drag |
| `button` | `str` | `"left"` | Mouse button to hold during the drag: `"left"`, `"right"`, or `"middle"` |
| `duration` | `float` | `0.1` | Seconds for the drag movement. `0` = instant. A small non-zero value makes velocity visible to games that track pointer speed |

```python
bot.mouse_drag(100, 100, 0, 0)     # no-op — zero offset
bot.mouse_drag(100, 100, 10, 0)    # drag 10 px right
bot.mouse_drag(100, 100, -10, 0)   # drag 10 px left
bot.mouse_drag(100, 100, 0, 10)    # drag 10 px down
bot.mouse_drag(100, 100, 0, -10)   # drag 10 px up

# Slow drag — useful for games that track pointer velocity
bot.mouse_drag(400, 300, 50, 0, duration=0.3)

# Right-click drag
bot.mouse_drag(200, 200, 0, 30, button="right")

# WINDOW coord-mode
bot.options.coord_mode = CoordMode.WINDOW
bot.mouse_drag(100, 50, 30, 0)
```

**Aliases:** `keyboard_action` = `press_key`, `hold_keyboard_action` = `hold_key`

---

## Movement

All movement functions require a game using standard WASD + Space controls.

### `bot.walk(*directions, duration)`

Walk in one or more directions simultaneously.

| Parameter | Type | Description |
|---|---|---|
| `*directions` | `WALK_DIRECTIONS` | Direction(s) to walk |
| `duration` | `float` | Seconds to walk |

**Valid directions:** `"forward"` / `"f"` / `"front"` / `"w"`, `"back"` / `"b"` / `"backward"` / `"backwards"` / `"s"`, `"left"` / `"l"` / `"a"`, `"right"` / `"r"` / `"d"`

```python
bot.walk("forward", duration=2.0)
bot.walk("forward", "right", duration=1.5)   # diagonal
```

### `bot.walk_forward(duration)` / `bot.walk_back(duration)` / `bot.walk_left(duration)` / `bot.walk_right(duration)`

Walk in a direction for a given time.

| Parameter | Type | Description |
|---|---|---|
| `duration` | `float` | Seconds to walk |

### `bot.jump(number_of_jumps, interval)`

Jump one or more times.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `number_of_jumps` | `int` | `1` | How many times to jump |
| `interval` | `float` | `0` | Delay between jumps in seconds |

```python
bot.jump()
bot.jump(number_of_jumps=3, interval=0.4)
```

### `bot.jump_continuous(duration)`

Hold the jump key for a given duration.

| Parameter | Type | Description |
|---|---|---|
| `duration` | `float` | Seconds to hold jump |

---

## Image Recognition

All image functions search only the targeted game window (not the full screen)
and return or accept coordinates in the **active `bot.options.coord_mode`
space**. The `region` parameter is also interpreted in the active coord-mode
space. This means once you set `coord_mode`, you can use image results directly
with mouse functions with no manual translation.

### `bot.image_is_visible(image_path, confidence, region) → bool`

Check whether a reference image is currently visible.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_path` | `str` | — | Path to the reference image file |
| `confidence` | `float` | `0.9` | Match threshold (0–1) |
| `region` | `tuple \| None` | `None` | `(x, y, w, h)` in the active coord-mode space. `None` = whole window |

```python
if bot.image_is_visible("low_health.png"):
    bot.press_key("h")

# With WINDOW coord mode — region is window-relative
bot.options.coord_mode = CoordMode.WINDOW
bot.image_is_visible("hud.png", region=(0, 0, 400, 100))
```

### `bot.wait_for_image(image_path, confidence, timeout, continue_after_timeout, region) → bool`

Block until a reference image appears.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_path` | `str` | — | Path to the reference image |
| `confidence` | `float` | `0.9` | Match threshold |
| `timeout` | `int \| None` | `None` | Max seconds to wait. `None` = wait forever |
| `continue_after_timeout` | `bool` | `False` | If `True`, return `False` on timeout instead of raising |
| `region` | `tuple \| None` | `None` | Search area in the active coord-mode space |

**Returns:** `True` if found. `False` if timed out and `continue_after_timeout=True`.

**Raises:** `ImageTimeoutExpired` if timed out and `continue_after_timeout=False`.

```python
bot.wait_for_image("loading_screen.png", timeout=30)
found = bot.wait_for_image("button.png", timeout=5, continue_after_timeout=True)
```

### `bot.find_image_position(image_path, confidence, region) → tuple | None`

Find the position of a reference image.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_path` | `str` | — | Path to the reference image |
| `confidence` | `float` | `0.9` | Match threshold |
| `region` | `tuple \| None` | `None` | Search area in the active coord-mode space |

**Returns:** `(x, y, width, height)` in the **active coord-mode space**, or `None` if not found.

```python
# SCREEN (default) — result in screen coords
pos = bot.find_image_position("icon.png")
if pos:
    bot.mouse_click_at(pos[0] + pos[2] // 2, pos[1] + pos[3] // 2)

# CLIENT — result in client coords, pass directly to mouse_click_at
bot.options.coord_mode = CoordMode.CLIENT
pos = bot.find_image_position("icon.png")
if pos:
    x, y, w, h = pos
    bot.mouse_click_at(x + w // 2, y + h // 2)   # no manual offset needed
```

### `bot.click_image(image_path, confidence, region, button, clicks, duration, click_hold_duration, click_interval) → bool`

Find an image and click its centre. Fully honours `coord_mode`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_path` | `str` | — | Path to the reference image |
| `confidence` | `float` | `0.9` | Match threshold |
| `region` | `tuple \| None` | `None` | Search area in the active coord-mode space |
| `button` | `str` | `"left"` | `"left"`, `"right"`, or `"middle"` |
| `clicks` | `int` | `1` | Number of clicks |
| `duration` | `float` | `0` | Seconds for smooth move before clicking |
| `click_hold_duration` | `float \| None` | `None` | Seconds to hold the button down per click. `None` uses `bot.options.click_hold_duration`. |
| `click_interval` | `float \| None` | `None` | Seconds between clicks when `clicks > 1`. `None` uses `bot.options.click_interval`. |

**Returns:** `True` if the image was found and clicked, `False` otherwise.

```python
bot.click_image("play_button.png")
bot.click_image("play_button.png", duration=0.3)
bot.click_image("close.png", button="right")
bot.click_image("icon.png", region=(0, 0, 400, 300))

# Three clicks with a 150 ms gap — reliable for slow Roblox UI loops
bot.click_image("plaza_button.png", clicks=3, click_interval=0.15)
```

### `bot.find_all_image_positions(image_path, confidence, region) → List[tuple]`

Find **all** occurrences of a reference image in the game window.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_path` | `str` | — | Path to reference image |
| `confidence` | `float` | `0.9` | Match threshold |
| `region` | `tuple \| None` | `None` | Search area in the active coord-mode space |

**Returns:** List of `(x, y, width, height)` tuples in the **active coord-mode space**. Empty list if none found.

```python
# Find all enemies visible on screen
enemies = bot.find_all_image_positions("enemy_icon.png", confidence=0.85)
print(f"Found {len(enemies)} enemies")
for pos in enemies:
    cx = pos[0] + pos[2] // 2
    cy = pos[1] + pos[3] // 2
    bot.mouse_move(cx, cy)
    bot.mouse_left_click()
```

---

## Pixel Search

Pixel search functions let you inspect and search individual pixel colours
within the targeted game window — equivalent to AHK's `PixelGetColor` and
`PixelSearch` commands.  All functions:

- Capture **only the targeted game window** (falling back to full-screen when
  no target is set).
- Return / accept coordinates in the **active `bot.options.coord_mode` space**.
- Accept colors in three interchangeable formats:
  - `(R, G, B)` tuple — e.g. `(255, 0, 0)`
  - `0xRRGGBB` packed integer — e.g. `0xFF0000`
  - `"#RRGGBB"` or `"RRGGBB"` hex string — e.g. `"#FF0000"`

> **Performance note:** Pixel scanning is done with NumPy (available via the
> bundled `opencv-python` dependency). A full 1280 × 720 `pixel_search` typically
> completes in < 5 ms.

---

### `bot.pixel_get_color(x, y) → tuple[int, int, int]`

Return the RGB colour of a single pixel.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `x` | `int` | — | Horizontal position in the active coord-mode space |
| `y` | `int` | — | Vertical position in the active coord-mode space |

**Returns:** `(R, G, B)` tuple with values 0–255.

```python
# SCREEN mode (default) — absolute screen coordinates
r, g, b = bot.pixel_get_color(960, 540)
print(f"#{r:02X}{g:02X}{b:02X}")

# CLIENT mode — relative to the window's drawable area
bot.options.coord_mode = CoordMode.CLIENT
color = bot.pixel_get_color(100, 50)
```

---

### `bot.pixel_is_visible(color, region, shade_variation) → bool`

Check whether any pixel matching *color* is currently visible in the game window.

Direct counterpart to `bot.image_is_visible` — same pattern, pixel colour instead of a reference image.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `color` | `tuple \| int \| str` | — | Target colour as `(R, G, B)`, `0xRRGGBB` int, or `"#RRGGBB"` string |
| `region` | `tuple \| None` | `None` | `(x, y, w, h)` in the active coord-mode space. `None` = whole window |
| `shade_variation` | `int` | `0` | Allowed per-channel deviation 0–255. `0` = exact match |

**Returns:** `True` if at least one matching pixel is found, `False` otherwise.

```python
# React when a red warning pixel appears in the HUD
if bot.pixel_is_visible((255, 0, 0), region=(0, 0, 400, 50)):
    bot.press_key("h")   # use health item

# Exact colour probe in CLIENT mode
bot.options.coord_mode = CoordMode.CLIENT
if bot.pixel_is_visible("#00FF00", region=(640, 360, 10, 10)):
    print("Centre pixel is green")

# AHK-style packed int with shade variation
if bot.pixel_is_visible(0xFFFFFF, shade_variation=15):
    print("Near-white pixel visible somewhere in the window")

# Gate an action on colour state — no position needed
if not bot.pixel_is_visible((80, 200, 80), region=(10, 10, 5, 5), shade_variation=30):
    bot.press_key("r")   # ability not ready, skip
```

---

### `bot.pixel_search(color, region, shade_variation) → tuple[int, int] | None`

Find the **first** pixel matching *color* in the game window.

Scans top-to-bottom, left-to-right. Identical behaviour to AHK's `PixelSearch`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `color` | `tuple \| int \| str` | — | Target colour as `(R, G, B)`, `0xRRGGBB` int, or `"#RRGGBB"` string |
| `region` | `tuple \| None` | `None` | `(x, y, w, h)` in the active coord-mode space. `None` = whole window |
| `shade_variation` | `int` | `0` | Allowed per-channel deviation 0–255. `0` = exact match. Equivalent to AHK's *ColorVariation* |

**Returns:** `(x, y)` of the first matching pixel in the **active coord-mode space**, or `None` if not found.

```python
# Exact match — find a bright-red pixel anywhere in the window
pos = bot.pixel_search((255, 0, 0))
if pos:
    bot.mouse_click_at(*pos)

# Near-white pixel in the top HUD strip (CLIENT coords)
bot.options.coord_mode = CoordMode.CLIENT
pos = bot.pixel_search("#FAFAFA", region=(0, 0, 1280, 40), shade_variation=10)
if pos:
    bot.mouse_click_at(*pos)

# AHK-style packed integer colour with shade variation
pos = bot.pixel_search(0x00FF00, shade_variation=15)
```

---

### `bot.pixel_search_all(color, region, shade_variation) → list[tuple[int, int]]`

Find **all** pixels matching *color* in the game window.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `color` | `tuple \| int \| str` | — | Target colour (same formats as `pixel_search`) |
| `region` | `tuple \| None` | `None` | Search area in the active coord-mode space |
| `shade_variation` | `int` | `0` | Allowed per-channel deviation 0–255 |

**Returns:** List of `(x, y)` tuples in the **active coord-mode space**, ordered top-to-bottom then left-to-right. Empty list if nothing found.

```python
bot.options.coord_mode = CoordMode.CLIENT

# Find every green-ish pixel in a panel (e.g. health bars)
pixels = bot.pixel_search_all(
    (0, 255, 100),
    region=(0, 50, 400, 200),
    shade_variation=20,
)
print(f"Found {len(pixels)} matching pixels")
for px, py in pixels:
    bot.mouse_click_at(px, py)
    bot.wait(0.05)
```

---

### `bot.color_to_hex(color) → str`

Convert any accepted color format to a `#RRGGBB` hex string.

```python
bot.color_to_hex((255, 128, 0))   # → "#FF8000"
bot.color_to_hex(0x00FF00)        # → "#00FF00"
bot.color_to_hex("ff0000")        # → "#FF0000"
```

---

### `bot.color_to_int(color) → int`

Convert any accepted color format to a packed `0xRRGGBB` integer.

```python
bot.color_to_int((255, 0, 0))     # → 16711680  (0xFF0000)
bot.color_to_int("#FF8000")       # → 16744448  (0xFF8000)
```

---

## Utilities

### `bot.wait(seconds)`

Sleep for a given duration. Use this instead of `time.sleep()` so the failsafe hotkey keeps working.


| Parameter | Type | Description |
|---|---|---|
| `seconds` | `float` | Seconds to wait |

### `bot.open_uri(uri)`

Open a URI or file path using the platform launcher (`start` / `open` / `xdg-open`).

| Parameter | Type | Description |
|---|---|---|
| `uri` | `str` | URL, deep-link URI, or file path |

### `bot.launch_executable(path, *args)`

Launch a local executable directly.

| Parameter | Type | Description |
|---|---|---|
| `path` | `str` | Full path to the executable |
| `*args` | `str` | Optional arguments |

---

---

## Hotkey Manager

`HotkeyManager` lives in `pygamesbot` so that every internal blocking call
(`wait`, `wait_for_image`, `hold_key`, `walk`, etc.) becomes interruptible
the moment you register an instance. No need to sprinkle stop-checks through
your own code — the library handles it.

### Quick start

```python
from pygamesbot.core.hotkey import HotkeyManager, register

hk = HotkeyManager()
hk.start_listening()
register(hk)          # wires hk into bot.wait(), wait_for_image(), walk(), etc.

hk.wait_for_start()   # block until [ is pressed
while hk.is_running():
    bot.walk_forward(duration=5.0)   # returns early the moment ] is pressed
    hk.wait(1.0)                     # same
```

### Default hotkeys

| Key | Action |
|-----|--------|
| `[` | Signal start — unblocks `wait_for_start()` |
| `]` | Signal stop — unblocks `wait()`, exits inner loops |
| `Ctrl+Q` | Force-quit the entire process |

---

### `HotkeyManager`

#### `hk.start_listening()`

Spawn the background `GlobalHotKeys` listener thread. Call once after creating
the instance. Safe to call before `register()`.

#### `hk.wait_for_start()`

Block the calling thread until `[` is pressed. Clears the start event
afterwards so consecutive calls each wait for a fresh `[` press.

#### `hk.wait(seconds)`

Interruptible sleep. Sleeps in 50 ms chunks and returns immediately when `]`
is pressed — so the next `while hk.is_running()` check fires within 50 ms of
the keypress, regardless of how long the original sleep was.

Use this instead of `time.sleep()` or `bot.wait()` in your macro loop delays.

| Parameter | Type | Description |
|-----------|------|-------------|
| `seconds` | `float` | Maximum seconds to sleep |

#### `hk.is_running() → bool`

Returns `True` while the macro should keep executing (i.e. `]` and `Ctrl+Q`
have not been pressed since the last `reset()`).

#### `hk.reset()`

Clear the stop state so the macro can be restarted with `[`. Call this at the
end of each macro run, just before looping back to `wait_for_start()`.

---

### Module-level helpers

#### `register(manager)`

Register a `HotkeyManager` instance as the active stop-signal source.
After this call, `bot.wait()` and every blocking pygamesbot API check the
manager's stop event and return early when `]` is pressed.

```python
from pygamesbot.core.hotkey import HotkeyManager, register

hk = HotkeyManager()
hk.start_listening()
register(hk)
```

#### `is_stopped() → bool`

Returns `True` when the registered manager has signalled stop. Used internally
by `bot.wait()` and `wait_for_image()`. You can also call it directly to gate
any custom loop:

```python
from pygamesbot.core.hotkey import is_stopped

while not is_stopped():
    do_something()
```

Returns `False` when no manager is registered (library used standalone without
a hotkey manager).

---

### How the wiring works

Once `register(hk)` is called, every pygamesbot blocking call becomes
interruptible with no extra code:

| Call | What happens on `]` |
|------|---------------------|
| `bot.wait(n)` | Returns early within 50 ms |
| `bot.hold_key(*keys, duration=n)` | Releases keys and returns early |
| `bot.walk_forward(duration=n)` | Stops walking and returns early |
| `bot.wait_for_image(...)` | Loop exits, returns `False` |
| `hk.wait(n)` | Returns early within 50 ms |

> **Note:** `bot.wait()` is interruptible only when a manager is registered.
> Without `register()`, it behaves as a plain 50 ms-polling sleep.

## Configuration

### `bot.options`

Global options object.

| Property | Type | Default | Description |
|---|---|---|---|
| `coord_mode` | `CoordMode` | `CoordMode.SCREEN` | Coordinate space for all mouse and image functions |
| `force_focus` | `bool` | `True` | Auto-focus the game before each action |
| `action_cooldown` | `float` | `0` | Seconds to pause after every action |
| `key_press_cooldown` | `float` | `0` | Seconds to pause after every individual key press |
| `click_hold_duration` | `float` | `0.033` | Seconds to hold the mouse button down per click (33 ms). Increase to `0.05`–`0.1` if clicks are missed. |
| `click_interval` | `float` | `0.05` | Seconds between consecutive clicks when `clicks > 1` (50 ms). Increase to `0.1`–`0.2` for slow game UI loops. |
| `maximize_window` | `bool` | `False` | Maximise the game window when focusing it |
| `restore_focus_after_action` | `bool` | `False` | Return focus to the previous window after every action |
| `target_window_handle` | `object \| None` | `None` | Override targeting with a specific platform window handle |
| `asset_base_mode` | `AssetBaseMode` | `AssetBaseMode.LOCAL` | How image asset paths are resolved |
| `asset_base_dir` | `str \| None` | `None` | Custom asset directory (used with `AssetBaseMode.CUSTOM`) |

```python
from pygamesbot import CoordMode

bot.options.coord_mode              = CoordMode.CLIENT  # client-relative coords everywhere
bot.options.action_cooldown         = 0.1
bot.options.key_press_cooldown      = 0.05
bot.options.force_focus             = True
bot.options.restore_focus_after_action = True
bot.options.click_hold_duration     = 0.05   # longer hold for slow games
bot.options.click_interval          = 0.1    # longer gap between multi-clicks
```

#### Asset path modes

```python
from pygamesbot.bot.options import AssetBaseMode

bot.options.asset_base_mode = AssetBaseMode.LOCAL    # relative to calling script (default)
bot.options.asset_base_mode = AssetBaseMode.GLOBAL   # relative to current working directory
bot.options.asset_base_mode = AssetBaseMode.CUSTOM
bot.options.asset_base_dir  = "/path/to/assets"
```

### `bot.keybinds`

Generic movement keybinds. All values are `KEYBOARD_KEYS` strings.

| Property | Default | Description |
|---|---|---|
| `walk_forward` | `"w"` | Move forward |
| `walk_back` | `"s"` | Move backward |
| `walk_left` | `"a"` | Move left |
| `walk_right` | `"d"` | Move right |
| `jump` | `"space"` | Jump |

```python
bot.keybinds.jump         = "ctrl"
bot.keybinds.walk_forward = "w"
```

#### `bot.keybinds.set_failsafe_hotkey(*keys)`

Change the emergency stop hotkey (default: `Ctrl+M`). Pressing it interrupts the script.

```python
bot.keybinds.set_failsafe_hotkey("ctrl", "q")
```

### `bot.state`

Generic read-only bot state. Currently used internally for cooldown tracking.

> **Note:** Game-specific state (UI nav, shift lock, inventory) lives in each
> addon's own state object — e.g. `roblox.roblox_state`.

---

## Exceptions

| Exception | Raised when |
|---|---|
| `NoGameWindowException` | The targeted game window cannot be found |
| `ImageTimeoutExpired` | `wait_for_image()` times out with `continue_after_timeout=False` |
| `GameLaunchException` | A game fails to launch |

```python
from pygamesbot.exceptions import NoGameWindowException, ImageTimeoutExpired

try:
    bot.walk_forward(duration=2.0)
except NoGameWindowException:
    print("Game not open!")
```

---

# Roblox Addon — `pygamesbot.games.roblox`

```python
from pygamesbot.games import roblox

bot.target("Roblox")
```

## Character

### `roblox.chat(message, interval)`

Send a chat message.

```python
roblox.chat("Hello world!")
roblox.chat("Ready?", interval=0.2)
```

### `roblox.reset_player(interval)`

Reset the character via the escape menu (Esc → R → Enter).

### `roblox.equip_slot(slot)`

Equip a hotbar item by slot number (1–9).

**Raises:** `ValueError` if slot is outside 1–9.

```python
roblox.equip_slot(1)
```

### `roblox.toggle_shift_lock()` / `roblox.enable_shift_lock()` / `roblox.disable_shift_lock()`

Toggle/enable/disable shift lock (camera lock mode).

### `roblox.toggle_inventory()` / `roblox.open_inventory()` / `roblox.close_inventory()`

Open or close the backpack/inventory.

---

## UI Navigation

### `roblox.toggle_ui_navigation()` / `roblox.enable_ui_navigation()` / `roblox.disable_ui_navigation()`

Toggle, enable, or disable UI navigation mode.

### `roblox.ui_navigate(*actions)`

Execute a sequence of navigation actions.

| Parameter | Type | Description |
|---|---|---|
| `*actions` | `UI_ACTIONS` | Actions to perform in order |

**Valid actions:** `"up"` / `"u"`, `"down"` / `"d"`, `"left"` / `"l"`, `"right"` / `"r"`, `"click"` / `"c"` / `"select"` / `"enter"`

```python
roblox.ui_navigate("down", "down", "click")
```

### `roblox.ui_navigate_up(times)` / `roblox.ui_navigate_down(times)` / `roblox.ui_navigate_left(times)` / `roblox.ui_navigate_right(times)`

Navigate in a direction a given number of times.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `times` | `int` | `1` | How many times to navigate |

### `roblox.ui_click()`

Click / select the currently highlighted UI element.

### `roblox.ui_scroll_up(ticks, interval)` / `roblox.ui_scroll_down(ticks, interval)`

Scroll through a UI list.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ticks` | `int` | — | How many scroll steps |
| `interval` | `float` | `0.1` | Delay between steps in seconds |

---

## Game Joining & Leaving

### `roblox.join_game(game_id)`

Launch Roblox and join a game by place ID.

```python
roblox.join_game(127093797382816)
bot.wait_for_focus()
```

### `roblox.join_user(user_id)`

Follow and join a user's current game (requires follow permission).

### `roblox.join_private_server(game_id, private_server_link_code)`

Join a private server via its link code.

| Parameter | Type | Description |
|---|---|---|
| `game_id` | `int` | The game's place ID |
| `private_server_link_code` | `str` | The private server link code (alphanumeric string from the invite URL) |

```python
roblox.join_private_server(127093797382816, "abc123XYZ")
```

### `roblox.join_server(game_id, job_id)`

Join a specific public server by job ID.

```python
servers = roblox.find_servers(127093797382816)
roblox.join_server(127093797382816, servers[0])
```

### `roblox.leave_game(interval)`

Leave the current game via the escape menu (Esc → L → Enter).

---

## Roblox API

### `roblox.find_servers(game_id, limit, descending, ignore_full_servers) → List[str]`

Query the Roblox API for available server job IDs.

> **Note:** Roblox rate-limits this endpoint — avoid calling it too frequently.

**Returns:** `List[str]` of server job IDs.

**Raises:** `ValueError` on API errors, `requests.HTTPError` on HTTP errors.

```python
servers = roblox.find_servers(127093797382816, limit=25)
for job_id in servers:
    roblox.join_server(127093797382816, job_id)
    bot.wait_for_focus()
    bot.wait(60)
    roblox.leave_game()
```

### `roblox.get_game_info(game_id) → dict`

Fetch basic metadata about a Roblox game from the API.

```python
info = roblox.get_game_info(127093797382816)
print(info.get("name"))
```

---

## Roblox Configuration

### `roblox.keybinds`

Roblox-specific keybind configuration. Override any value to match your in-game settings.

| Property | Default | Description |
|---|---|---|
| `open_chat` | `"/"` | Open in-game chat |
| `toggle_inventory` | `"i"` | Open/close inventory |
| `toggle_shift_lock` | `"shift"` | Toggle shift lock |
| `toggle_ui_navigation` | `"\\"` | Toggle UI navigation mode |
| `ui_navigate_up` | `"up"` | Navigate up in menus |
| `ui_navigate_down` | `"down"` | Navigate down in menus |
| `ui_navigate_left` | `"left"` | Navigate left in menus |
| `ui_navigate_right` | `"right"` | Navigate right in menus |
| `ui_click` | `"enter"` | Select menu item |

```python
roblox.keybinds.open_chat            = "/"
roblox.keybinds.toggle_ui_navigation = "\\"
roblox.keybinds.ui_navigate_up       = "up"
roblox.keybinds.ui_click             = "enter"
```

### `roblox.roblox_state`

Read-only Roblox-specific state. Tracks toggleable in-game modes.

| Method | Returns | Description |
|---|---|---|
| `roblox_state.is_ui_nav_enabled()` | `bool` | Whether UI navigation mode is currently on |
| `roblox_state.is_shift_lock_enabled()` | `bool` | Whether shift lock is currently on |
| `roblox_state.is_inventory_open()` | `bool` | Whether the inventory is currently open |

```python
print("UI nav on:", roblox.roblox_state.is_ui_nav_enabled())
print("Shift lock on:", roblox.roblox_state.is_shift_lock_enabled())
print("Inventory open:", roblox.roblox_state.is_inventory_open())
```

---

## Valid Key Names

Use these strings anywhere a `KEYBOARD_KEYS` parameter is expected.

**Letters:** `a`–`z`

**Numbers:** `0`–`9`

**Function keys:** `f1`–`f12`

**Special:**

| Key string | Description |
|---|---|
| `"space"` | Spacebar |
| `"enter"` / `"return"` | Enter |
| `"esc"` / `"escape"` | Escape |
| `"tab"` | Tab |
| `"backspace"` | Backspace |
| `"delete"` / `"del"` | Delete |
| `"insert"` | Insert |
| `"shift"` / `"shiftleft"` / `"shiftright"` | Shift |
| `"ctrl"` / `"ctrlleft"` / `"ctrlright"` | Ctrl |
| `"alt"` / `"altleft"` / `"altright"` | Alt |
| `"win"` / `"command"` | Windows / Cmd |
| `"option"` / `"optionleft"` / `"optionright"` | macOS Option/Alt |
| `"up"` / `"down"` / `"left"` / `"right"` | Arrow keys |
| `"home"` / `"end"` | Home / End |
| `"pageup"` / `"pagedown"` / `"pgup"` / `"pgdn"` | Page Up / Down |
| `"capslock"` | Caps Lock |
| `"numlock"` | Num Lock |
| `"scrolllock"` | Scroll Lock |
| `"printscreen"` | Print Screen |
| `"pause"` | Pause/Break |
| `"\\"` | Backslash |
| `"/"` `"."` `","` `";"` `"'"` `"["` `"]"` `"-"` `"="` `` "`" `` | Punctuation |
