# Resume Guide, Stage 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the `/guia-curriculo` page and replace the "x/5 ok" counter with three states, both fed by one rule catalog.

**Architecture:** `cv_rules.yml` holds the copy, state, evidence and source of every rule; `cv_rules.py` loads and validates it. `audit_cv_readability` keeps the detection logic and takes state, reason, action and source from the catalog. The guide is a server-rendered Jinja2 page over the same catalog.

**Tech Stack:** Python 3.12, PyYAML (already a dependency), Flask, Jinja2, pytest.

**Spec:** `docs/superpowers/specs/2026-12-30-guia-e-analise-de-curriculo-design.md` (this plan covers delivery stage 1 only)

## Global Constraints

- No score, percentage, "x/y ok" counter, "Pronto para envio" seal or promise of passing an ATS.
- No AI model, no network access, no opening of links found in the resume, no resume text in logs.
- No new dependency.
- Code, tests and commits in English; UI copy in pt-BR.
- State labels, exactly: "Corrigir", "Vale revisar", "Confira você".
- A rule without a source that was read is shown as "Sugestão nossa".
- Commits end with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
- Before each commit: `uv run ruff check src tests` and the task's tests.

## Review Focus

1. A resume with no recognized skill gets HTTP 400 but still carries `audit`: the checks must still appear (Task 2).
2. A person opening the guide before configuring anything: the page returns 200 (Task 3).
3. An installed package without the `.yml`: the wheel must contain it (Task 1).
4. A resume with e-mail but no LinkedIn: this is "Vale revisar", never "Corrigir" (Task 2).
5. A resume with no warnings: the box must not read as approval (Task 2).

## File Structure

- Create `src/vagaxcore/onboarding/cv_rules.yml`: rule catalog.
- Create `src/vagaxcore/onboarding/cv_rules.py`: loading and validation.
- Create `src/vagaxcore/web/templates/guia_curriculo.html.j2`: guide page.
- Create `tests/test_cv_rules_and_guide.py`: catalog, states and guide tests.
- Modify `src/vagaxcore/onboarding/cv_parser.py` (`audit_cv_readability`), `src/vagaxcore/web/server.py` (route), `src/vagaxcore/web/templates/configurar.html.j2` (`renderCvAudit`, link), `src/vagaxcore/web/static/styles.css`.

---

### Task 1: Rule catalog

**Files:** Create `cv_rules.yml`, `cv_rules.py`; Test `tests/test_cv_rules_and_guide.py`

**Interfaces:**
- Produces: `load_cv_rules() -> tuple[CvRule, ...]` (cached) and `rule_by_id(rule_id: str) -> CvRule` (`KeyError` if unknown).
- `CvRule`: frozen dataclass with `id`, `state`, `section`, `title`, `reason`, `action`, `evidence`: `str`; `automated: bool`; `source: CvSource | None`.
- `CvSource`: frozen dataclass with `name`, `url`, `read_on`: `str`.
- `state` in `{"fix", "review", "self_check"}`; `section` in `{"include", "remove", "results", "before_sending"}`; `evidence` in `{"study", "official", "recommendation", "ours"}`.

Catalog content. Sources: **GH** = "Greenhouse, falha na leitura", `https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse`, evidence `official`; **HV** = "Harvard, guia para estudantes", `https://careerservices.fas.harvard.edu/resources/create-a-strong-resume/`, evidence `recommendation`. Both `read_on: 2026-12-30`. A dash means `source: null`, evidence `ours`.

| id | state | section | auto | title | reason | action | source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `contact_email` | fix | include | yes | E-mail no texto do currículo | Sem ele, a empresa pode não conseguir responder. | Escreva o e-mail nas primeiras linhas, fora do cabeçalho e do rodapé do arquivo. | HV |
| `contact_links` | review | include | yes | LinkedIn, GitHub ou portfólio | Quem lê pode querer ver mais do seu trabalho. | Inclua os que você mantém atualizados. | — |
| `sections` | review | include | yes | Seções com nomes comuns | A Greenhouse informa que pode não ler bem currículos sem seções claras. | Use títulos como Experiência, Formação e Habilidades. | GH |
| `personal_data` | review | remove | no | Documentos, foto, idade e estado civil | A triagem não precisa deles, e o arquivo pode circular por muitas pessoas. | Deixe cidade e estado. Informe documentos só quando a empresa pedir, depois da seleção. | HV |
| `text_extraction` | fix | remove | yes | Currículo em imagem | Sem texto selecionável, o programa da empresa pode não ler nada. | Exporte de novo como PDF com texto ou `.docx`. | GH |
| `formatting` | review | remove | yes | Tabelas, colunas e caixas de texto | A Greenhouse informa que elas podem atrapalhar a leitura. Outros sistemas podem ler bem. | Tenha uma versão simples, em uma coluna, para enviar pelos sites de vagas. | GH |
| `hidden_text` | review | remove | no | Texto escondido | Quem lê pode encontrar o que você escondeu e perder a confiança no resto. | Deixe visível tudo o que for verdade e apague o que não for. | — |
| `concrete_evidence` | review | results | yes | O que mudou com o seu trabalho | Um resultado diz mais do que uma lista de tarefas. | Conte o que você fez, como fez e o que mudou. Use número só quando ele existir. | HV |
| `vague_phrases` | review | results | no | "Responsável por" e "atividades diversas" | Não mostram o que você fez. | Troque por uma ação: criei, atendi, organizei, corrigi. | HV |
| `spelling` | self_check | before_sending | no | Ortografia | Está entre os erros mais comuns apontados por Harvard. | Leia em voz alta ou peça a alguém para ler. | HV |
| `links_open` | self_check | before_sending | no | Links | O VagaXcore não abre os links do seu currículo. | Abra cada um em uma janela anônima. | — |
| `same_story` | self_check | before_sending | no | Datas e cargos iguais em todo lugar | Diferenças entre o currículo, o LinkedIn e o formulário geram dúvida. | Compare os três antes de enviar. | — |
| `length` | self_check | before_sending | no | Tamanho | Não há número certo de páginas: as pesquisas que lemos se contradizem. | Corte o que não ajuda na vaga, sem diminuir a letra para caber. | — |

