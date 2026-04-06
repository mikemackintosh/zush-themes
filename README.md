# Zush Themes

A community theme repository for [zush-prompt](https://github.com/mikemackintosh/zush), a high-performance Zsh prompt engine.

## Available Themes

| Theme | Description |
|-------|-------------|
| [aurora](themes/aurora/) | Aurora Borealis inspired theme with flowing ethereal colors |
| [boulevard](themes/boulevard/) | Sunset boulevard theme with mixed pill and triangle separators |
| [catppuccin](themes/catppuccin/) | Catppuccin Mocha powerline theme with smooth color transitions |
| [cyberpunk](themes/cyberpunk/) | Neon-drenched cyberpunk aesthetic with hot pinks and electric blues |
| [dcs](themes/dcs/) | Oh My Posh DCS-inspired theme with powerline segments |
| [ember](themes/ember/) | Fiery theme with inverted triangle separators |
| [frost](themes/frost/) | Icy cool theme with pill-shaped segments |
| [galaxy](themes/galaxy/) | Deep space cosmic theme with nebula colors and stardust |
| [hacker](themes/hacker/) | Elite hacker terminal with amber CRT vibes and green phosphor |
| [matrix](themes/matrix/) | The Matrix-inspired green phosphor terminal aesthetic |
| [midnight](themes/midnight/) | Elegant dark purple theme with inverted triangle separators |
| [minimal](themes/minimal/) | Clean and simple single-line prompt |
| [neon](themes/neon/) | Bright electric neon colors that pop off the screen |
| [ocean-deep](themes/ocean-deep/) | Deep sea bioluminescent theme with pill separators |
| [powerline](themes/powerline/) | Classic powerline prompt with beautiful colors |
| [radioactive](themes/radioactive/) | Toxic radioactive hacker theme with pill separators |
| [remote](themes/remote/) | Colorful powerline theme for SSH/remote sessions |
| [split](themes/split/) | Split prompt with powerline left and info right |
| [starship](themes/starship/) | Starship-inspired minimal prompt with context-aware modules |
| [synthwave](themes/synthwave/) | 80s retro synthwave aesthetic with sunset colors and chrome |
| [vaporwave](themes/vaporwave/) | 90s vaporwave aesthetic with pastel colors and retro vibes |

## Installing a Theme

```bash
# List available themes
zush-prompt theme list --remote

# Install a theme
zush-prompt theme install <name>

# Activate it
export ZUSH_THEME="<name>"
```

## Contributing a Theme

1. Fork this repository
2. Create a new directory under `themes/` with your theme name
3. Add a `theme.toml` file with your theme configuration
4. Add a `README.md` with a description and screenshot
5. Update `manifest.toml` with your theme's entry
6. Submit a pull request

### Theme TOML Structure

```toml
name = "my-theme"
description = "A brief description of your theme"
author = "Your Name"
version = "1.0.0"

[colors]
bg = "#1a1b26"
fg = "#c0caf5"
success = "#9ece6a"
error = "#f7768e"
# ... add your colors

[symbols]
prompt_arrow = ">"
git_branch = ""
# ... add your symbols

[templates]
main = "your template here"
left = ""
right = ""
transient = ""
```

### Screenshot Guidelines

- Use a terminal with a dark background
- Show the prompt in a realistic working directory
- Include git status if your theme supports it
- Name the file `screenshot.png`
