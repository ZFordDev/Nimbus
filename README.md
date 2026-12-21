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

Current weather lives in a small, translucent HUD on your desktop. Drag it where you want it, choose a look that fits your desktop, and get back to what you were doing.

This early build shows live temperature and conditions from Open-Meteo. It starts with a public sample location in Brisbane. To see your local weather, enter your latitude and longitude under **Settings > Weather Location** and choose **Use this location**.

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
| Right-click the HUD | Refresh weather, edit the layout, open Settings or exit Nimbus |
| Double-click the tray icon | Show and raise the HUD |
| Open the tray menu | Show Nimbus, open Settings, manage autostart or exit |

If Nimbus goes missing after you disconnect a monitor, select **Show Nimbus** in the tray menu to centre it on your primary display.

Settings and layouts are stored in your operating system's application configuration directory.

Nimbus lets you retry failed settings saves. Open **Edit Layout** to move or resize the Current Conditions view. Right-click while editing to add or remove a view, then choose **Save** to keep your layout.

## Your computer. Your data.

Nimbus runs locally, but weather doesn't.

Your preferences, HUD position, layout and provider configuration are stored on your device.

When Current Conditions is enabled, Nimbus sends the forecast coordinates to Open-Meteo on launch and about every 15 minutes. If a refresh fails, the HUD can show the last forecast fetched during that session.

Open-Meteo is the default for development builds. A weather service operated by ZFordDev is planned.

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

Nimbus keeps Glint's desktop HUD and tray controls. Current conditions work today, with more weather views and providers in development.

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