- [ ] **Step 1: Write the failing tests**

```python
def test_catalog_is_complete_and_unique():
    rules = load_cv_rules()
    assert len({r.id for r in rules}) == len(rules) == 13
    for r in rules:
        assert r.state in {"fix", "review", "self_check"}
        assert r.section in {"include", "remove", "results", "before_sending"}
        assert r.title and r.reason and r.action
        assert (r.source is None) == (r.evidence == "ours")
        if r.source:
            assert r.source.url.startswith("https://") and r.source.name
            date.fromisoformat(r.source.read_on)

def test_catalog_copy_makes_no_promise():
    text = " ".join(f"{r.title} {r.reason} {r.action}" for r in load_cv_rules()).lower()
    for banned in ("pronto para envio", "garant", "7 segundos", "dado sensível", "dados sensíveis"):
        assert banned not in text

def test_invalid_rule_is_rejected():
    with pytest.raises(ValueError, match="state"):
        parse_cv_rules([{"id": "x", "state": "blocker"}])
```

- [ ] **Step 2:** `uv run pytest tests/test_cv_rules_and_guide.py -v`. Expected: FAIL, module not found.
- [ ] **Step 3: Implement** `cv_rules.yml`, the functions above and `parse_cv_rules(raw: list[dict[str, Any]]) -> tuple[CvRule, ...]`, which raises `ValueError` naming the bad field. Read with `yaml.safe_load`, `encoding="utf-8"`, path relative to `__file__`. Quote `read_on` so YAML keeps it as text.
- [ ] **Step 4:** Same command. Expected: PASS.
- [ ] **Step 5:** `uv build --wheel -o "$(mktemp -d)"` and list the wheel. Expected: contains `vagaxcore/onboarding/cv_rules.yml`.
- [ ] **Step 6: Commit** `feat: add the resume rule catalog`

### Task 2: Three states instead of a counter

**Files:** Modify `cv_parser.py` (`audit_cv_readability`), `configurar.html.j2` (`renderCvAudit`), `styles.css`, `tests/test_docx_audit_and_manual_jobs.py`; Test `tests/test_cv_rules_and_guide.py`

**Interfaces:**
- Consumes: `rule_by_id`, `load_cv_rules`.
- Produces: `audit` with `checks` (`key`, `state` in `ok|fix|review`, `label`, `detail`, `reason`, `action`, `source: {name, url} | None`), `self_checks` (`label`, `action`), `word_count`, `has_tables`, `has_textboxes`. `ok_count`, `total_count` and `status` are removed. Keys: `text_extraction`, `contact_email`, `contact_links`, `sections`, `formatting`, `concrete_evidence`. A failed check takes its state from the catalog.

- [ ] **Step 1: Write the failing tests**

```python
def _states(text, **kw):
    return {c["key"]: c["state"] for c in audit_cv_readability(text, pack=load_pack("tech-br"), **kw)["checks"]}

def test_states_come_from_the_catalog():
    states = _states("Currículo curto")
    assert states["text_extraction"] == "fix"
    assert states["contact_email"] == "fix"
    assert states["sections"] == "review"

def test_missing_linkedin_is_only_a_review():
    states = _states("Ana Exemplo ana@example.com")
    assert states["contact_email"] == "ok"
    assert states["contact_links"] == "review"

def test_audit_has_no_counter_and_lists_self_checks():
    audit = audit_cv_readability("Currículo curto", pack=load_pack("tech-br"))
    assert not {"ok_count", "total_count"} & set(audit)
    assert len(audit["self_checks"]) == 4

def test_unrecognized_resume_still_returns_the_audit(tmp_path):
    client = create_app(tmp_path, include_entry_points=False).test_client()
    resp = client.post("/api/setup/parse-cv", content_type="multipart/form-data",
                       data={"pack": "tech-br", "cv": (io.BytesIO("Texto sem habilidades".encode()), "cv.txt")})
    assert resp.status_code == 400
    assert resp.get_json()["audit"]["checks"]
```

