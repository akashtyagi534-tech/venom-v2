"""
╔══════════════════════════════════════════════════════════════════╗
║                    🛠️  Tools Package                             ║
║  Central export for all Venom assistant tools                   ║
╚══════════════════════════════════════════════════════════════════╝

Import all tools from here:
    from tools import ALL_TOOLS
"""

# ── YouTube Tools ──
from .youtube_tool import (
    play_youtube,
    pause_resume_youtube,
    close_youtube,
)

# ── Window Manager Tools ──
from .window_manager_tool import (
    open_app,
    minimize_app,
    maximize_app,
    close_app,
    list_open_windows,
)

# ─────────────────────────────────────────────────────────────────
#  ALL_TOOLS: Single list to pass to the Agent constructor
#  Add new tools here as you build them
# ─────────────────────────────────────────────────────────────────
ALL_TOOLS = [
    # YouTube
    play_youtube,
    pause_resume_youtube,
    close_youtube,
    # Window Manager
    open_app,
    minimize_app,
    maximize_app,
    close_app,
    list_open_windows,
]
