#!/usr/bin/env python3
"""
Capture screenshots of all zush-prompt themes in iTerm2.

Usage:
  1. Open iTerm2
  2. Enable Python API: iTerm2 > Settings > General > Magic > Enable Python API
  3. Run: .venv/bin/python3 scripts/capture-themes.py

Requires: pip3 install iterm2 pyobjc-framework-Quartz
"""

import asyncio
import os
import subprocess
import sys

import iterm2
import Quartz
from Foundation import NSURL


REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES_DIR = os.path.join(REPO_DIR, "themes")

# Path to zush-prompt binary — adjust if needed
PROMPT_BIN = os.path.expanduser("~/.cargo/bin/zush-prompt")

# Sample commands to display for a realistic-looking terminal
SAMPLE_SESSION = [
    ("git status", 0, 0.03, [
        " M src/main.rs",
        " M src/cli.rs",
        "?? themes/new-theme.toml",
    ]),
    ("cargo build --release", 0, 4.32, [
        "   Compiling zush-prompt v1.10.0",
        '    Finished `release` profile [optimized] target(s) in 4.32s',
    ]),
    ("cargo test", 1, 0.85, [
        "running 137 tests",
        "test cli::tests::test_cli_parses ... ok",
        "test result: FAILED. 136 passed; 1 failed; 0 ignored",
    ]),
]


def find_iterm_window_id():
    """Find the CGWindowID for the frontmost iTerm2 window."""
    windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for w in windows:
        owner = w.get("kCGWindowOwnerName", "")
        if "iTerm2" in owner and w.get("kCGWindowLayer", 1) == 0:
            return w["kCGWindowNumber"]
    return None


def screenshot_window(window_id, output_path):
    """Capture a window screenshot using Quartz CGWindowListCreateImage."""
    # Capture the specific window
    image = Quartz.CGWindowListCreateImage(
        Quartz.CGRectNull,
        Quartz.kCGWindowListOptionIncludingWindow,
        window_id,
        Quartz.kCGWindowImageDefault,
    )

    if image is None:
        print(f"  Warning: CGWindowListCreateImage returned None for window {window_id}")
        return False

    # Save as PNG
    url = NSURL.fileURLWithPath_(output_path)
    dest = Quartz.CGImageDestinationCreateWithURL(url, "public.png", 1, None)
    if dest is None:
        print(f"  Warning: could not create image destination at {output_path}")
        return False

    Quartz.CGImageDestinationAddImage(dest, image, None)
    Quartz.CGImageDestinationFinalize(dest)
    return True


def render_prompt(theme, exit_code=0, exec_time=0.0):
    """Render a prompt using zush-prompt in raw mode."""
    cmd = [
        PROMPT_BIN,
        "--theme", theme,
        "--format", "raw",
        "prompt",
        "--exit-code", str(exit_code),
        "--execution-time", str(exec_time),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        return result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        print(f"  Warning: could not render prompt: {e}")
        return f"[{theme}] $ "


def build_fake_session(theme):
    """Build a fake terminal session string to echo into iTerm2."""
    lines = []
    for i, (cmd, exit_code, exec_time, output) in enumerate(SAMPLE_SESSION):
        prev_exit = 0 if i == 0 else SAMPLE_SESSION[i - 1][1]
        prev_time = 0 if i == 0 else SAMPLE_SESSION[i - 1][2]
        prompt = render_prompt(theme, exit_code=prev_exit, exec_time=prev_time)
        lines.append(prompt + cmd)
        lines.extend(output)
        lines.append("")

    # Final prompt (after the last command)
    last_exit = SAMPLE_SESSION[-1][1]
    last_time = SAMPLE_SESSION[-1][2]
    final_prompt = render_prompt(theme, exit_code=last_exit, exec_time=last_time)
    lines.append(final_prompt)

    return "\n".join(lines)


def get_themes():
    """Get list of theme names from the themes directory."""
    themes = []
    for entry in sorted(os.listdir(THEMES_DIR)):
        theme_toml = os.path.join(THEMES_DIR, entry, "theme.toml")
        if os.path.isfile(theme_toml):
            themes.append(entry)
    return themes


async def main(connection):
    app = await iterm2.async_get_app(connection)
    window = app.current_terminal_window

    if window is None:
        print("Error: No iTerm2 window found. Open iTerm2 first.")
        return

    # Create a new tab for previews so we don't interfere with the script's session
    preview_tab = await window.async_create_tab()
    preview_session = preview_tab.current_session

    # Wait for the shell to be ready in the new tab
    await asyncio.sleep(1.0)

    # Strip all shell decoration: no prompts, no command echo, no precmd hooks
    await preview_session.async_send_text(
        "export PS1='' PS2='' RPROMPT='' RPS1=''; "
        "unset precmd_functions chpwd_functions preexec_functions; "
        "precmd() { :; }; preexec() { :; }; "
        "stty -echo; clear\n"
    )
    await asyncio.sleep(0.5)

    # Find the macOS window ID for Quartz capture
    wid = find_iterm_window_id()
    if wid is None:
        print("Error: Could not find iTerm2 window ID via Quartz.")
        return

    themes = get_themes()
    print(f"Capturing {len(themes)} themes...")

    tmp_files = []

    for theme in themes:
        output_path = os.path.join(THEMES_DIR, theme, "screenshot.png")

        # Build the fake session and write to temp file
        session_text = build_fake_session(theme)
        tmp_file = f"/tmp/zush-theme-preview-{theme}.txt"
        with open(tmp_file, "w") as f:
            f.write(session_text)
        tmp_files.append(tmp_file)

        # Clear screen + scrollback, then display only the theme preview
        await preview_session.async_send_text(
            f"printf '\\033[2J\\033[3J\\033[H' && cat '{tmp_file}'\n"
        )

        # Wait for the terminal to render
        await asyncio.sleep(1.5)

        # Capture screenshot via Quartz
        if screenshot_window(wid, output_path):
            print(f"  Captured: {theme} -> {output_path}")
        else:
            print(f"  FAILED:   {theme}")

    # Cleanup temp files
    for tmp_file in tmp_files:
        try:
            os.unlink(tmp_file)
        except FileNotFoundError:
            pass

    # Close the preview tab
    await preview_session.async_send_text("stty echo; exit\n")

    print(f"\nDone! {len(themes)} screenshots saved.")


if __name__ == "__main__":
    if not os.path.isfile(PROMPT_BIN):
        # Try the debug binary
        alt = os.path.join(
            REPO_DIR, "..", "zuper-shell-prompt", "zush-prompt-rust",
            "target", "debug", "zush-prompt",
        )
        if os.path.isfile(alt):
            PROMPT_BIN = alt
        else:
            print(f"Error: zush-prompt binary not found at {PROMPT_BIN}")
            print("Build it first: cargo build --release")
            sys.exit(1)

    iterm2.run_until_complete(main)
