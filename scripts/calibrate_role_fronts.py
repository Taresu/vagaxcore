"""Measure the fronts alert on the postings you already collected, before changing its threshold.

Reads ``output/raw_jobs.json`` from your data folder, counts the fronts of each posting
exactly as the app does, and prints, per track and per ``alert_at`` (the weighted score of a mid or senior
posting; junior and internship postings keep ``junior_at``), how many postings
would warn. Then it lists some warned postings so you can read them and judge whether
each warning is fair. Nothing leaves your computer and nothing is written.

    uv run python scripts/calibrate_role_fronts.py --data-dir data
    uv run python scripts/calibrate_role_fronts.py --data-dir data --sample 30 --alert-at 4
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

from vagaxcore import pipeline
from vagaxcore.core import schemas
from vagaxcore.core.config import load_config
from vagaxcore.core.storage import read_json
from vagaxcore.scoring import role_fronts, scorer


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", default="data", help="Your VagaXcore data folder.")
    parser.add_argument("--sample", type=int, default=20, help="Warned postings to list for reading.")
    parser.add_argument("--alert-at", type=int, default=0, help="Threshold whose warned postings to list (default: the pack's).")
    parser.add_argument("--raw", action="store_true", help="Measure every collected posting, before the app's filters.")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    config = load_config(data_dir)
    jobs = schemas.extract_jobs_list(read_json(data_dir / "output" / "raw_jobs.json", []))
    if not args.raw:
        # The same exclusions the app applies before showing a posting.
        jobs = pipeline.filter_jobs(jobs, config, now=None)
    if not jobs or not config.get("role_fronts"):
        print("Nada para medir: colete vagas primeiro, e use um pacote com role_fronts.")
        return

    junior_years, internship_years = scorer.seniority_limits(config)
    thresholds = (5, 6, 7)
    totals: Counter[str] = Counter()
    warned: dict[int, Counter[str]] = defaultdict(Counter)
    listed: list[tuple[int, str, list[str]]] = []
    chosen = args.alert_at or int(config["role_fronts"].get("alert_at", role_fronts.DEFAULT_ALERT_AT))
    for job in jobs:
        level, _ = scorer.detect_seniority(
            str(job.get("title") or ""),
            str(job.get("description") or ""),
            junior_years=junior_years,
            internship_years=internship_years,
        )
        track = pipeline._classify_track(job, config)
        totals[track] += 1
        for alert_at in thresholds:
            cfg = deepcopy(config)
            cfg["role_fronts"] = {**cfg["role_fronts"], "alert_at": alert_at}
            result = role_fronts.evaluate(job, cfg, level, track)
            if result["alert"]:
                warned[alert_at][track] += 1
                if alert_at == chosen:
                    listed.append((len(result["fronts"]), str(job.get("title") or ""), result["alert"]["matches"]))

    print(f"{len(jobs)} vagas lidas em {data_dir}\n")
    print("trilha".ljust(16) + "vagas".rjust(7) + "".join(f"  alerta em {t}".rjust(14) for t in thresholds))
    for track, total in totals.most_common():
        cells = "".join(f"{warned[t][track]:>6} ({warned[t][track] / total:4.0%})" for t in thresholds)
        print(track.ljust(16) + f"{total:>7}" + cells)
    print(f"\nAté {args.sample} vagas que alertam com alert_at={chosen}, para ler e julgar:")
    for count, title, fronts in sorted(listed, reverse=True)[: args.sample]:
        print(f"- {count} frentes · {title} · {', '.join(fronts)}")


if __name__ == "__main__":
    main()
