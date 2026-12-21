# Changelog

---

## [Unreleased]

### Added

- A Weather Location tab in Settings with a setup placeholder.
- A shared weather provider interface and offline stubs for Nimbus Core, Open-Meteo and the Bureau of Meteorology. Nimbus Core is the planned default.
- A permanent provider attribution footer on the HUD. It shows the selected provider and status until weather data is available, then credits the source attached to the forecast.
- A `--pp open-meteo` development command that prints raw forecast JSON from the terminal.
- Live Open-Meteo current conditions, editable forecast coordinates and a working HUD layout editor.

### Changed

- Rebranded the app as Nimbus with a new icon and the `nimbus` command.
- Replaced Glint's system monitoring HUD with a compact `coming soon please wait` placeholder. The tray, themes and saved window position carry over.
- Updated the project docs for Nimbus and added contribution guidelines for weather providers.

### Fixed

- Corrected the package metadata lookup used for version and update checks in installed builds.

---

## History

Nimbus was derived from [Glint](https://github.com/ZFordDev/Glint) on 5 December 2026.

- **Base version:** Glint 1.0.8rc1
- **Base commit:** [c6c7b24](https://github.com/ZFordDev/Glint/commit/c6c7b24617cf8c206713ae6e7823d16a40b3dc0c)
- **Base commit date:** 3 December 2026
- **Last upstream change:** Merge pull request #39 - Clear build warnings

Nimbus retains Glint's original commit history and contributor attribution but is independently developed as a desktop weather widget.
