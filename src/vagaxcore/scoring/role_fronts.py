"""Count the distinct fronts of work that one posting requires.

A front is a field that usually has its own person or team: offensive security,
a SOC, incident forensics, software development, design. Security is
multidisciplinary, so one or two fronts are normal. A posting whose required
items cover many of them describes a team, not a role, and that is worth a
warning before the candidate spends time on it.

Rules, all pack-owned under ``role_fronts``:
  - only the title and what the posting requires count; what it calls a plus does not;
  - words that only look like a front (``design patterns``) never count;
  - each front belongs to an ``area``; fronts from the posting's own area count 1 and
    fronts from other areas count ``other_weight`` (2), because a SOC analyst who also
    handles IAM and GRC is common, and one who also builds the frontend is not;
  - ``wide_at`` fronts give a neutral "broad posting" badge, a weighted score of
    ``alert_at`` a warning;
  - junior and internship postings warn at ``junior_at`` fronts, leadership one step later;
  - a posting that declares one person covers the field (``generalist_signals``, such as
    "first security hire") gets only the neutral badge: its breadth is the job, not a trick;
  - people the role works with are not work it does: "junto com back end, front end e QA"
    is dropped before matching;
  - ``home_only_signals`` count only when the front is in the posting's own area
    ("resposta a incidentes" is a SOC task in a security job and an outage in an SRE job);
  - in another area, a match qualified by a word of the home area (``area_qualifiers``)
    is that area's own work: "segurança para containers e infraestrutura como código";
  - opposite sides in one role (``conflicting_pairs``, such as attack and defense) add
    one point to the weighted score;
  - a title that names a hybrid role (``bundles``, such as DevSecOps) counts its fronts as
    one; an audit, risk or compliance title (``reviewer_titles``) reviews its own area,
    so that area counts once; a talent pool (``pool_titles``) is not a role at all.

The Fit score never changes because of a front count.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import Any

from vagaxcore.scoring.optional_terms import split_requirements

DEFAULT_WIDE_AT = 3
DEFAULT_ALERT_AT = 6
DEFAULT_JUNIOR_AT = 3
DEFAULT_OTHER_WEIGHT = 2
LEADERSHIP_LEVELS = frozenset({"specialist"})
EARLY_LEVELS = frozenset({"junior", "misleading_junior", "internship"})


def _fold(text: str) -> str:
    plain = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().casefold()
    plain = re.sub(r"<[^<>]+>", " ", plain)
    return " ".join(plain.replace("-", " ").split())


@lru_cache(maxsize=4096)
def _pattern(term: str) -> re.Pattern[str]:
    words = [re.escape(word) for word in _fold(term).split()]
    return re.compile(rf"(?<![a-z0-9]){' '.join(words)}(?![a-z0-9])")


def _settings(config: dict[str, Any]) -> dict[str, Any]:
    value = config.get("role_fronts")
    return value if isinstance(value, dict) else {}


def _int(value: Any, default: int) -> int:
    try:
        return max(2, int(value))
    except (TypeError, ValueError):
        return default


# Headings that open a part about the company, its team or the hiring process,
# or a list of pluses. What follows them, up to the next heading about the role,
# is not asked of the candidate: "Core Tech Stack: React, .NET" describes the team.
_SKIP_HEADINGS = re.compile(
    r"^\W*(?:about the company|about us|sobre a empresa|sobre nos|quem somos|nossa empresa|"
    r"(?:project'?s )?core tech stack|engineering team|nosso time|nossa stack|stack da empresa|"
    r"benefits|beneficios|o que oferecemos|we offer|interview process|processo seletivo|etapas do processo|"
    r"highlights|key details|bonus skills|nice to have|diferenciais|desejaveis?|seria um diferencial)\b[^.;]{0,60}$"
)
_ROLE_HEADINGS = re.compile(
    r"^\W*(?:requirements|requisitos|qualifica|responsibilities|responsabilidades|atribuic|atividades|"
    r"about the role|sobre a vaga|o que voce vai fazer|what you will do|what you'll do|descricao da vaga)\b[^.;]{0,60}$"
)


# "Junto com tech lead, back end, front end e QA": people the role works with, not work it does.
# "Interesse em dados" and "estudar DevOps": what the person will learn, not work asked of them.
_COLLABORATION = re.compile(
    r"\b(?:junto (?:com|a|ao|aos|as)|em parceria com|em conjunto com|em colaboracao com|colaborando com|colaborar com|"
    r"colabora(?: ativamente)? com|"
    # The course the person studies: "cursando Design Gráfico, Design de Interfaces ou Ciência de Dados".
    r"(?:ensino superior|graduacao|curso superior|cursando|formacao|bacharelado|tecnologo|faculdade)"
    r"(?: completo| completa| em andamento| completa ou em andamento)?(?: em| de)\b|"
    # The company describing what it sells: "oferecendo soluções em desenvolvimento de software".
    r"oferecendo|oferecemos|oferece solucoes|somos (?:uma|um|a|o)|atuamos (?:com|em|no|na)|"
    # "Empresa de software de faturamento e contas a pagar" is the product, not the task.
    r"(?:^|(?<=\. ))empresa (?:de|do|da|que)|"
    r"(?:times|squads|equipes) (?:multidisciplinares|multifuncionais)|"
    r"interesse (?:em|por|na|no|nas|nos)|vontade de aprender|disposicao para aprender|aprender sobre|estudar|"
    r"curiosidade (?:em|por|sobre)|"
    r"interface com|interagir com|interacao com|repassar (?:ao|a|aos|as)|alinhamento com|"
    r"com (?:o|os|a|as) (?:times?|equipes?|areas?|squads?) de|working (?:closely )?with|collaborate with|"
    r"partner(?:ing)? with|conectar\b[^.;:\n]{0,40}?\bcom)\b[^.;:\n]*"
)


# Support to another team's work, up to the next item of the list: "apoio a auditorias
# ISO 27001 e gestão de acessos" keeps "gestão de acessos".
_SUPPORT = re.compile(
    r"\bapoi(?:ar|o a|o as|o ao|o aos|o em) (?:as |os |a |o )?(?:auditorias?|times?|equipes?|areas?)\b.*?(?=,| e |[.;:\n]|$)"
)


# "Benefício: desconto no clube": one line about a benefit. What comes after it still counts.
_BENEFIT_LINE = re.compile(r"^\W*beneficio:\s*\S")


def required_text(job: dict[str, Any]) -> str:
    """Title plus what the posting requires, folded for matching."""
    required, _optional = split_requirements(str(job.get("description") or ""))
    kept: list[str] = []
    skipping = False
    for line in required.split("\n"):
        folded = _fold(line)
        if _SKIP_HEADINGS.match(folded):
            skipping = True
            continue
        if _ROLE_HEADINGS.match(folded):
            skipping = False
        if not skipping and not _BENEFIT_LINE.match(folded):
            kept.append(_COLLABORATION.sub(" | ", _SUPPORT.sub(" | ", folded)))
    return _fold(job.get("title") or "") + "\n" + "\n".join(kept)


_CLAUSE_END = re.compile(r"[.;:\n]")


@lru_cache(maxsize=512)
def _qualifier_patterns(word: str) -> tuple[re.Pattern[str], re.Pattern[str] | None]:
    """A home-area word that governs what follows ("segurança para containers") or,
    for an adjective, what comes right before it ("código seguro")."""
    folded = re.escape(_needle(word))
    governs = re.compile(rf"(?<![a-z0-9]){folded} (?:para|de|do|da|dos|das|em|no|na|nos|nas|sobre)(?![a-z0-9])")
    follows = re.compile(rf"^\W{{0,3}}{folded}(?![a-z0-9])") if folded.startswith("segur") or folded == "secure" else None
    return governs, follows


def _qualified(text: str, start: int, end: int, qualifiers: list[str]) -> bool:
    """True when a home-area word qualifies this match in its own clause.

    "Pentest, frontend React" is two fronts: a bare home-area word earlier in a list
    does not make the next item home-area work. It has to govern it ("segurança para
    containers, Kubernetes e IaC", "pentests de aplicações") or follow it ("código seguro").
    """
    before = text[max(0, start - 60):start]
    cut = list(_CLAUSE_END.finditer(before))
    if cut:
        before = before[cut[-1].end():]
    after = _CLAUSE_END.split(text[end:end + 20], maxsplit=1)[0]
    for word in qualifiers:
        governs, follows = _qualifier_patterns(word)
        if governs.search(before) or (follows is not None and follows.search(after)):
            return True
    return False


# "Não há plantão nem sobreaviso", "sem necessidade de CNH": the posting rules it out.
# "Não só" and "não apenas" add to the list instead.
_NEGATION = re.compile(r"(?<![a-z0-9])(?:nao|sem|nem|nenhum|nenhuma|isento de|dispensa)(?![a-z0-9])(?! (?:so|apenas|somente)\b)")
_NEGATION_WINDOW = 30


def _negated(text: str, start: int) -> bool:
    """True when a negation opens this match's clause within a few words."""
    before = text[max(0, start - _NEGATION_WINDOW):start]
    cut = list(_CLAUSE_END.finditer(before)) + list(re.finditer(r",", before))
    if cut:
        before = before[max(m.end() for m in cut):]
    return bool(_NEGATION.search(before))


@lru_cache(maxsize=4096)
def _needle(term: str) -> str:
    return " ".join(_fold(term).split())


_INFINITIVE = re.compile(r"(?<![a-z0-9])[a-z]{2,}(?:ar|er|ir)(?![a-z0-9])")


def _names_a_product(text: str, start: int, end: int, products: list[str]) -> bool:
    """True when the match says what a product is about: "módulo de faturamento e contas a pagar".

    A comma or another verb ends the product's name, so "manter o sistema de vendas e
    emitir notas fiscais" still asks for the invoices.
    """
    before = text[max(0, start - 60):start]
    cut = list(_CLAUSE_END.finditer(before)) + list(re.finditer(",", before))
    if cut:
        before = before[max(m.end() for m in cut):]
    first_word = text[start:end].split(" ", 1)[0]  # "contas a pagar" is a noun; "emitir notas" is a task
    for word in products:
        governs, _follows = _qualifier_patterns(word)
        for m in governs.finditer(before):
            if not _INFINITIVE.search(before[m.end():] + first_word):
                return True
    return False


def _found(signal: str, text: str, qualifiers: list[str] | None, products: list[str] | None = None) -> bool:
    # A plain substring test first: most signals are absent, and it is far cheaper than the regex.
    if _needle(signal) not in text:
        return False
    for m in _pattern(signal).finditer(text):
        if _negated(text, m.start()):
            continue
        if qualifiers and _qualified(text, m.start(), m.end(), qualifiers):
            continue
        if products and _names_a_product(text, m.start(), m.end(), products):
            continue
        return True
    return False


# "Nossa empresa monitora clientes 24x7" describes the company, not the person's shift.
_COMPANY_CLAUSE = re.compile(r"(?<![a-z0-9])(?:empresa|nossa|nosso|nossos|nossas|somos|oferecemos|oferece|clientes|atendemos)(?![a-z0-9])")


def _about_the_person(signal: str, text: str) -> bool:
    """A match whose clause does not describe the company."""
    if _needle(signal) not in text:
        return False
    for m in _pattern(signal).finditer(text):
        if _negated(text, m.start()):
            continue
        before = text[max(0, m.start() - 80):m.start()]
        cut = list(_CLAUSE_END.finditer(before))
        clause = (before[cut[-1].end():] if cut else before) + _CLAUSE_END.split(text[m.end():m.end() + 30], maxsplit=1)[0]
        if not _COMPANY_CLAUSE.search(clause):
            return True
    return False


def full_text(job: dict[str, Any]) -> str:
    """Title and the whole description, folded for matching."""
    return _fold(job.get("title") or "") + "\n" + _fold(job.get("description") or "")


def posting_sentences(job: dict[str, Any]) -> str:
    """Title and the whole description, folded, with its line breaks: each line ends a sentence."""
    return "\n".join(_fold(line) for line in [str(job.get("title") or ""), *str(job.get("description") or "").split("\n")])


def _shares_sentence(signal: str, text: str, companions: list[str]) -> bool:
    """True when a sentence with this signal also has one of ``companions``."""
    return any(
        _found(signal, sentence, None) and any(_pattern(word).search(sentence) for word in companions)
        for sentence in _CLAUSE_END.split(text)
    )


def matches(
    job: dict[str, Any],
    rule: dict[str, Any],
    text: str | None = None,
    *,
    home: bool = False,
    qualifiers: list[str] | None = None,
) -> list[str]:
    """Signals of a front or scope rule found in the title and required items.

    ``not_signals`` are removed first ("peças para social media" is design work, not
    running the accounts); ``title_signals`` count only in the title ("Designer e
    Social Media" names two jobs); ``person_signals`` count only in a clause that does
    not describe the company ("apoiar o Blue Team 24/7", not "a empresa monitora 24x7").
    ``product_words`` name what the person builds ("app de edição de vídeo"), so what
    they govern is not a task. ``same_sentence`` lists words of which at least one must
    share the signal's sentence ("teste" with "sem remuneração"). What the posting rules
    out ("não há plantão") never counts.
    """
    hidden = required_text(job) if text is None else text
    for namesake in sorted((str(t) for t in rule.get("not_signals") or []), key=len, reverse=True):
        hidden = _pattern(namesake).sub(" | ", hidden)
    signals = [str(sig) for sig in rule.get("signals") or []]
    if home:
        signals += [str(sig) for sig in rule.get("home_only_signals") or []]
    products = [str(word) for word in rule.get("product_words") or []]
    found = [sig for sig in signals if _found(sig, hidden, qualifiers, products)]
    companions = [str(word) for word in rule.get("same_sentence") or []]
    if companions:
        found = [sig for sig in found if _shares_sentence(sig, hidden, companions)]
    # Words such as "24x7" that count only when they describe the person's own work.
    found += [str(sig) for sig in rule.get("person_signals") or [] if _about_the_person(str(sig), hidden)]
    title = _fold(job.get("title") or "")
    found += [str(sig) for sig in rule.get("title_signals") or [] if _pattern(str(sig)).search(title)]
    return list(dict.fromkeys(found))


def detect_fronts(job: dict[str, Any], config: dict[str, Any], home: str = "") -> list[dict[str, Any]]:
    """Return the fronts found in the title and required items, in pack order.

    With ``home`` (the posting's own area), ``home_only_signals`` count for fronts of
    that area, and matches in other areas qualified by ``area_qualifiers`` do not.
    """
    settings = _settings(config)
    fronts = settings.get("fronts") or []
    text = required_text(job)
    for namesake in sorted((str(t) for t in settings.get("not_fronts") or []), key=len, reverse=True):
        text = _pattern(namesake).sub(" | ", text)
    qualifiers = [str(q) for q in ((settings.get("area_qualifiers") or {}).get(home) or [])] if home else []
    found: list[dict[str, Any]] = []
    for front in fronts:
        if not isinstance(front, dict) or not front.get("key"):
            continue
        area = str(front.get("area") or front["key"])
        in_home = bool(home) and area == home
        hits = matches(job, front, text, home=in_home, qualifiers=None if in_home else qualifiers)
        if hits:
            found.append({
                "key": str(front["key"]),
                "label": str(front.get("label") or front["key"]),
                "area": str(front.get("area") or front["key"]),
                "matches": hits[:3],
            })
    return found


def thresholds(config: dict[str, Any], seniority_level: str) -> tuple[int, int]:
    """Return ``(wide_at, alert_at)`` for this posting's level.

    ``wide_at`` counts fronts. ``alert_at`` is a weighted score, except for junior and
    internship postings, where it counts fronts (``junior_at``): at that level any
    three fronts are already a scope beyond "a defined scope, with guidance".
    """
    settings = _settings(config)
    wide_at = _int(settings.get("wide_at"), DEFAULT_WIDE_AT)
    alert_at = _int(settings.get("alert_at"), DEFAULT_ALERT_AT)
    if seniority_level in EARLY_LEVELS:
        alert_at = _int(settings.get("junior_at"), DEFAULT_JUNIOR_AT)
        wide_at = min(wide_at, alert_at)
    elif seniority_level in LEADERSHIP_LEVELS:
        alert_at += 1
        wide_at += 1
    return wide_at, alert_at


def home_area(
    config: dict[str, Any], fronts: list[dict[str, Any]], track: str = "", job: dict[str, Any] | None = None
) -> str:
    """The posting's own area.

    First the area its title names (``area_titles``, in pack order: "Analista de Segurança"
    is a security job however many cloud tools it lists), then its track when the pack maps
    it, else its most frequent area.
    """
    if job is not None:
        for area, words in (_settings(config).get("area_titles") or {}).items():
            if _title_has(job, words):
                return str(area)
    mapped = (_settings(config).get("track_areas") or {}).get(track)
    if mapped:
        return str(mapped)
    areas = [f["area"] for f in fronts]
    return max(areas, key=areas.count) if areas else ""


def title_areas(config: dict[str, Any], job: dict[str, Any]) -> set[str]:
    """Every area the title names: "Coordenador de Infraestrutura e Segurança" declares two."""
    return {str(area) for area, words in (_settings(config).get("area_titles") or {}).items() if _title_has(job, words)}


def weighted_score(
    config: dict[str, Any],
    fronts: list[dict[str, Any]],
    home: str,
    declared: set[str] | None = None,
    *,
    conflicts: bool = True,
) -> int:
    """Fronts of the home area, or of an area the title declares, count 1; others count ``other_weight``."""
    try:
        weight = max(1, int(_settings(config).get("other_weight", DEFAULT_OTHER_WEIGHT)))
    except (TypeError, ValueError):
        weight = DEFAULT_OTHER_WEIGHT
    own = {home} | (declared or set())
    score = sum(1 if f["area"] in own else weight for f in fronts)
    # Opposite sides in one role, such as attacking and defending: one more point.
    keys = {f["key"] for f in fronts} if conflicts else set()
    for pair in _settings(config).get("conflicting_pairs") or []:
        if isinstance(pair, list | tuple) and len(pair) == 2 and {str(k) for k in pair} <= keys:
            score += 1
    return score


def title_has(job: dict[str, Any], signals: Any) -> bool:
    """True when the posting's title contains one of these words."""
    title = _fold(job.get("title") or "")
    return any(_pattern(str(sig)).search(title) for sig in signals or [])


_title_has = title_has


def collapse(job: dict[str, Any], config: dict[str, Any], fronts: list[dict[str, Any]], home: str) -> list[dict[str, Any]]:
    """Merge the fronts that the title names as one role into a single front.

    A DevSecOps title covers application, cloud and pipeline security; an audit or
    compliance title reviews every front of its own area. Neither is a team in disguise.
    """
    settings = _settings(config)
    groups: list[set[str]] = []
    for bundle in settings.get("bundles") or []:
        if isinstance(bundle, dict) and _title_has(job, bundle.get("title_signals")):
            groups.append({str(k) for k in bundle.get("fronts") or []})
    if home and _title_has(job, settings.get("reviewer_titles")):
        groups.append({f["key"] for f in fronts if f["area"] == home})
    merged = list(fronts)
    for group in groups:
        members = [f for f in merged if f["key"] in group]
        if len(members) < 2:
            continue
        areas = [f["area"] for f in members]
        joined = {
            "key": "+".join(f["key"] for f in members),
            "label": " + ".join(f["label"] for f in members),
            "area": home if home in areas else areas[0],
            "matches": [m for f in members for m in f["matches"]][:3],
        }
        at = merged.index(members[0])
        merged = [f for f in merged if f not in members]
        merged.insert(at, joined)
    return merged


def declares_generalist(job: dict[str, Any], config: dict[str, Any]) -> bool:
    """True when the posting says openly that one person covers the whole field."""
    text = _fold(f"{job.get('title') or ''}\n{job.get('description') or ''}")
    return any(_pattern(str(sig)).search(text) for sig in _settings(config).get("generalist_signals") or [])


def evaluate(job: dict[str, Any], config: dict[str, Any], seniority_level: str, track: str = "") -> dict[str, Any]:
    """Return the fronts found and the badge or alert they lead to, if any."""
    settings = _settings(config)
    if not settings.get("fronts"):
        return {"fronts": [], "alert": None, "badge": None, "generalist": False, "score": 0, "count": 0}
    # The first pass is needed only when neither the title nor the track names the area.
    named = bool(title_areas(config, job)) or bool((settings.get("track_areas") or {}).get(track))
    home = home_area(config, [] if named else detect_fronts(job, config), track, job)
    fronts = collapse(job, config, detect_fronts(job, config, home), home)
    if _title_has(job, settings.get("pool_titles")):
        # A talent pool lists every profile it collects; it is not one role.
        return {"fronts": fronts, "alert": None, "badge": None, "generalist": False, "score": 0, "count": 0}
    wide_at, alert_at = thresholds(config, seniority_level)
    generalist = seniority_level not in EARLY_LEVELS and declares_generalist(job, config)
    if generalist:
        # An honest "first security hire" posting: broad by design, so only the neutral badge.
        alert_at = 99
    labels = [f["label"] for f in fronts]
    count = len(fronts)
    # A coordinator leads both sides; the extra point is for one person doing both.
    score = count if seniority_level in EARLY_LEVELS else weighted_score(
        config, fronts, home, title_areas(config, job), conflicts=seniority_level not in LEADERSHIP_LEVELS
    )
    alert = badge = None
    if score >= alert_at:
        alert = {
            "key": "mixed_fronts",
            "label": str(settings.get("alert_label") or "Várias especialidades numa vaga só"),
            "detail": str(
                settings.get("alert_detail")
                or "Os requisitos obrigatórios cobrem {n} frentes que costumam ser de pessoas ou times diferentes."
            ).replace("{n}", str(count)),
            "matches": labels,
        }
    elif count >= wide_at:
        badge = {
            "key": "wide_posting",
            "label": str(settings.get("wide_label") or "Vaga ampla"),
            "detail": str(
                settings.get("wide_detail")
                or "Os requisitos cobrem {n} frentes. Pode ser normal na área; confira o que é dia a dia e o que é eventual."
            ).replace("{n}", str(count)),
            "matches": labels,
        }
    return {"fronts": fronts, "alert": alert, "badge": badge, "generalist": generalist, "score": score, "count": count}
