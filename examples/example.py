"""pygamesbot usage examples — demonstrates all features."""

import pygamesbot as bot
from pygamesbot import CoordMode
from pygamesbot.bot.options import AssetBaseMode
from pygamesbot.exceptions import ImageTimeoutExpired, NoGameWindowException
from pygamesbot.games import roblox

# --- 1. targeting ---

bot.target("Roblox")                                      # by title
bot.target(process_name="RobloxPlayerBeta.exe")           # by process
bot.target("Roblox", "RobloxPlayerBeta.exe")              # both (most precise)

title, process = bot.get_target()
print(f"Targeting: title={title!r}, process={process!r}")

# --- 2. coord mode ---

bot.options.coord_mode = CoordMode.SCREEN   # absolute screen coordinates (default)
bot.options.coord_mode = CoordMode.WINDOW   # relative to window top-left (includes title bar)
bot.options.coord_mode = CoordMode.CLIENT   # relative to drawable area (strips title bar on windows)

# --- 3. window management ---

# wait_for_focus — blocks until the user clicks the game window
# force_focus    — raises the window immediately (use for background/discord triggers)
print("Click on your game to start...")
bot.wait_for_focus()

bot.force_focus()                      # raise window now
bot.force_focus(take_away_focus=False) # raise and keep focus

bot.set_window_geometry(0, 0, 800, 400)  # snap to position + size (always screen coords)
bot.move_window(100, 100)
bot.resize_window(1280, 720)

rect = bot.get_window_rect()
if rect:
    x, y, w, h = rect
    print(f"Window at ({x}, {y}), size {w}x{h}")

# restore focus to previous window after the block
with bot.restore_focus():
    bot.walk_forward(duration=1.0)
    bot.jump()

# standard init for background/discord-triggered starts
def init_window(x=0, y=0, w=816, h=638) -> bool:
    """set window geometry and force focus for a background-triggered start."""
    try:
        bot.set_window_geometry(x, y, w, h)
        bot.force_focus()
        return True
    except bot.NoGameWindowException:
        return False

# --- 4. global options ---

bot.options.action_cooldown            = 0.1
bot.options.key_press_cooldown         = 0.05
bot.options.force_focus                = True
bot.options.maximize_window            = False
bot.options.restore_focus_after_action = False
bot.options.click_hold_duration        = 0.033
bot.options.click_interval             = 0.05

# --- 5. keyboard input ---

bot.press_key("e")
bot.press_key("1", "2", "3")           # sequence
bot.keyboard_action("e")               # alias for press_key
bot.hold_key("shift", duration=1.5)
bot.hold_keyboard_action("w", "shift", duration=2.0)

bot.key_down("shift")
bot.walk_forward(duration=1.0)         # sprint while shift held
bot.key_up("shift")

bot.key_down("w", "a")
bot.wait(2.0)
bot.key_up("w", "a")

# --- 6. mouse input ---

bot.options.coord_mode = CoordMode.SCREEN
bot.mouse_move(960, 540)
bot.mouse_move(960, 540, duration=0.3)
bot.mouse_click_at(960, 540)
bot.mouse_click_at(960, 540, button="right")
bot.mouse_click_at(960, 540, clicks=2)
bot.mouse_click_at(960, 540, clicks=3, click_hold_duration=0.05, click_interval=0.15)

bot.options.coord_mode = CoordMode.WINDOW
bot.mouse_move(100, 50)
bot.mouse_click_at(200, 150)

bot.options.coord_mode = CoordMode.CLIENT
bot.mouse_move(100, 50)
bot.mouse_click_at(200, 150)

bot.mouse_left_click()
bot.mouse_right_click()
bot.mouse_scroll(3)    # up
bot.mouse_scroll(-2)   # down

# --- 7. movement ---

bot.walk_forward(duration=2.0)
bot.walk_back(duration=1.0)
bot.walk_left(duration=0.5)
bot.walk_right(duration=0.5)
bot.walk("forward", "right", duration=1.5)  # diagonal
bot.walk("f", duration=1.0)                 # short aliases: f/b/l/r/w/s/a/d

bot.jump()
bot.jump(number_of_jumps=3, interval=0.2)
bot.jump_continuous(duration=1.0)

# --- 8. image recognition ---

# check visibility
if bot.image_is_visible("assets/low_health.png"):
    bot.press_key("h")

