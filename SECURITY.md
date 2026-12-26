# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| `0.9.x` | Yes |
| `0.8.x` | Yes |
| `<= 0.7.x` | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities in public GitHub issues.

Instead, open a private report using [GitHub Security Advisories](https://github.com/Taresu/vagaxcore/security/advisories/new) with:

- A clear description of the issue and affected component/file.
- Steps to reproduce or a minimal proof of concept.
- Potential impact under VagaXcore's local-first threat model.

We aim to acknowledge reports within **5 business days** and coordinate a fix before public disclosure.

## Security Model

- VagaXcore runs locally by default (`127.0.0.1:7433`) with strict default `Host`-header validation (`localhost`, `127.0.0.1`, `::1`) to defend against DNS rebinding, no central server, no telemetry, and no mandatory external logins.
- Remote/mobile access over a private network (such as Tailscale Serve) is opt-in and protected by HMAC session cookies, rate limiting, `Origin`/`Sec-Fetch-Site` CSRF checks, and hardened response headers.
- User data (`data/`, `.env`, `.access_key`) must never be committed to Git.

## Code Signing Policy

Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

- **Official builds:** All signed Windows binaries (`VagaXcore.exe` and `VagaXcore-Setup.exe`) are built strictly from this repository (`Taresu/vagaxcore`) via GitHub Actions (`.github/workflows/release.yml`).
- **Privacy & integrity:** This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. VagaXcore runs locally by default with zero telemetry, no mass auto-apply, no cookie scraping, and no remote command execution. When triggered by the user (or an opt-in local schedule), it only sends read requests to configured public job boards (such as Gupy, Sólides, Quickin, Catho, Indeed, Glassdoor, LinkedIn public guest pages, ProgramaThor, Trampos.co, and MeuHome), checks GitHub Releases for app updates, or queries an optional user-configured BYOK search API.
- **Team roles:**
  - Committers and reviewers: [@Taresu](https://github.com/Taresu)
  - Approvers: [@Taresu](https://github.com/Taresu)
