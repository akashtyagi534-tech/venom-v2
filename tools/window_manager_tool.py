"""
╔══════════════════════════════════════════════════════════════════╗
║                 🖥️  Window Manager Tool                         ║
║  Open, minimize, maximize, and close apps on Windows            ║
╚══════════════════════════════════════════════════════════════════╝
"""

import subprocess
import logging
import asyncio
from livekit.agents import function_tool, RunContext

logger = logging.getLogger("window-manager-tool")

# ─────────────────────────────────────────────────────────────────
#  APP_REGISTRY: Known apps and their executable paths / commands
#  Add more apps here as needed
# ─────────────────────────────────────────────────────────────────
APP_REGISTRY: dict[str, dict] = {
    "chrome": {
        "cmd": r"start chrome",
        "process": "chrome.exe",
        "title_match": "Chrome",
    },
    "google chrome": {
        "cmd": r"start chrome",
        "process": "chrome.exe",
        "title_match": "Chrome",
    },
    "vscode": {
        "cmd": r"code",
        "process": "Code.exe",
        "title_match": "Visual Studio Code",
    },
    "vs code": {
        "cmd": r"code",
        "process": "Code.exe",
        "title_match": "Visual Studio Code",
    },
    "visual studio code": {
        "cmd": r"code",
        "process": "Code.exe",
        "title_match": "Visual Studio Code",
    },
    "notepad": {
        "cmd": r"notepad",
        "process": "notepad.exe",
        "title_match": "Notepad",
    },
    "file explorer": {
        "cmd": r"explorer",
        "process": "explorer.exe",
        "title_match": "Explorer",
    },
    "explorer": {
        "cmd": r"explorer",
        "process": "explorer.exe",
        "title_match": "Explorer",
    },
    "terminal": {
        "cmd": r"wt",
        "process": "WindowsTerminal.exe",
        "title_match": "Terminal",
    },
    "windows terminal": {
        "cmd": r"wt",
        "process": "WindowsTerminal.exe",
        "title_match": "Terminal",
    },
    "cmd": {
        "cmd": r"start cmd",
        "process": "cmd.exe",
        "title_match": "Command Prompt",
    },
    "calculator": {
        "cmd": r"calc",
        "process": "Calculator.exe",
        "title_match": "Calculator",
    },
    "calc": {
        "cmd": r"calc",
        "process": "Calculator.exe",
        "title_match": "Calculator",
    },
    "spotify": {
        "cmd": r"start spotify:",
        "process": "Spotify.exe",
        "title_match": "Spotify",
    },
    "settings": {
        "cmd": r"start ms-settings:",
        "process": "SystemSettings.exe",
        "title_match": "Settings",
    },
    "task manager": {
        "cmd": r"taskmgr",
        "process": "Taskmgr.exe",
        "title_match": "Task Manager",
    },
    "brave": {
        "cmd": r"start brave",
        "process": "brave.exe",
        "title_match": "Brave",
    },
    "edge": {
        "cmd": r"start msedge",
        "process": "msedge.exe",
        "title_match": "Edge",
    },
    "microsoft edge": {
        "cmd": r"start msedge",
        "process": "msedge.exe",
        "title_match": "Edge",
    },
}


def _find_app(app_name: str) -> dict | None:
    """
    ┌─────────────────────────────────────────────────┐
    │ Lookup app in registry (case-insensitive).       │
    │ Returns app config dict or None.                 │
    └─────────────────────────────────────────────────┘
    """
    return APP_REGISTRY.get(app_name.lower().strip())


