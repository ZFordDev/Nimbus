<div align="center">

<img src="src/assets/icon.svg" width="112" alt="Nimbus icon">

# Nimbus

## ⛈️🌦️ Never under the weather 🌦️⛈️

[Report a bug](https://github.com/ZFordDev/Nimbus/issues/new)

![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6b8afd)
[![License](https://img.shields.io/github/license/ZFordDev/Nimbus)](LICENSE)
![Status](https://img.shields.io/badge/status-early%20development-orange)

</div>

Nimbus aims to keep an eye on the sky and your desktop clean.

Your local weather and forecasts will live in a small, translucent HUD on your desktop. Drag it where you want it, choose a look that fits your desktop, and get back to what you were doing.

> **A little heads-up:** Nimbus is in early development. It's built on the foundations of Glint and, right now, there's still a lot more Glint than Nimbus under the hood.

## See Nimbus in action

🚧👷🛠️ I'm working on it. Check back later! 🛠️👷🚧

## What Nimbus aims to do

- Keep your local weather and forecasts visible at a glance
- Support interchangeable weather providers
- Sit quietly on your desktop in a small, frameless HUD
- Let you adjust the theme, colours and opacity
- Rearrange and resize widgets right on the HUD with a built-in layout editor
- Remember where you put it
- Live in the system tray when you need it
- Start automatically with Windows, macOS or Linux

Much of the desktop functionality is inherited from Glint. The weather-specific functionality is still under development.

## Use Nimbus

Nimbus inherits the following desktop controls from Glint. These may change as development progresses.

| Action | Result |
| --- | --- |
| Left-click and drag the HUD | Move Nimbus, it'll remember where you left it |
| Right-click the HUD | Open Settings or exit Nimbus |
| Tray → *Edit Layout* (or Settings → Layout) | Edit widgets live on your desktop: drag them around, resize them and snap them to a neat grid. Right-click a widget to add or remove one. *Save* keeps your changes, while *Discard* or *Esc* throws the session away |
| Double-click the tray icon | Show and raise the HUD |
| Open the tray menu | Show Nimbus, open Settings, manage autostart or exit |

If Nimbus goes missing after you disconnect a monitor, select **Show Nimbus** in the tray menu to centre it on your primary display.

Settings and layouts are stored in your operating system's application configuration directory.

Nimbus inherits Glint's save-failure handling, allowing you to retry failed settings and layout saves rather than silently losing your changes.

## Your computer. Your data.

Nimbus runs locally, but weather doesn't.

Your preferences, HUD position, layout and provider configuration are stored on your device.

To retrieve weather information, Nimbus will need an internet connection and will periodically send your configured weather location to your selected provider.

The plan is for Nimbus to use a weather service operated by ZFordDev by default, giving you an out-of-the-box experience without requiring an account or API key.

You're not locked into our service. Nimbus is being designed to support alternative weather providers and self-hosted instances. If we ever disappear, there's no reason your weather widget should disappear with us.

There are no plans to introduce analytics, advertising or behavioural tracking.

You can read the [privacy statement](PRIVACY.md) for more details as development progresses.

## Run from source

Want to poke around under the hood?

Nimbus requires Python 3.12 or later and a graphical desktop session.

Keep in mind that you're running an early development build, not a finished weather application.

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

Cross-platform testing is planned for Windows, macOS and Linux.

## Project status

It's early days!

Nimbus started as a derivative of Glint, giving it a solid foundation without having to reinvent the wheel. Right now, the focus is on removing system monitoring functionality and building the weather provider architecture.

There's plenty of work ahead. Check back soon for more details and a bunch of issues you can jump into if you'd like to help out.

## Contributing and support

Found a bug, have an idea, or want to contribute?

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before preparing a change
- Use the [issue tracker](https://github.com/ZFordDev/Nimbus/issues) for reproducible bugs and focused feature requests
- Report vulnerabilities privately using [SECURITY.md](SECURITY.md)
- Follow the project's development in the [changelog](CHANGELOG.md)

## Acknowledgements

Nimbus is built on the foundations of [Glint](https://github.com/ZFordDev/Glint), retaining its original commit history and contributor attribution.

The initial concept was inspired in part by [desktop-weather-widget](https://github.com/malkosvetnik/desktop-weather-widget) by malkosvetnik.

Thanks to the developers and contributors whose work helped get Nimbus off the ground.

## License

Nimbus is open-source software released under the [MIT License](LICENSE).

Use it, learn from it, modify it or build something of your own with it.