# restrict to a region (coords match active coord_mode)
bot.options.coord_mode = CoordMode.CLIENT
if bot.image_is_visible("assets/hud_indicator.png", region=(0, 0, 400, 100)):
    print("hud indicator visible")

# find position → returns (x, y, w, h) in active coord space
pos = bot.find_image_position("assets/button.png")
if pos:
    x, y, w, h = pos
    bot.mouse_click_at(x + w // 2, y + h // 2)

# one-shot click
bot.click_image("assets/play_button.png")
bot.click_image("assets/play_button.png", confidence=0.85)
bot.click_image("assets/play_button.png", duration=0.3)
bot.click_image("assets/close_button.png", button="right")
bot.click_image("assets/item.png", clicks=2)
bot.click_image("assets/loot.png", region=(0, 200, 400, 200))

# find all occurrences
enemies = bot.find_all_image_positions("assets/enemy_icon.png", confidence=0.85)
for ex, ey, ew, eh in enemies:
    bot.mouse_click_at(ex + ew // 2, ey + eh // 2)

# wait until image appears (raises ImageTimeoutExpired on timeout)
bot.wait_for_image("assets/loading_done.png", timeout=30)

# non-raising variant
found = bot.wait_for_image("assets/button.png", timeout=5, continue_after_timeout=True)
if not found:
    print("button didn't appear in time")

# --- 9. roblox ui navigation ---

roblox.toggle_ui_navigation()
roblox.enable_ui_navigation()
roblox.disable_ui_navigation()

roblox.ui_navigate("down", "down", "click")
roblox.ui_navigate("u", "u", "d", "c")    # short aliases
roblox.ui_navigate_up()
roblox.ui_navigate_down(times=3)
roblox.ui_navigate_left()
roblox.ui_navigate_right(times=2)
roblox.ui_click()
roblox.ui_scroll_up(ticks=5)
roblox.ui_scroll_down(ticks=3, interval=0.15)

# --- 10. keybinds ---

bot.keybinds.walk_forward = "w"
bot.keybinds.walk_back    = "s"
bot.keybinds.walk_left    = "a"
bot.keybinds.walk_right   = "d"
bot.keybinds.jump         = "space"
bot.keybinds.set_failsafe_hotkey("ctrl", "q")  # default is ctrl+m

roblox.keybinds.open_chat            = "/"
roblox.keybinds.toggle_ui_navigation = "\\"
roblox.keybinds.toggle_inventory     = "i"
roblox.keybinds.toggle_shift_lock    = "shift"

# --- 11. state ---

print("ui nav:    ", roblox.roblox_state.is_ui_nav_enabled())
print("shift lock:", roblox.roblox_state.is_shift_lock_enabled())
print("inventory: ", roblox.roblox_state.is_inventory_open())

# --- 12. asset paths ---

bot.options.asset_base_mode = AssetBaseMode.LOCAL   # relative to calling script (default)
bot.options.asset_base_mode = AssetBaseMode.GLOBAL  # relative to cwd
bot.options.asset_base_mode = AssetBaseMode.CUSTOM
bot.options.asset_base_dir  = "/path/to/my/assets"

# --- 13. utilities ---

bot.wait(0.5)
bot.open_uri("roblox://placeId=127093797382816")
bot.open_uri("https://www.roblox.com")
bot.launch_executable("C:/Program Files/Roblox/Versions/version/RobloxPlayerBeta.exe")

# --- 14. exception handling ---

try:
    bot.walk_forward(duration=2.0)
except NoGameWindowException:
    print("game window not found")

try:
    bot.wait_for_image("assets/button.png", timeout=10)
except ImageTimeoutExpired:
    print("button didn't appear within 10 seconds")

# --- 15. roblox features ---

bot.target("Roblox", "RobloxPlayerBeta.exe")
bot.options.coord_mode = CoordMode.CLIENT

roblox.chat("Hello world!")
roblox.reset_player()
roblox.equip_slot(1)
roblox.toggle_shift_lock()
roblox.enable_shift_lock()
roblox.disable_shift_lock()
roblox.toggle_inventory()
roblox.open_inventory()
roblox.close_inventory()

roblox.join_game(127093797382816)
bot.wait_for_focus()   # wait for roblox launcher to open the new window
bot.wait(5)
roblox.leave_game()

roblox.join_user(12345678)
roblox.join_private_server(127093797382816, "abc123XYZ")

servers = roblox.find_servers(127093797382816, limit=25, ignore_full_servers=True)
if servers:
    roblox.join_server(127093797382816, servers[0])
    bot.wait_for_focus()

info = roblox.get_game_info(127093797382816)
print("game name:", info.get("name", "unknown"))

# --- 16. pixel search ---

bot.options.coord_mode = CoordMode.SCREEN
r, g, b = bot.pixel_get_color(960, 540)
print(f"centre pixel: #{r:02X}{g:02X}{b:02X}")

if bot.pixel_is_visible((255, 0, 0)):
    bot.press_key("h")

bot.options.coord_mode = CoordMode.CLIENT
if bot.pixel_is_visible((255, 0, 0), region=(0, 0, 400, 50)):
    print("red warning pixel in hud")

pos = bot.pixel_search((255, 0, 0))
if pos:
    print(f"red pixel at {pos}")

pos = bot.pixel_search("#FAFAFA", region=(0, 0, 1280, 40), shade_variation=10)
if pos:
    bot.mouse_click_at(*pos)

pixels = bot.pixel_search_all((0, 255, 100), region=(0, 50, 400, 200), shade_variation=20)
for px, py in pixels:
    bot.mouse_click_at(px, py)
    bot.wait(0.05)

hex_str = bot.color_to_hex((255, 128, 0))  # → "#FF8000"
packed  = bot.color_to_int("#FF8000")       # → 0xFF8000
print(hex_str, packed)

# --- 17. realistic macro example ---

def farm_macro(background_start: bool = False) -> None:
    """join roblox, wait for load, then loop a farming routine with client coords."""
    bot.target("Roblox", "RobloxPlayerBeta.exe")
    bot.set_window_geometry(0, 0, 1280, 720)

    if background_start:
        bot.force_focus()   # discord/daemon trigger — raise window automatically
    else:
        bot.wait_for_focus()

    bot.options.coord_mode      = CoordMode.CLIENT
    bot.options.action_cooldown = 0.05

    bot.wait_for_image("assets/loading_done.png", timeout=60)

    if bot.image_is_visible("assets/ready_indicator.png", region=(0, 0, 1280, 40)):
        roblox.chat("Ready!")

    for _ in range(10):
        bot.walk_forward(duration=2.0)
        bot.walk_right(duration=0.5)

        if bot.wait_for_image(
            "assets/interact_prompt.png",
            timeout=5,
            continue_after_timeout=True,
            region=(440, 260, 400, 200),
        ):
            bot.press_key("e")

        loot_items = bot.find_all_image_positions(
            "assets/loot_item.png",
            confidence=0.85,
            region=(200, 100, 880, 520),
        )
        for ix, iy, iw, ih in loot_items:
            bot.mouse_click_at(ix + iw // 2, iy + ih // 2)
            bot.wait(0.1)

        bot.click_image("assets/close_button.png", region=(600, 50, 600, 100))
        bot.wait(1.0)

    roblox.leave_game()
    bot.wait(2.0)
    roblox.join_game(127093797382816)
    bot.wait_for_focus()  # wait for new roblox window — don't use force_focus here

# farm_macro()
# farm_macro(background_start=True)

# --- 18. hotkey manager ---
#
# default hotkeys: [ = start, ] = stop, ctrl+q = force quit
# all blocking calls (bot.wait, walk, wait_for_image, etc.) become interruptible
# once register() is called — no stop-checks needed inside library code.

from pygamesbot.core.hotkey import HotkeyManager, register, is_stopped

hk = HotkeyManager()
hk.start_listening()
register(hk)

while True:
    hk.wait_for_start()
    print("macro started.")

    while hk.is_running():
        bot.walk_forward(duration=5.0)   # exits within 50ms of ] press
        if not hk.is_running(): break

        bot.wait_for_image("assets/icon.png", timeout=10, continue_after_timeout=True)
        if not hk.is_running(): break

        hk.wait(2.0)

    hk.reset()
    print("macro stopped.")

# is_stopped() — gate a custom loop without holding an hk reference
def process_items(items):
    for item in items:
        if is_stopped():
            return
        bot.mouse_click_at(*item)
        bot.wait(0.1)

# manipulate events directly for remote (discord/etc) triggers
def remote_start():
    hk._stop_event.clear()
    hk._start_event.set()

def remote_stop():
    hk._stop_event.set()
