# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| `1.0.x` | Yes |
| `0.9.x` | Yes |
| `<= 0.8.x` | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities in public GitHub issues.

Instead, open a private report using [GitHub Security Advisories](https://github.com/Taresu/vagaxcore/security/advisories/new) with:

- A clear description of the issue and affected component/file.
- Steps to reproduce or a minimal proof of concept.
- Potential impact under VagaXcore's local-first threat model.

We aim to acknowledge reports within **5 business days** and coordinate a fix before public disclosure.

## Security Model

- VagaXcore runs locally by default (`127.0.0.1:7433`) with strict default `Host`-header validation (`localhost`, `127.0.0.1`, `::1`) to defend against DNS rebinding, no central server, no telemetry, and no mandatory external logins.
- Remote/mobile access (same Wi-Fi or a private network such as Tailscale Serve) is opt-in. By default every device other than the computer itself needs the access key (`server.require_key_on_lan`, default `true`), then gets an HMAC session cookie, with rate limiting, `Origin`/`Sec-Fetch-Site` CSRF checks and hardened response headers. Those devices are served by [Waitress](https://docs.pylonsproject.org/projects/waitress/), not Flask's development server.
- In a container, requests from the host computer and from other devices can arrive from the same gateway address, so all of them need the key. `VAGAXCORE_TRUST_CONTAINER_GATEWAY=1` lifts that for the gateway and is safe only while the port is published to `127.0.0.1`, as in `docker-compose.yml`.
- The app's Content-Security-Policy runs only its own script files and inline scripts carrying a per-response nonce, so job text from third parties cannot run code even if escaping ever failed.
- User data (`data/`, `.env`, `.access_key`) must never be committed to Git.

## Code Signing Policy

The Windows binaries (`VagaXcore.exe` and `VagaXcore-Setup.exe`) are not code-signed (Authenticode) yet, so Windows SmartScreen may warn before the first run. `release.yml` signs them through [SignPath](https://about.signpath.io/) only when the repository has a SignPath organization configured. Signing is a [future step](#options-for-signing-the-windows-files).

- **Official builds:** All Windows binaries (`VagaXcore.exe` and `VagaXcore-Setup.exe`) are built strictly from this repository (`Taresu/vagaxcore`) via GitHub Actions (`.github/workflows/release.yml`).
- **Privacy & integrity:** This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. VagaXcore runs locally by default with zero telemetry, no mass auto-apply, no cookie scraping, and no remote command execution. When triggered by the user (or an opt-in local schedule), it only sends read requests to configured public job boards (such as Gupy, Sólides, Quickin, Catho, Indeed, Glassdoor, LinkedIn public guest pages, ProgramaThor, Trampos.co, and MeuHome), checks GitHub Releases for app updates, or queries an optional user-configured BYOK search API.
- **Why local-first:** resumes, jobs, and applications stay in `data/` on the user's computer, so there is no project server holding them that could be breached. Protecting that computer and its backups stays with the user.
- **Update integrity:** every release lists SHA-256 digests in `SHA256SUMS.txt`, and from 1.0.0 on the updater also requires the author's minisign signature (see [Release Signatures](#release-signatures)).
- **Privacy of the sites consulted:** see [Sites the app talks to](#sites-the-app-talks-to).
- **Team roles:**
  - Committers and reviewers: [@Taresu](https://github.com/Taresu)
  - Approvers: [@Taresu](https://github.com/Taresu)
  - One person holds all the roles. Pull requests from others are reviewed before merging, with extra care for build scripts and workflows.
- **What would be signed:** only `VagaXcore.exe` and `VagaXcore-Setup.exe`. The bundled `uv.exe` keeps its original file, without the project's signature.
- **Uninstalling:** the [README](README.md#primeiros-passos) explains how to remove the app, any schedule you turned on, and your data.

### Options for signing the Windows files

Reviewed on 2026-12-30 for a project kept by one person in Brazil. Except for the Store, no option removes the SmartScreen warning at once: [reputation builds with downloads](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation), and without a signature it starts over at every version.

| Option | Cost | Status for VagaXcore |
| --- | --- | --- |
| [SignPath's program for open source](https://signpath.org/terms.html) | Free | Did not accept the project for now. It reviews the project's reputation, and VagaXcore is new and little known. Apply again when it has more users; `release.yml` is ready for it. |
| [Microsoft Store, as an MSIX package](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) | Free, including the [individual account](https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/open-a-developer-account) | Possible. Microsoft signs the package and there is no SmartScreen warning. The app would first need an MSIX package, without its own updater. |
| [Certum Open Source Code Signing in the Cloud](https://shop.certum.eu/open-source-code-signing-on-simplysign.html) | 49 EUR | Possible, but paid. Signing needs codes from a phone app, which makes it harder to automate in GitHub Actions. |
| [Certificate from another authority (OV)](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) | About 150 to 300 USD a year | Too expensive for a free project. |
| [Azure Artifact Signing](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart) | About 10 USD a month | Not available: individual developers must be in the United States or Canada. |

Until then, check a download with `SHA256SUMS.txt` or with the author's signature, described below.

### Sites the app talks to

VagaXcore sends search terms, places, and page requests, taken from your settings, to the job sites you turn on. Like any visit, a request shows the site your IP address. The resume file, the Fit scores, and the applications are not sent. Searches run when you ask, or at the times you scheduled. Links reviewed on 2026-12-31:

- **Job sites:** [Gupy](https://www.gupy.io/aviso-de-privacidade-candidatos), [Sólides](https://solides.com.br/politica-de-privacidade/), [Quickin](https://www.quickin.io/politica-de-privacidade), [Indeed](https://br.indeed.com/legal?hl=pt#privacypolicy), [LinkedIn](https://www.linkedin.com/legal/privacy-policy), [ProgramaThor](https://programathor.com.br/privacy), [Trampos.co](https://trampos.co/legal/politica-privacidade), and [MeuHome](https://www.meuhome.com.br/privacidade). Catho and Glassdoor block automated reading, so check the policy on their sites.
- **Optional search with your own key:** [Tavily](https://www.tavily.com/privacy), [Serper](https://serper.dev/privacy), or [Brave Search API](https://api-dashboard.search.brave.com/documentation/resources/privacy-notice).
- **Company pages:** the original page of a job, when you paste its link or when the app checks the job there. Each company has its own policy.
- **Installation and updates:** `uv` downloads Python and the libraries the app needs, from their public repositories.
- **Update check:** [GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

## Release Signatures

GitHub's SHA-256 digest of a release file only proves that the download was not damaged: GitHub computes it for whatever was uploaded, so a release published from a stolen account or token would pass. The automatic updater therefore also checks a [minisign](https://jedisct1.github.io/minisign/) signature made with a key that never touches GitHub.

- The trusted public keys are pinned in `src/vagaxcore/core/release_signature.py` (`TRUSTED_KEYS`). If that tuple were empty, the updater would check only GitHub's digest.
- Every version that ships a key refuses updates whose files have no valid `<file>.minisig` signature by that key. The signature's trusted comment must name the file (`file:<name>`), so a signature cannot be reused for another file.
- When the key is pinned, `release.yml` publishes each new release as a **draft**, so the updater never offers a release before it is signed.

### Maintainer steps

One time:

1. Install minisign ([releases](https://github.com/jedisct1/minisign/releases), or `sudo apt install minisign` on Ubuntu).
2. Create an **Ed25519** key: `minisign -G -E` (minisign 2 or newer). Versions up to 0.12, such as the apt package, have no `-E` and create Ed25519 keys with plain `minisign -G`. The updater does not accept the post-quantum SLH-DSA keys (`minisign2.pub`, `minisign2.key`) that `minisign -G` creates by default since minisign 2. Either way, check that you got `minisign.pub` and `~/.minisign/minisign.key`.
3. Keep `~/.minisign/minisign.key` and its password off GitHub, with an offline backup. Losing it means pinning a new key in a release that is still signed with the old one.
4. Put the second line of `minisign.pub` in `TRUSTED_KEYS` and release that version. Versions before it update to it with the digest check alone; from it on, updates need the signature.

Each release, after `release.yml` creates the draft:

```bash
TAG=vX.Y.Z
gh release download "$TAG" --repo Taresu/vagaxcore --dir "sign-$TAG" --pattern 'vagaxcore*.zip' --pattern 'vagaxcore-*.whl' --pattern SHA256SUMS.txt
cd "sign-$TAG"
for f in vagaxcore*.zip vagaxcore-*.whl SHA256SUMS.txt; do minisign -S -s ~/.minisign/minisign.key -m "$f" -t "file:$f"; done
for f in vagaxcore*.zip vagaxcore-*.whl; do minisign -V -P "<public key from minisign.pub>" -m "$f"; done
gh release upload "$TAG" --repo Taresu/vagaxcore ./*.minisig
gh release edit "$TAG" --repo Taresu/vagaxcore --draft=false
```

Anyone can check a download the same way: `minisign -V -P <public key> -m vagaxcore.zip`.
