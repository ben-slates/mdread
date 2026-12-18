# mdread

A terminal Markdown reader that copies code blocks cleanly.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/ben-slates/mdread)](https://github.com/ben-slates/mdread/releases/latest)

![mdread demo](assets/terminal-demo.svg)

## Overview

mdread renders Markdown files in the terminal and adds a copy button to every code block. Commands are copied exactly as written, without the box borders, indentation or trailing spaces that mouse selection picks up in most terminal viewers.

It is built with [Textual](https://github.com/Textualize/textual) and [Rich](https://github.com/Textualize/rich), and is aimed at anyone who follows install guides, runbooks or documentation from the command line.

## Features

- Interactive reader with a COPY button on each code block
- Command picker mode for copying a command by number
- Plain print mode for non-interactive output
- Automatic clipboard support on Wayland, X11 and over SSH or tmux (OSC 52)
- Packages for Debian, Kali, Ubuntu and Arch, plus a source installer

## Installation

### APT (Debian, Kali, Ubuntu)

```bash
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://ben-slates.github.io/mdread/mdread.gpg | sudo tee /etc/apt/keyrings/mdread.gpg > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/mdread.gpg] https://ben-slates.github.io/mdread stable main" | sudo tee /etc/apt/sources.list.d/mdread.list > /dev/null
sudo apt update
sudo apt install mdread
```

### Standalone package

Download the package for your distribution from the [Releases](https://github.com/ben-slates/mdread/releases/latest) page.

Debian, Kali, Ubuntu:

```bash
sudo apt install ./mdread_*_all.deb
```

Arch Linux:

```bash
sudo pacman -U ./mdread-*-any.pkg.tar.zst
```

### From source

```bash
git clone https://github.com/ben-slates/mdread.git
cd mdread
./install.sh
```

Run the script as a normal user for a user install, or with `sudo` for a system-wide install.

The installer never runs `pip` against the system Python. It uses distribution-provided `rich` and `textual` packages when available. Otherwise, a normal user install creates a private virtual environment under `~/.local/share/mdread/venv` and installs the exact, hash-pinned dependencies from `requirements.txt` with `pip --require-hashes`. A system-wide (`sudo`) install requires `rich` and `textual` to be installed through the system package manager first, for example:

```bash
sudo apt install python3-rich python3-textual
```

## Usage

```text
mdread [options] FILE
```

| Command                     | Description                                         |
| --------------------------- | --------------------------------------------------- |
| `mdread FILE`               | Open the file in the interactive reader             |
| `mdread -c FILE`            | List the command blocks and copy one by number      |
| `mdread --copy FILE`        | Same as `-c`                                        |
| `mdread --no-pager FILE`    | Print the rendered Markdown to the terminal         |

### Interactive reader

```bash
mdread README.md
```

Each code block has a COPY button in its top-right corner. Click it, or navigate to it, to copy the command to the system clipboard, then paste with `Ctrl+V` or `Ctrl+Shift+V`. Press `q` to quit.

### Command picker

```bash
mdread -c README.md
```

Lists every command block with a number. Enter a number and press `Enter` to copy that command.

### Print mode

```bash
mdread --no-pager README.md
```

## Clipboard support

mdread selects a clipboard method automatically:

| Environment | Method                   |
| ----------- | ------------------------ |
| Wayland     | `wl-copy`                |
| X11         | `xclip`                  |
| Fallback    | OSC 52 terminal sequence |

OSC 52 works over SSH and inside tmux in terminals that support it.

## Updating

APT:

```bash
sudo apt update && sudo apt upgrade
```

Source (from the `mdread` directory):

```bash
git pull
./install.sh
```

If the original installation was system-wide with `sudo`, update the system dependencies through your package manager first, then run `sudo ./install.sh`. The installer refuses to install Python dependencies with `pip` as root.

Standalone package: download the new release and install it the same way as before.

## Uninstallation

User install:

```bash
./uninstall.sh
```

System-wide install:

```bash
sudo ./uninstall.sh
```

## Contributing

Bug reports and pull requests are welcome. Please open an [issue](https://github.com/ben-slates/mdread/issues) to discuss larger changes before submitting a pull request.

## Authors

- [ben-slates](https://github.com/ben-slates)
- [msaadraj](https://github.com/msaadraj)

## License

Released under the [MIT License](LICENSE).
