# Abusive, Demanding, or Illegal? How to Read a Job Ad in Brazil

[Leia em Português](VAGAS_ABUSIVAS.md) · [Back to README](../README.en.md)

**In short:** asking for a lot does not make a job abusive. Some requests conflict with Brazilian law, such as requiring proof of more than 6 months of experience for a CLT job (regular employment under the labor code), or an internship above 30 hours a week, as a rule. Others are legal but unbalanced: they add work and accountability without adding pay, team, or authority. This guide separates the two, focusing on cybersecurity and Brazil. For the other Tech tracks and for Design, see [what is fair to ask in each area](VAGAS_POR_AREA.en.md).

It is meant for job seekers and for maintainers of VagaXcore alerts. Sources checked on 2026-12-28.

> **Limits:** this is general information, not legal advice. An ad alone is only a hint: actual working conditions confirm the problem. For a specific case, talk to a labor lawyer or the union.

## 1. What is an abusive job?

No rule we consulted defines an "abusive job". This guide uses three situations:

| Situation | Meaning | Where it comes from |
| --- | --- | --- |
| **Sign of illegality** | The ad seems to conflict with a law. | Statute or court precedent |
| **Unbalanced** | Adds scope, seniority, or accountability without adding pay, team, or authority. This is what many people call abusive. | This project's criterion |
| **Demanding but fair** | Asks for a lot, with clear focus, support, and matching pay. | This project's criterion |

**Being multidisciplinary is not abuse.** NIST, the United States standards agency, notes that [one job may cover more than one work role](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/about/faq).

## 2. What Brazilian law says

Each item gives the rule, the sign in the ad, and the caution when reading it. CLT articles are in the [official Planalto text](https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452compilado.htm) (in Portuguese, like the other Brazilian sources). The applicable collective agreement may set its own pay floor, on-call rules, and premiums, and varies by region.

### Can a company require years of experience?

- **Rule:** when hiring, employers may not require proof of more than 6 months of experience in the same type of activity (CLT, art. 442-A, added by [Law 11.644/2008](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11644.htm)).
- **Sign:** "at least 3 years of experience" as a knockout requirement.
- **Caution:** the article does not distinguish job levels. Favoring more experienced candidates without excluding others is different.

### Can an ad restrict age, sex, or family situation?

