# Technical decisions

[Leia em português](DECISOES.md)

Why VagaXcore was built this way. Each item gives the problem, the choice, and what it costs. Read the reason before changing one of these parts: some look odd on purpose.

## Data stays on the person's computer

- **Problem:** a resume brings together contact details and work history. A server holding many of them becomes a target.
- **Choice:** everything stays in `data/`, on the person's computer. The project has no server with this data and no telemetry.
- **Cost:** people look after their own backups, and we do not know how many use it or where it fails unless someone tells us.

## The score follows fixed rules

- **Problem:** a score without a reason does not help anyone decide whether to apply.
- **Choice:** four criteria add up from 0 to 100 (`scoring/fit_engine.py`). The same job with the same profile gets the same score, and every point is explained.
- **Cost:** Fit only recognizes the terms listed in the packs (`packs/`). A missing synonym counts as a gap until someone adds it.

## The publication date and the date the app saw a job are different things

- **Problem:** an old job the app only found today would look new.
- **Choice:** `core/freshness.py` keeps them apart. The screen only says "Publicada" (published) when the source gives the date. Otherwise it says "Data não verificada" (date not verified).
- **Cost:** many jobs have no date, because not every source gives one.

## Updates check a signature made outside GitHub

- **Problem:** GitHub computes the SHA-256 of any file that is published. That catches a damaged download, but not a release published by someone who broke into the account.
- **Choice:** each release is signed with a minisign (Ed25519) key kept outside GitHub. The updater carries the public key and refuses anything that does not match. In Git installs, Git itself does the checking.
- **Cost:** publishing means signing the files by hand. If the key is lost, replacing it takes a release signed with the old one. Minisign also does not remove the SmartScreen warning, which depends on another kind of signature.

## The update step of the `.bat` lives in one block

- **Problem:** `cmd.exe` reads a `.bat` bit by bit while running it. The update replaces that file midway, and `cmd` would go on from a point that no longer exists.
- **Choice:** in `iniciar-windows.bat`, everything between the end of the program and the jump to `:run` sits inside a single `if ( ... )` block, which `cmd` loads whole before running. `iniciar-linux.sh` uses the same idea with `{ ... }`.
- **Cost:** that part is harder to read, and splitting the block breaks the update.

## Files are replaced in one step, under a lock

- **Problem:** a power cut in the middle of a write would leave half a file, and a scheduled collection may write while the app is open. `fcntl` does not exist on Windows.
- **Choice:** the text goes to a temporary file that then replaces the original (`atomic_write_text`). The lock uses `filelock`, which works on Windows, macOS, and Linux. On Windows, the replacement is retried when another program holds the file for a moment.
- **Cost:** `.lock` files show up next to the data.

## Company pages are read from the address already checked

- **Problem:** in the optional reading of company pages, a malicious link could point to the router or a local service. Checking the address and then asking the DNS again would let the second answer be a different one (*DNS rebinding*).
- **Choice:** `sources/employer_page.py` asks the DNS once, refuses internal or reserved addresses, and connects to exactly the address it checked.
- **Cost:** pages that only exist on an internal network are not read.
