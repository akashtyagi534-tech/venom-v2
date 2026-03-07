"""
╔══════════════════════════════════════════════════════════════════╗
║                   🎬 YouTube Player Tool                        ║
║  Uses Playwright to search & play YouTube videos in a browser   ║
╚══════════════════════════════════════════════════════════════════╝
"""

import asyncio
import logging
from livekit.agents import function_tool, RunContext

logger = logging.getLogger("youtube-tool")

# ─────────────────────────────────────────────────────────────────
# Module-level browser state (persists across tool calls)
# ─────────────────────────────────────────────────────────────────
_browser = None
_browser_context = None
_page = None


async def _get_browser_page():
    """
    ┌─────────────────────────────────────────────────┐
    │ Lazily launch a Playwright Chromium browser and  │
    │ return a reusable page instance.                 │
    └─────────────────────────────────────────────────┘
    """
    global _browser, _browser_context, _page

    if _page and not _page.is_closed():
        return _page

    from playwright.async_api import async_playwright

    pw = await async_playwright().start()

    # ── Launch browser in visible (headed) mode ──
    _browser = await pw.chromium.launch(
        headless=False,
        args=["--start-maximized"],
    )

    _browser_context = await _browser.new_context(
        viewport=None,            # use full window size
        no_viewport=True,
    )

    _page = await _browser_context.new_page()
    return _page


# ═════════════════════════════════════════════════════════════════
#  TOOL 1: Play YouTube — search a query and play the first result
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def play_youtube(
    context: RunContext,
    query: str,
) -> str:
    """
    YouTube par video search karke play karta hai.
    Boss bole koi gaana ya video — ye tool browser kholke bajata hai.

    Args:
        query: Video ka naam ya search query (e.g. "Eminem Lose Yourself")
    """
    try:
        page = await _get_browser_page()

        # ── Step 1: Navigate to YouTube search ──
        search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        logger.info(f"[YouTube] Searching: {query}")
        await page.goto(search_url, wait_until="domcontentloaded")

        # ── Step 2: Wait for video results to load ──
        await page.wait_for_selector("ytd-video-renderer", timeout=10000)

        # ── Step 3: Click the first video result ──
        first_video = page.locator("ytd-video-renderer #video-title").first
        video_title = await first_video.text_content()
        await first_video.click()

        # ── Step 4: Wait for the video player to load ──
        await page.wait_for_selector("video", timeout=10000)
        await asyncio.sleep(2)  # let the player initialize

        logger.info(f"[YouTube] Now playing: {video_title.strip()}")
        return f"YouTube par play ho raha hai: {video_title.strip()}"

    except Exception as e:
        logger.error(f"[YouTube] Error: {e}")
        return f"YouTube play karne mein dikkat aayi: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 2: Pause / Resume YouTube playback
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def pause_resume_youtube(
    context: RunContext,
    action: str,
) -> str:
    """
    YouTube video ko pause ya resume karta hai.

    Args:
        action: "pause" ya "resume" — video ko rokna hai ya chalana hai
    """
    global _page

    if not _page or _page.is_closed():
        return "Pehle koi video toh chalao Boss! Abhi browser band hai."

    try:
        if action.lower() == "pause":
            # ── Pause the video via JS ──
            await _page.evaluate("document.querySelector('video')?.pause()")
            return "Video pause kar diya Boss."

        elif action.lower() == "resume":
            # ── Resume the video via JS ──
            await _page.evaluate("document.querySelector('video')?.play()")
            return "Video phir se chalu kar diya Boss."

        else:
            return "Boss, 'pause' ya 'resume' bolo — baaki samajh nahi aata humko."

    except Exception as e:
        logger.error(f"[YouTube] Pause/Resume error: {e}")
        return f"Kuch gadbad ho gayi: {str(e)}"


# ═════════════════════════════════════════════════════════════════
#  TOOL 3: Close the YouTube browser
# ═════════════════════════════════════════════════════════════════
@function_tool()
async def close_youtube(
    context: RunContext,
) -> str:
    """YouTube browser band karta hai."""
    global _browser, _browser_context, _page

    try:
        if _browser:
            await _browser.close()
            _browser = None
            _browser_context = None
            _page = None
            return "YouTube browser band kar diya Boss."
        else:
            return "Browser toh pehle se band hai Boss."

    except Exception as e:
        logger.error(f"[YouTube] Close error: {e}")
        return f"Browser band karne mein dikkat: {str(e)}"
