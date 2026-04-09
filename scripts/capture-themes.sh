#!/bin/bash
#
# Capture screenshots of all zush-prompt themes.
#
# Usage: ./scripts/capture-themes.sh
#
# Renders each theme with sample output, then captures the
# frontmost window automatically using screencapture.
#

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
THEMES_DIR="$REPO_DIR/themes"

# Find zush-prompt binary
if command -v zush-prompt &>/dev/null; then
    PROMPT_BIN="zush-prompt"
elif [[ -x "$REPO_DIR/../zuper-shell-prompt/zush-prompt-rust/target/release/zush-prompt" ]]; then
    PROMPT_BIN="$REPO_DIR/../zuper-shell-prompt/zush-prompt-rust/target/release/zush-prompt"
elif [[ -x "$REPO_DIR/../zuper-shell-prompt/zush-prompt-rust/target/debug/zush-prompt" ]]; then
    PROMPT_BIN="$REPO_DIR/../zuper-shell-prompt/zush-prompt-rust/target/debug/zush-prompt"
else
    echo "Error: zush-prompt not found. Build it first."
    exit 1
fi

echo "Using: $PROMPT_BIN"

# Get the CGWindowID of the frontmost iTerm2 window
WINDOW_ID=$(osascript -e 'tell app "iTerm2" to id of window 1' 2>/dev/null)
if [[ -z "$WINDOW_ID" ]]; then
    echo "Error: Could not get iTerm2 window ID. Is iTerm2 running?"
    exit 1
fi
echo "iTerm2 window ID: $WINDOW_ID"

render_prompt() {
    local theme="$1" exit_code="$2" exec_time="$3"
    "$PROMPT_BIN" --theme "$theme" --format raw prompt \
        --exit-code "$exit_code" --execution-time "$exec_time" 2>/dev/null
}

build_preview() {
    local theme="$1"

    render_prompt "$theme" 0 0
    printf "git status\n"
    printf " M src/main.rs\n"
    printf " M src/cli.rs\n"
    printf "?? themes/new-theme.toml\n"
    printf "\n"
    render_prompt "$theme" 0 0.03
    printf "cargo build --release\n"
    printf "   Compiling zush-prompt v1.10.0\n"
    printf "    Finished \`release\` profile [optimized] target(s) in 4.32s\n"
    printf "\n"
    render_prompt "$theme" 0 4.32
    printf "cargo test\n"
    printf "running 137 tests\n"
    printf "test cli::tests::test_cli_parses ... ok\n"
    printf "test result: FAILED. 136 passed; 1 failed; 0 ignored\n"
    printf "\n"
    render_prompt "$theme" 1 0.85
}

capture_count=0
total=$(find "$THEMES_DIR" -name "theme.toml" | wc -l | tr -d ' ')

for theme_dir in "$THEMES_DIR"/*/; do
    theme="$(basename "$theme_dir")"
    [[ -f "$theme_dir/theme.toml" ]] || continue

    output="$theme_dir/screenshot.png"
    capture_count=$((capture_count + 1))

    # Clear screen and render the preview directly (no temp files)
    clear
    build_preview "$theme"

    # Let the terminal finish rendering
    sleep 0.3

    # Capture just the iTerm2 window (no sound, no shadow)
    screencapture -x -o -l "$WINDOW_ID" "$output"

    printf "\r  [%d/%d] Captured: %s\n" "$capture_count" "$total" "$theme"
done

echo ""
echo "Done! $capture_count screenshots saved."
echo "Screenshots are at: $THEMES_DIR/*/screenshot.png"
echo ""
echo "Tip: If screencapture fails, make sure iTerm2 has Screen Recording"
echo "permission in System Settings > Privacy & Security > Screen Recording."