# ═════════════════════════════════════════════════════════════════
#  TOOL 1: Open an application
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def open_app(
    context: RunContext,
    app_name: str,
) -> str:
    """
    Windows par koi bhi app kholne ke liye use karo.
    Chrome, VS Code, Notepad, Terminal, Calculator, Spotify, etc.

    Args:
        app_name: App ka naam (e.g. "chrome", "vscode", "notepad", "terminal", "spotify")
    """
    app = _find_app(app_name)

    if not app:
        # ── Unknown app: try launching directly via shell ──
        logger.warning(f"[WindowManager] '{app_name}' not in registry, trying direct launch")
        try:
            subprocess.Popen(f"start {app_name}", shell=True)
            return f"'{app_name}' kholne ki koshish ki Boss. Agar nahi khula toh shayad naam galat hai."
        except Exception as e:
            return f"Boss, '{app_name}' nahi khul raha: {str(e)}"

    try:
        logger.info(f"[WindowManager] Opening: {app_name}")
        subprocess.Popen(app["cmd"], shell=True)
        await asyncio.sleep(1)  # give the app a moment to start
        return f"Boss, {app_name} khol diya!"

    except Exception as e:
        logger.error(f"[WindowManager] Failed to open {app_name}: {e}")
        return f"Boss, {app_name} kholne mein dikkat aayi: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 2: Minimize an application window
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def minimize_app(
    context: RunContext,
    app_name: str,
) -> str:
    """
    Kisi bhi app ki window ko minimize (chhota) karta hai.

    Args:
        app_name: App ka naam jisko minimize karna hai (e.g. "chrome", "vscode")
    """
    import pygetwindow as gw

    app = _find_app(app_name)
    title_match = app["title_match"] if app else app_name

    try:
        # ── Find windows matching the app title ──
        windows = gw.getWindowsWithTitle(title_match)

        if not windows:
            return f"Boss, '{app_name}' ki koi window nahi mili. Shayad band hai."

        # ── Minimize all matching windows ──
        count = 0
        for win in windows:
            if not win.isMinimized:
                win.minimize()
                count += 1

        if count > 0:
            logger.info(f"[WindowManager] Minimized {count} window(s) of {app_name}")
            return f"Boss, {app_name} minimize kar diya! ({count} window)"
        else:
            return f"Boss, {app_name} toh pehle se minimize hai."

    except Exception as e:
        logger.error(f"[WindowManager] Minimize error: {e}")
        return f"Minimize karne mein dikkat: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 3: Maximize an application window
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def maximize_app(
    context: RunContext,
    app_name: str,
) -> str:
    """
    Kisi bhi app ki window ko maximize (bada / full screen) karta hai.

    Args:
        app_name: App ka naam jisko maximize karna hai (e.g. "chrome", "vscode")
    """
    import pygetwindow as gw

    app = _find_app(app_name)
    title_match = app["title_match"] if app else app_name

    try:
        # ── Find windows matching the app title ──
        windows = gw.getWindowsWithTitle(title_match)

        if not windows:
            return f"Boss, '{app_name}' ki koi window nahi mili. Pehle kholein?"

        # ── Maximize all matching windows ──
        count = 0
        for win in windows:
            if not win.isMaximized:
                win.maximize()
                count += 1

        # ── Bring the last one to foreground ──
        windows[-1].activate()

        if count > 0:
            logger.info(f"[WindowManager] Maximized {count} window(s) of {app_name}")
            return f"Boss, {app_name} maximize kar diya! ({count} window)"
        else:
            return f"Boss, {app_name} toh pehle se maximize hai."

    except Exception as e:
        logger.error(f"[WindowManager] Maximize error: {e}")
        return f"Maximize karne mein dikkat: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 4: Close an application
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def close_app(
    context: RunContext,
    app_name: str,
) -> str:
    """
    Kisi bhi app ko band (close) karta hai.

    Args:
        app_name: App ka naam jisko band karna hai (e.g. "chrome", "notepad")
    """
    import pygetwindow as gw

    app = _find_app(app_name)
    title_match = app["title_match"] if app else app_name

    try:
        # ── Find and close all matching windows ──
        windows = gw.getWindowsWithTitle(title_match)

        if not windows:
            return f"Boss, '{app_name}' ki koi window nahi mili. Lagta hai pehle se band hai."

        count = 0
        for win in windows:
            try:
                win.close()
                count += 1
            except Exception:
                pass  # some windows resist closing, skip them

        logger.info(f"[WindowManager] Closed {count} window(s) of {app_name}")
        return f"Boss, {app_name} band kar diya! ({count} window)"

    except Exception as e:
        logger.error(f"[WindowManager] Close error: {e}")
        return f"Band karne mein dikkat: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 5: List all currently open windows
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def list_open_windows(
    context: RunContext,
) -> str:
    """
    System par abhi jo bhi windows khuli hain unki list dikhata hai.
    Boss ko batane ke liye ki kya kya chal raha hai.
    """
    import pygetwindow as gw

    try:
        # ── Get all visible windows (filter out empty titles) ──
        all_windows = gw.getAllWindows()
        visible = [w.title for w in all_windows if w.title.strip() and w.visible]

        if not visible:
            return "Boss, koi bhi window khuli nahi hai abhi."

        # ── Format the window list ──
        window_list = "\n".join(f"  • {title}" for title in visible[:20])
        logger.info(f"[WindowManager] Found {len(visible)} open windows")
        return f"Boss, ye windows khuli hain abhi:\n{window_list}"

    except Exception as e:
        logger.error(f"[WindowManager] List error: {e}")
        return f"Windows list karne mein dikkat: {str(e)}"