- **Rule:** [Law 9.029/1995](https://www.planalto.gov.br/ccivil_03/leis/l9029.htm) bans discrimination in access to work based on sex, origin, race, color, marital status, family situation, disability, professional rehabilitation, age, among others. The CLT, in art. 373-A, added by [Law 9.799/1999](https://www.planalto.gov.br/ccivil_03/leis/l9799.htm), bans job ads that refer to sex, age, color, or family situation.
- **Sign:** "up to 30 years old", "no children".
- **Caution:** art. 373-A makes an exception when the nature of the activity publicly and notoriously requires it, and allows temporary measures for equality between men and women.

### How many hours can an internship have?

- **Rule:** under [Law 11.788/2008](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11788.htm), up to 6 hours a day and 30 a week in higher education, secondary-level vocational education, and regular high school. The limit is 4 hours a day and 20 a week in special education and in the final years of elementary school for youth and adult education. The internship requires a supervisor with training or experience in the field, and activities set in the internship agreement.
- **Sign:** a 40-hour-a-week internship, or an unsupervised intern in an analyst's place.
- **Caution:** courses that alternate theory and practice may reach 40 hours a week in periods without in-person classes, if the course's pedagogical plan provides for it. Keeping an intern outside the law creates an employment relationship.

### Are on-call duty and 24x7 availability paid?

- **Rule:** someone on remote on-call duty, under the company's control and waiting to be called during rest time, is in *sobreaviso* ([Súmula 428 of the TST, the top labor court, explained by the TRT-4](https://www.trt4.jus.br/portais/escola/modulos/noticias/426468)). An on-call hour is worth 1/3 of the regular wage (CLT, art. 244, § 2, written for railway workers and applied by analogy). If a call comes, the time worked is paid as overtime, according to the same TRT-4 page.
- **Sign:** "24x7 availability" with no mention of rota or pay.
- **Caution:** receiving a company phone or laptop is not, by itself, *sobreaviso*.

### Do several functions in one job entitle you to extra pay?

- **Rule:** without proof or an express clause, employees are understood to have accepted any service compatible with their personal condition (CLT, art. 456, sole paragraph).
- **Sign:** several functions from different areas in one job.
- **Caution:** this article often helps the employer's defense. Extra pay for accumulated functions is **not** automatic.

### Can the job change after hiring?

- **Rule:** changing the contract needs consent from both sides and may not harm the employee, directly or indirectly (CLT, art. 468).
- **Sign:** it does not show in the ad. It applies to people already hired who are given, for example, the role of "AI owner".
- **Caution:** it depends on proving the harm.

### Does a "position of trust" go without overtime?

- **Rule:** management roles are outside working-hour control, but not when the trust-position pay, including the role bonus, is below the effective salary plus 40% (CLT, art. 62, II and sole paragraph).
- **Sign:** a "position of trust" with no team or management power.
- **Caution:** the job title alone does not settle it.

### Is a contractor (PJ) job with fixed hours and a boss legal?

- **Rule:** acts meant to defraud the CLT are void (CLT, art. 9).
- **Sign:** contractor work (PJ, as a legal entity) with fixed hours, a boss, and exclusivity.
- **Caution:** the Supreme Court (STF) has yet to decide when this kind of hiring is valid, in [Tema 1.389](https://portal.stf.jus.br/processos/detalhe.asp?incidente=7138684). As of 2026-12-28 the merits had not been ruled on. Since June 2026, [cases are moving again in the first and second instances](https://noticias.stf.jus.br/postsnoticias/stf-retira-suspensao-de-processos-sobre-pejotizacao-na-primeira-instancia-e-nos-trts/) and stop again after the regional court (TRT) rules.

### An AI rejected me. Can I ask for a review?

- **Rule:** the data protection law ([LGPD, art. 20](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)) gives the right to request review of a decision made solely by automated processing, and to ask for information on the criteria used.
- **Sign:** automatic rejection with no human contact.
- **Caution:** the current text does not guarantee review by a person. The company may protect trade and industrial secrets.

### Does overload count as a workplace risk?

Since 2026-05-26, [NR-1](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-1), a workplace safety rule, includes psychosocial risks in company risk management. The STF suspended only the fines and other penalties for five items tied to those risks (ADPF 1.316), and [extended the suspension for 90 days from 2026-12-23](https://noticias.stf.jus.br/postsnoticias/riscos-psicossociais-no-trabalho-stf-prorroga-ate-marco-suspensao-de-penalidades-previstas-na-nr-1/). The duty to manage the risks remains.

The [Ministry of Labor and Employment guide](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/guia-nr-01-revisado.pdf) lists 13 factors as examples. Four help when reading cybersecurity ads. The illustrations are this project's:

- **Excessive demands:** one person doing a team's work.
- **Low clarity of role or function:** "does everything", with no priority.
- **Lack of autonomy:** accountable for risk without the power to stop anything.
- **Poor change management:** adopting AI and changing the role without preparation.

ILO Convention 190, on violence and harassment at work, is **not yet law in Brazil**. It passed the Chamber of Deputies and [is before the Senate](https://www25.senado.leg.br/web/atividade/materias/-/materia/175722) (PDL 997/2026).

## 3. How to measure a job's scope

These references do not bind private companies in Brazil. They offer a shared vocabulary for comparing jobs.

| Reference | Useful for | Limit |
| --- | --- | --- |
| [NICE Framework](https://www.nist.gov/node/1734676) (NIST) | Naming tasks, with 42 roles in 5 categories. | It is detailed: a single job may cover several roles. |
| [ECSF](https://www.enisa.europa.eu/sites/default/files/publications/European%20Cybersecurity%20Skills%20Framework%20User%20Manual.pdf) (ENISA) | A simple view, with 12 profiles. | Less detail than NICE. |
| [SFIA 9](https://sfia-online.org/en/sfia-9/responsibilities) | Comparing autonomy and influence, across 7 responsibility levels. | Does not map to junior, mid, and senior. |
| [CBO 2123-20](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/cbo2002_lista.pdf/@@download/file) (Ministry of Labor and Employment) | Finding the Brazilian occupation code. | Information security administrator and analyst share one code. |

## 4. What surveys say about AI and requirements

These are opinion surveys by organizations that sell certification or training. They give context, not proof, and what we read has no separate results for Brazil.

**[ISC2, 2026 study](https://www.isc2.org/Insights/2026/12/2026-ISC2-Cybersecurity-Workforce-Study)**, with 17,332 professionals, 2% of them in Brazil:

- 69% agree that entry-level roles now require more advanced skills.
- 64% say the professional is held accountable when an AI-recommended action goes wrong.
- 41% of hiring managers kept team size unchanged while roles or skills changed.

**[SANS and GIAC, 2026 report](https://www.sans.org/white-papers/2026-cybersecurity-workforce-research-report)**, with 947 responses:

- SOC and security analyst roles are the most cited in AI-related reductions, at 32%. The public summary does not say which group that percentage was calculated on.
- 74% say AI changed team size or structure, but only 16% cite workforce cuts.

**[ISC2, 2025 hiring trends](https://www.isc2.org/insights/2025/06/cybersecurity-hiring-trends-study)**, with 929 managers in 6 countries, Brazil not included:

- 38% require the CISA certification for entry-level roles. For CISSP, the report gives 34%.
- Both require five years of experience. For CISSP, [a related degree or another accepted certification may cover up to one year](https://www.isc2.org/certifications/cissp/cissp-experience-requirements).

For this project, asking for critical use of AI is legitimate. What is unbalanced is requiring years of experience in something recent, or using AI to put one person in a team's place.

## 5. What to expect at each level

What is fair and what is unbalanced, below, is this project's criterion.

**Internship**

- **Fair:** networking and Linux basics, supervised tasks.
- **Unbalanced:** requiring experience or paid certification, covering an analyst's job, running AI agents without review.

**Junior**

- **Fair:** triage, documentation, scripts, validating AI output with support.
- **Unbalanced:** being the only security person, unsupported on-call duty, requiring CISSP.

**Mid-level**

- **Fair:** autonomy in one domain, automation, paid rotating on-call duty.
- **Unbalanced:** delivering as a senior under a mid-level title, becoming the "AI owner" on top of the job.

**Senior**

- **Fair:** architecture, mentoring, complex incidents, limits for AI agents.
- **Unbalanced:** combining architecture, operations, GRC (governance, risk, and compliance), and informal management; owning risk with no veto.

**Coordination and leadership**

- **Fair:** strategy, budget, access to executives.
- **Unbalanced:** a "CISO" with no team or budget who still runs the SIEM.

### How much does a cybersecurity job pay in Brazil?

Starting monthly base salary in Brazil, from the Robert Half 2027 Salary Guide:

| Role | 25th percentile | 75th percentile |
| --- | --- | --- |
| [Junior security analyst](https://www.roberthalf.com/br/pt/vagas-detalhes/analista-de-seguranca-junior) | R$ 6,450 | R$ 10,850 |
| [Mid-level security analyst](https://www.roberthalf.com/br/pt/vagas-detalhes/analista-de-seguranca-pleno) | R$ 8,900 | R$ 14,900 |
| [Senior security analyst](https://www.roberthalf.com/br/pt/vagas-detalhes/analista-de-seguranca-senior) | R$ 11,750 | R$ 19,800 |
| [Information security coordinator](https://www.roberthalf.com/br/pt/vagas-detalhes/coordenadora-de-seguranca-da-informacao) | R$ 18,750 | R$ 25,650 |

The figures come from [hires made by the firm itself](https://www.roberthalf.com/br/pt/sobre-robert-half/imprensa/guiasalarial2027roberthalf), which may push them up. They are a reference, not a floor. We found no reliable source for internship stipends in the field.

## 6. How to assess a job in five questions

1. **Does anything seem to conflict with section 2?** It is a sign of illegality.
2. **Does it combine three or more different work fronts, with no stated priority?** The scope is broad. Security fronts are listed in section 7.
3. **Does it ask for more autonomy or influence than the title suggests?** It may be disguised seniority.
4. **Do two or more of the four overload factors in section 2 appear?** It is worth asking about team and support.
5. **Is the pay below the reference, or not stated?** Below market and with any sign from questions 2 to 4, the job tends to be unbalanced. Not stated proves nothing: ask.

The "three fronts" and "two factors" cutoffs are this project's choices for human reading, not legal limits.

### Interview questions

1. How many people are on the team, and who held this job before?
2. What are the three priorities for the first 90 days?
3. How is on-call duty scheduled and paid?
4. Who is accountable if an AI agent makes a mistake?
5. What can this role veto?

### Where to file a complaint

- [Ministry of Labor and Employment](https://www.gov.br/pt-br/servicos/realizar-denuncia-trabalhista)
- [Labor Prosecution Office (MPT)](https://mpt.mp.br/pgt/servicos/servico-denuncie)
- The union for the occupation

## 7. Principles for VagaXcore alerts

This section is for anyone writing or reviewing the app's alerts. It says how a good alert should behave, not what the app does today: that is in [Alertas de vagas](ALERTAS.md) (in Portuguese). The goal is fewer mistakes on both sides: warning where there is no problem (**false positive**) and staying silent where there is one (**false negative**). Ad excerpts stay in Portuguese, the language the alerts target.

### Common sense comes before any rule

- **Describe, do not accuse.** Show the excerpt and the reason. Never claim that a company acted illegally or abusively.
- **Keep alert and score apart.** The scope alert informs, and the person decides. It does not change the Fit score.
- **Absence is not proof.** Treat it as "not stated".
- **When in doubt, tone it down.** A weak signal becomes an interview question, not an alert.
- **Prefer a few reliable alerts.** Too many teach people to ignore them all.

### When not to warn

| Ad excerpt | Why it is not a problem |
| --- | --- |
| "Não há plantão nem sobreaviso" | It is a negation. |
| "Diferencial: vivência em service desk" | The requirement is optional. |
| "Desejável experiência anterior em help desk" | It is past experience, not a task. |
| "Escalar chamados para o time de Service Desk" | Another team does the task. |
| "Empresa de software de faturamento e contas a pagar" | It is the company's product. |
| "Nossa empresa monitora clientes 24x7. Vaga em horário comercial" | It is the company's operation, not this job's hours. |
| "Folga em finais de semana e feriados" | It is a benefit. |

### When to warn

| Ad excerpt | What to notice |
| --- | --- |
| "Monitorar SIEM, executar pentest, conduzir auditorias ISO 27001, administrar firewall, gerir IAM e responder a incidentes" | Several security fronts in one job |
| "Acionamentos fora do horário e rodízio on-call" | On-call duty in other words |
| "Atender usuários, trocar toner e configurar notebooks" | IT support described by its tasks |
| Junior job: "Mínimo de 3 anos de experiência. CISSP obrigatória" | Requirements above the level |
| Internship: "40h semanais" | Hours above the usual legal limit |

### How to read the text

1. **By sentence.** Term and context must be in the same sentence or item.
2. **With negation.** "Não há", "sem", and "não é necessário" cancel the term. "Não só" and "não apenas" do not negate.
3. **Separating mandatory from optional.** Nice-to-haves do not count as requirements.
4. **By section.** What the job asks for counts more than "About the company" and benefits.
5. **By task.** "Realizar faturamento" is a task; "software de faturamento" is a product. Support also shows up as "atender usuários".
6. **By role.** On-call duty is common in SOC and incident response: inform, without treating it as a flaw. GRC in a GRC job is not scope creep.
7. **Combining signals.** Junior with CISSP, or an internship with 40 hours, says more than each term alone.
8. **With enough text.** Without the full description, "no alerts" means "could not be assessed".

### Work fronts in security

Count fronts, not words: SIEM, EDR, and triage are **one** front; SIEM, pentest, and audits are **three**. The grouping is this project's, inspired by NICE and ECSF, with no official equivalence.

| Front | Tasks that count |
| --- | --- |
| **Monitoring and response** | alert triage, SIEM, EDR, incident response |
| **Offensive** | pentest, red team, exploitation |
| **GRC** | audit, ISO 27001, policy, risk, LGPD |
| **AppSec** | code review, SAST and DAST, threat modeling |
| **Cloud and infrastructure** | firewall, hardening, cloud security |
| **Identity** | IAM, PAM, access reviews |

- **One or two fronts:** normal.
- **Three or more:** broad scope. It is information, not a flaw, and weighs more when the fronts come from different areas or the job is junior or an internship.
- **Do not count:** nice-to-have knowledge, tools merely listed, and support to another team ("apoiar auditorias").

### How to validate a new rule

1. Write fictional ads that **must** and **must not** trigger it. The two tables above are the starting point.
2. Hand-label a sample of real ads, kept only in `data/`, never published.
3. Measure, per signal, **precision** (of the alerts given, how many were right) and **recall** (of the real cases, how many were flagged).
4. Measure again on ads that were not used to tune the rule.
5. If recall rises and precision drops sharply, replace the alert with a question.
6. Turn every reported error into a test before the fix.

## 8. How sources were checked

Checked with AI assistance on 2026-12-28. Check the original before quoting.

- **Official source:** CLT, Laws 9.029, 9.799, 11.644, 11.788, and the LGPD (Planalto); Tema 1.389 and ADPF 1.316 (STF); PDL 997/2026 (Senate); NR-1, factor list, and CBO (Ministry of Labor and Employment); NICE (NIST); ECSF (ENISA); SFIA.
- **Indirect official source:** Súmula 428, read on the TRT-4 page because the TST website did not open when we checked.
- **Page by the survey's author:** ISC2 2026 and 2025, and Robert Half salaries.
- **Public summary only:** SANS and GIAC.
- **Not found:** a study on abusive cybersecurity jobs in Brazil.

Laws, rulings, and salaries change. Before using this guide as a reference, review Tema 1.389, ADPF 1.316 (the suspension runs until March 2027), PDL 997/2026, and the salary table.
