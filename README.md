<div align="center">

<img src="src/assets/icon.svg" width="112" alt="Nimbus icon">

# Nimbus

## 🌟 always in your corner 🌟

[Documentation](https://docs.zford.dev/docs/ZFordDev/Nimbus/) · [Downloads](https://github.com/ZFordDev/Nimbus/releases/latest) · [Report a bug](https://github.com/ZFordDev/Nimbus/issues/new)

[![Release](https://img.shields.io/github/v/release/ZFordDev/Nimbus?label=release)](https://github.com/ZFordDev/Nimbus/releases/latest)
[![Checks](https://github.com/ZFordDev/Nimbus/actions/workflows/python-app.yml/badge.svg)](https://github.com/ZFordDev/Nimbus/actions/workflows/python-app.yml)
![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6b8afd)
[![License](https://img.shields.io/github/license/ZFordDev/Nimbus)](LICENSE)
[![GitHub downloads](https://img.shields.io/github/downloads/ZFordDev/Nimbus/total?style=flat-square)](https://github.com/ZFordDev/Nimbus/releases)

</div>

Nimbus keeps an eye on your system and stays out of your way.

CPU, RAM, storage, GPU, temperatures and network activity live in a small,
translucent HUD on your desktop. Drag it where you want it, choose a look that
fits your desktop, and get back to what you were doing.

## See Nimbus in action

<p align="center">
  <img src="src/assets/screenshots/01-overview.png" width="48%" alt="Nimbus overview" />
  <img src="src/assets/screenshots/03-full-hud.png" width="48%" alt="Nimbus full HUD" />
</p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=dZeHdq73dP4">
    <img src="https://img.youtube.com/vi/dZeHdq73dP4/hqdefault.jpg" width="80%" alt="Watch the Nimbus demo on YouTube" />
  </a>
  <br>
  <sub>▶️ <i>Watch Nimbus in action</i></sub>
</p>

## What Nimbus does

- Keeps CPU, RAM, storage and network activity visible at a glance
- Shows GPU usage and temperatures when your system exposes them
- Sits quietly on your desktop in a small, frameless HUD
- Lets you adjust the theme, colours, opacity and refresh rate
- Rearranges and resizes widgets right on the HUD with a built-in layout editor
- Remembers where you put it
- Lives in the system tray when you need it
- Can start automatically with Windows, macOS or Linux
- Runs as a standalone app - no Python installation required

## Download

Grab the latest stable archive for your system from the [Nimbus release portal](https://zforddev.github.io/Nimbus). Release candidates are available on the [GitHub Releases page](https://github.com/ZFordDev/Nimbus/releases).

| Platform | Release asset |
| --- | --- |
| Windows x86-64 | `nimbus-windows-x86_64.zip` |
| macOS Apple silicon | `nimbus-macos-arm64.zip` |
| macOS Intel | `nimbus-macos-x86_64.zip` |
| Linux x86-64 | `nimbus-linux-x86_64.tar.gz` |

Download, extract and launch Nimbus. No installer or Python setup required.

On Windows, launch `Nimbus.exe`. On macOS and Linux, launch `Nimbus`. Release checksums are published in `SHA256SUMS`.

> [!NOTE]
> Nimbus's standalone archives are currently unsigned. Windows SmartScreen or macOS Gatekeeper may ask you to confirm that you trust the download. Official builds are published through this repository's GitHub Releases.

## Use Nimbus

| Action | Result |
| --- | --- |
| Left-click and drag the HUD | Move Nimbus - it'll remember where you left it |
| Right-click the HUD | Open Settings or exit Nimbus |
| Tray → *Edit Layout* (or Settings → Layout) | Edit widgets live on your desktop: drag them around, resize from any corner, and snap them to a neat grid. Right-click a widget there to add or remove one. *Save* keeps the changes, *Discard* / *Esc* throws the session away |
| Double-click the tray icon | Show and raise the HUD |
| Open the tray menu | Show Nimbus, open Settings, manage autostart, or exit |

If Nimbus goes missing after you disconnect a monitor, select **Show Nimbus** in the tray menu to center it on your primary display.

Settings and layouts are stored in your operating system's application configuration directory.
Nimbus shows a warning when a save fails. You can retry a settings or layout save while Nimbus is running. If the layout save fails on exit, dismiss the warning to close Nimbus.

Want to make Nimbus a little more your own? Use the tray's *Edit Layout* to rearrange widgets, resize them from their corner, snap to the grid, and pick the disk to watch. Tune the look in Settings → Appearance - swap between bundled themes or fine-tune individual colours on top of your chosen theme. For deeper edits, `themes.json` covers the font, corner radius and colour palette, while `default_layout.json` controls the HUD size, widget order, positions and disk selection.

See the [Nimbus documentation](https://docs.zford.dev/docs/ZFordDev/Nimbus/) for examples and platform-specific notes.

## Your computer. Your data.

Nimbus runs locally.

There are no accounts, analytics, telemetry, advertising or cloud services. Your system readings are displayed on your computer and are not written to a monitoring history or transmitted anywhere.

Only your preferences, HUD position and layout files are saved on your device.

You can read the full [privacy statement](PRIVACY.md) if you'd like the details.

## Sensor support

Not every operating system or piece of hardware exposes the same sensors. Nimbus uses the information your system makes available and shows unavailable readings as such.

| Metric | Windows | macOS | Linux |
| --- | --- | --- | --- |
| CPU, RAM, disk, network | `psutil` | `psutil` | `psutil` |
| CPU temperature | WMI when exposed | `psutil` when exposed | hwmon through `psutil` |
| NVIDIA GPU usage and temperature | `nvidia-smi` | `nvidia-smi` when supported | `nvidia-smi` |
| AMD/Intel GPU usage | Windows performance counters | Unavailable fallback | Unavailable fallback |
| Other GPU temperatures | Platform sensor when exposed | Platform sensor when exposed | hwmon when exposed |

Temperature and GPU availability varies by hardware, drivers, permissions and operating system.

Wayland compositors may also prevent applications from forcing the HUD below other windows. Nimbus remains frameless and usable when that hint is ignored.

## Run from source

Want to poke around under the hood?

Nimbus requires Python 3.12 or later and a graphical desktop session.

```bash
git clone https://github.com/ZFordDev/Nimbus.git
cd Nimbus
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

python -m pip install .
nimbus
```

For development:

```bash
python -m pip install -e ".[dev]"
ruff format --check .
ruff check .
python -m pytest
python main.py
```

The test workflow runs on Windows, macOS and Linux for every pull request and push to `main`.

## Project status

Nimbus is stable and ready for everyday use on Windows, macOS and Linux.

The project is intentionally kept simple. There are no accounts or background services, and Nimbus never downloads or installs updates itself. Optional update notifications are disabled by default. When enabled, Nimbus checks GitHub for a newer stable release and lets you open its release page when one is available.

Every release is built and tested through GitHub Actions across Windows, macOS and Linux, with formatting, linting, tests and version checks completed before the release archives are created.

Want to know how Nimbus is put together? The [architecture and maintenance notes](https://docs.zford.dev/docs/ZFordDev/Nimbus/maintenance/) go into the nerdier details.

## Contributing and support

Found a bug, have an idea, or want to contribute?

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before preparing a change
- Use the [issue tracker](https://github.com/ZFordDev/Nimbus/issues) for reproducible bugs and focused feature requests
- Report vulnerabilities privately using [SECURITY.md](SECURITY.md)
- See what's changed between versions in the [changelog](CHANGELOG.md)

## License

Nimbus is open-source software released under the [MIT License](LICENSE).

Use it, learn from it, modify it or build something of your own with it.