- [ ] **Step 2:** Run the file. Expected: the first three new tests FAIL; the last already passes and stays as a guard.
- [ ] **Step 3: Implement the audit.** Keep today's detection and `detail` texts. `contact_links` is `ok` when LinkedIn or a work link exists. In `test_docx_audit_and_manual_jobs.py`, read `state` instead of `status`, `review` for `formatting`, `fix` for `text_extraction`, and replace the `total_count == 5` line with `len(payload["audit"]["checks"]) == 6`.
- [ ] **Step 4: Implement `renderCvAudit`.** Heading "O que vimos no seu currículo". Groups in order: "Corrigir", "Vale revisar", "Confira você"; empty groups are omitted. Each warning shows label, detail, "Por quê:" + reason, "O que fazer:" + action, and the source link or "Sugestão nossa". `ok` items go in one closing line: "Sem aviso em: …". With no warning, show "Não encontramos problemas de leitura. Isso não avalia sua experiência nem prevê a resposta da empresa." Keep the current note about not simulating ATS. Use only `createElement` and `textContent`; source links get `target="_blank"` and `rel="noopener noreferrer"`. State must be readable without color.
- [ ] **Step 5:** `uv run pytest tests/test_cv_rules_and_guide.py tests/test_docx_audit_and_manual_jobs.py tests/test_proficiency_and_onboarding_ux.py -v`. Expected: PASS.
- [ ] **Step 6: Commit** `feat: show resume checks in three states, without a counter`

### Task 3: Guide page

**Files:** Create `guia_curriculo.html.j2`; Modify `server.py`, `configurar.html.j2`, `styles.css`, `CHANGELOG.md`, `docs/ATS.md`, `docs/ATS.en.md`; add the route to the lists in `tests/test_audit_hardening.py` (nonce count 5 to 6), `tests/test_browser_e2e.py` (axe) and `tests/test_design_pack_and_web_run.py`; Test `tests/test_cv_rules_and_guide.py`

**Interfaces:**
- Consumes: `load_cv_rules`.
- Produces: `GET /guia-curriculo`, rendered with `_common_ctx("guia-curriculo")` and `rules`. It is not in the main navigation.

- [ ] **Step 1: Write the failing tests**

```python
def test_guide_shows_every_rule_before_setup(tmp_path):
    client = create_app(tmp_path, include_entry_points=False).test_client()
    resp = client.get("/guia-curriculo")
    page = html.unescape(resp.get_data(as_text=True))
    assert resp.status_code == 200
    for heading in ("O que incluir", "O que tirar", "Como mostrar resultados", "Antes de enviar"):
        assert heading in page
    for rule in load_cv_rules():
        assert rule.title in page and rule.action in page
    assert "Sugestão nossa" in page

def test_setup_links_to_the_guide(tmp_path):
    client = create_app(tmp_path, include_entry_points=False).test_client()
    assert 'href="/guia-curriculo"' in client.get("/configurar").get_data(as_text=True)
```

- [ ] **Step 2:** Run the file. Expected: both FAIL.
- [ ] **Step 3: Implement the route and page.** Follow the head, nav and `main` of `mercado.html.j2`. Title "Guia de currículo"; subtitle "O que ajuda na leitura, de onde vem cada conselho e o que só você pode conferir." One card per section, in the order above. In "Como mostrar resultados", add a fictional example: "Antes: Responsável pelos relatórios internos." / "Depois: Reescrevi as consultas dos relatórios internos, e o tempo de geração caiu de 40 para 15 minutos." / "Sem número? Conte o que mudou: Organizei os relatórios em um só lugar, e a equipe parou de pedir por e-mail." End with a link back to `/configurar`.
- [ ] **Step 4: Link it.** In `#cv-import-section`, below the upload row: "Ver o guia de currículo", opening in the same tab.
- [ ] **Step 5: Update the docs.** One "Adicionado" line and one "Alterado" line under "Não publicado" in `CHANGELOG.md`; the checklist bullet at the end of section 5 in both ATS files names the three states and the guide.
- [ ] **Step 6:** `uv run ruff check src tests && uv run pytest -v`. Expected: PASS.
- [ ] **Step 7: Check in a browser** with a temporary `--data-dir`: guide and result at 390 px and 1366 px, dark and light, keyboard only. Upload one fictional resume with warnings and one without.
- [ ] **Step 8: Commit** `feat: add the resume guide page`

## Left for later stages

Header and footer contact in `.docx`, phone, personal data, file size, hidden text, skill bars, read confirmation, per-experience rules, "Conferir de novo", "Apagar análise" and job comparison. Until then, the guide teaches these points and the check does not claim to detect them.
