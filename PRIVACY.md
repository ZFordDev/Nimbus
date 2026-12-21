# Nimbus Privacy Statement

**Status:** Draft - Nimbus is in early development  
**Last updated:** 8 December 2026

## Privacy by design

Nimbus is a desktop weather application being built with privacy and user control in mind.

Your desktop, your configuration, your choice of weather provider.

Unlike a fully offline application, Nimbus will need to communicate with a weather service to retrieve forecasts and current conditions. We aim to keep those requests limited to the information needed to provide weather updates.

Nimbus is still in early development. This statement describes the intended privacy model, which will be reviewed as features and services are implemented.

## What Nimbus needs

To display weather information, Nimbus is planned to use:

- Your configured weather location, such as a city or coordinates
- Your preferred weather provider
- Weather information returned by that provider
- Your chosen update interval and display preferences

Nimbus will periodically request updated weather information for your configured location.

You will be able to choose which supported provider Nimbus contacts, including compatible self-hosted services.

## What Nimbus stores locally

Nimbus inherits its local configuration system from Glint.

This includes:

- HUD position, size and layout
- Theme, colours and opacity
- Display preferences
- Application settings

Your chosen coordinates and weather provider are stored locally. The latest forecast is held in memory during the desktop session.

Configuration and layout files are stored in your operating system's application configuration directory.

Nimbus does not plan to synchronise these files to a cloud account.

## Weather providers and network requests

The development command `--pp open-meteo` sends one forecast request to Open-Meteo using public Brisbane sample coordinates or coordinates you supply. The command writes the response to the terminal and does not read your device location or save the forecast. Open-Meteo may receive your IP address as part of the request. See [Open-Meteo's terms and privacy information](https://open-meteo.com/en/terms).

The desktop HUD uses Open-Meteo by default. With a weather view enabled, it requests a forecast at launch and about every 15 minutes, or when you choose to refresh. It uses the same public Brisbane sample until you set your own coordinates in Settings.

Nimbus is being designed to support multiple weather providers.

Nimbus Core is the planned weather service operated by ZFordDev.

Weather requests will contain the location information needed to retrieve relevant weather data.

As with ordinary internet requests, the receiving service and its hosting infrastructure may also receive network information such as your IP address.

Different providers may have different privacy policies, logging practices and data retention periods.

If you configure a third-party or self-hosted provider, requests will be directed to that service rather than the default ZFordDev weather service.

The official weather backend's logging and retention policies will be documented before public deployment.

## Accounts, analytics and advertising

Nimbus is being developed without:

- Mandatory accounts or sign-in
- Behavioural analytics or advertising trackers
- Advertising
- Cloud synchronisation of personal settings
- A requirement to use the official ZFordDev weather provider

The intention is to collect only what is necessary to deliver the weather information you've requested.

## Update checking

Nimbus inherits an optional update notification feature from Glint.

When enabled, this feature contacts GitHub's public Releases API to check for newer versions.

GitHub may process normal request metadata under its [privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement).

Nimbus does not intend to send your configured weather location, layouts or preferences as part of update checks.

The existing update mechanism does not automatically download or install releases.

## Your choices

Nimbus is being designed to let you:

- Choose your weather provider
- Use a compatible self-hosted service
- Change or remove your configured weather location
- Control how frequently weather information is refreshed
- Keep your application preferences on your own device

Without a weather provider or internet connection, live weather updates will not be available.

## Development status

Nimbus is not yet a finished weather application.

The weather provider system, default backend and related privacy protections are still being developed.

This statement will be updated to reflect the actual implementation before Nimbus's first public weather release.

## Questions

For privacy questions, open an issue at [github.com/ZFordDev/Nimbus/issues](https://github.com/ZFordDev/Nimbus/issues) or inspect the [source code](https://github.com/ZFordDev/Nimbus).

For potentially sensitive security or privacy vulnerabilities, please use the private reporting instructions in [SECURITY.md](SECURITY.md).
