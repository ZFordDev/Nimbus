# Security Policy

Nimbus welcomes responsible reports that help keep its users and systems safe.

## Supported versions

Nimbus is currently in early development and does not yet have a stable release.

Security fixes target the current development branch and, once available, the latest stable release. Older releases, forks, modified builds and unofficial distributions may not receive fixes.

## Report a vulnerability privately

Use [GitHub's private vulnerability reporting](https://github.com/ZFordDev/Nimbus/security/advisories/new) whenever possible.

If that form is unavailable, email [zforddev@gmail.com](mailto:zforddev@gmail.com) with `Nimbus security report` in the subject line.

Do not open a public issue, discussion or pull request for an unpatched vulnerability. Include the affected version and platform, potential impact, reproduction steps or a minimal proof of concept, and any useful logs with personal information, location data and credentials removed.

Reports made in good faith should avoid accessing data that is not yours, disrupting other systems or causing harm.

The maintainer will review the report, attempt to reproduce it, prepare a fix or mitigation when appropriate, and coordinate disclosure through the original private channel.

## Scope

This policy covers Nimbus's source code and official GitHub Release archives, including:

- Configuration and layout file handling
- Weather provider integration and network requests
- Weather response parsing and validation
- Provider credential handling
- Autostart integration
- Packaging and bundled dependencies
- Update notifications

The planned official Nimbus weather service will also fall within scope once operational.

The following are generally outside scope unless they create a vulnerability in an official Nimbus build:

- Unsupported versions, forks, and modified or unofficial builds
- Vulnerabilities that require an already-compromised operating system
- Inaccurate weather readings or forecasts
- Outages or availability issues with third-party weather providers
- Vulnerabilities within independently operated weather services
- Reports that identify an outdated dependency without demonstrating relevant impact

## Security characteristics

Nimbus is designed to run without administrator privileges or an exposed listening network service.

Preferences, HUD positions, layouts and provider configurations are stored locally.

The `--pp open-meteo` development command makes an outgoing HTTPS request to Open-Meteo using sample or user-supplied coordinates. It validates the JSON response before writing it to stdout.

While a weather view is enabled, the desktop HUD makes outgoing HTTPS requests to Open-Meteo using the configured forecast coordinates. Forecasts are held in memory for the current session. Third-party providers may have their own security and privacy practices.

Nimbus is intended to support alternative weather providers and self-hosted services without requiring continued access to the official Nimbus weather service.

The optional update notification inherited from Glint checks GitHub's public Releases API when enabled by the user. It does not automatically download or install updates.

## Release integrity

Nimbus does not currently publish stable releases.

Official releases will be distributed through [GitHub Releases](https://github.com/ZFordDev/Nimbus/releases). Release verification instructions will be documented once the packaging and distribution process is established.

## Development status

Nimbus is in early development. Its security characteristics and supported functionality may change as weather provider integration and the official weather service are implemented.

This policy will be updated as development progresses.
