# Contributing to Nimbus

Thank you for helping improve Nimbus!

Bug reports, platform testing, documentation, design feedback and focused code contributions are all welcome.

Nimbus is still in early development, so there's plenty to build and plenty of room to help shape it.

Please report security vulnerabilities privately using [SECURITY.md](SECURITY.md). Nimbus also follows the broader [ZFordDev project standards](https://github.com/ZFordDev/ZFordDev/blob/main/STANDARDS.md).

## Before you begin

- Search the [issue tracker](https://github.com/ZFordDev/Nimbus/issues) for an existing report or discussion.
- Open an issue before starting a substantial feature or architectural change.
- Keep changes aligned with Nimbus's goal of being a lightweight, privacy-conscious desktop weather application.
- Remember that Nimbus is built on Glint's foundations. Some inherited functionality is still being replaced.
- Never include private information, API keys, precise personal locations, usernames, hostnames or unrelated logs in reports.

If you're unsure whether an idea fits the project, open an issue and let's talk about it.

## Development setup

Nimbus requires Python 3.12 or later and a graphical desktop session.

```bash
git clone https://github.com/ZFordDev/Nimbus.git
cd Nimbus
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

python -m pip install -e ".[dev]"
python main.py
```

Create a focused branch from the latest `main` branch:

```bash
git switch -c fix/short-description
```

For new features, use a descriptive branch name such as `feat/weather-provider`.

## Making changes

A few things to keep in mind:

- Keep pull requests limited to one logical change.
- Preserve the existing HUD, Settings and layout functionality unless a change is intentional.
- Handle network failures, missing weather data and unavailable providers gracefully.
- Keep platform-specific imports and behaviour isolated behind runtime checks.
- Avoid heavy dependencies unless the benefit justifies their download size and maintenance cost.
- Keep drawing and presentation logic separate from weather retrieval and provider integration.
- Design weather integrations so additional providers can be added without rewriting the HUD.
- Avoid blocking the UI while fetching weather information.
- Update the README and DocsHub documentation when behaviour, packaging or platform support changes.
- Update `PRIVACY.md` and `SECURITY.md` when network behaviour, data handling, storage or dependencies change.

### Adding weather providers

Nimbus is being designed around interchangeable weather providers.

The planned default provider will use a weather service operated by ZFordDev, but users should also be able to configure compatible alternatives, including self-hosted services.

When adding a provider, follow these requirements.

- Don't hard-code dependencies on the default ZFordDev service.
- Follow the provider's published licensing requirements and API usage terms.
- Include appropriate attribution and a link to the weather data source.
- Respect documented rate limits and usage restrictions, and avoid unnecessary requests.
- Keep provider configuration under the user's control and let users supply their own credentials when required.
- Keep private and shared API credentials out of the source code.
- Document any provider-specific setup requirements or limitations.
- Treat responses from external providers as untrusted data.
- Handle missing fields, timeouts, rate limits and malformed responses.
- Keep provider-specific behaviour separate from the shared weather data model.
- Don't expose API keys or sensitive location information in logs.

In your pull request, link to the provider's API documentation, licence and usage terms. We only accept providers that can be integrated responsibly and meet these requirements.

The provider interface is still being designed. Discuss major changes before committing to a particular architecture.

### Privacy and security

Nimbus needs network access for weather updates, but that doesn't mean it needs unnecessary data collection.

Changes introducing telemetry, analytics, location history, persistent tracking or new external services require prior discussion.

New network behaviour should be documented so users know what information leaves their computer and why.

## Testing

Run the automated checks before opening a pull request:

```bash
ruff format --check .
ruff check .
python -m pytest
```

Also launch Nimbus and manually exercise the affected workflow.

Platform-sensitive changes should be tested on Windows, macOS and Linux when possible. If you cannot test a platform, say so clearly in your pull request.

For UI changes, check HUD dragging, Settings, tray restoration, opacity, themes, layout editing, colour overrides and behaviour when display data is unavailable.

For weather-related changes, consider testing:

- Successful weather retrieval
- Missing or incomplete weather data
- Network disconnections and timeouts
- Invalid provider responses
- Provider configuration changes
- Refresh behaviour and recovery after failures

Not all weather functionality exists yet. Test what's implemented and clearly identify anything you couldn't verify.

## Releases

Nimbus is currently in early development and does not yet have a stable weather release.

Version information is maintained in `pyproject.toml`.

The release and packaging process is being reviewed as Nimbus moves away from Glint. Please don't assume inherited workflows or release scripts are ready for production use.

Release procedures will be documented here once the first Nimbus build pipeline has been established and tested.

## Pull requests

1. Push your branch and open a pull request against `main`.
2. Explain what changed, why it changed and how it was tested.
3. Link related issues with a keyword such as `Fixes #123` when appropriate.
4. Include screenshots for visible HUD or Settings changes.
5. Keep unrelated formatting and refactoring out of the pull request.

Clear, present-tense commit messages are appreciated.

You don't need to write an essay. A useful description and a little testing information go a long way.

## Good bug reports

Please include:

- Nimbus version, commit or development branch
- Whether you're running from source or a packaged build
- Operating system, version, architecture, desktop environment and display server where relevant
- Weather provider and configuration details relevant to the issue, without including credentials
- Clear reproduction steps and expected versus actual behaviour
- Relevant logs or screenshots with personal information removed

For network-related issues, mention whether the problem occurs consistently or only when using a particular provider.

## A note about development

Nimbus began with Glint's desktop HUD and is gradually becoming its own application.

That means you may encounter old monitoring code, incomplete weather functionality or documentation that hasn't caught up yet.

If you spot something left over from Glint, feel free to open an issue. Cleaning up the foundations is part of the work too.

Thanks for contributing to Nimbus. Every improvement helps bring it a little closer to the sky.
