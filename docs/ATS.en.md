# What Is an ATS? Evidence, Research, and Real-World Platforms

[Leia em Português](ATS.md) · [Back to README](../README.en.md)

Before evaluating openings or refining your resume, it helps to understand the software that usually sits between your application and a human recruiter.

## 1. Plain-language definition

**ATS** stands for ***Applicant Tracking System***. It is the software HR departments and recruiting teams use to publish openings, receive applications, extract text from resumes, run knockout questions, filter profiles by criteria or keywords, and track candidates across hiring stages.

### Fact vs. common myth

- **Fact:** when a single posting draws hundreds or thousands of applicants, employers rely on an ATS to turn PDFs and forms into a searchable database, apply filters (such as location, seniority, languages, and tools), and sort applications by relevance.
- **Fact:** resumes without selectable text (scanned PDFs or images), complex multi-column layouts, nested tables, or terminology far removed from the posting's vocabulary can parse poorly, making strong profiles harder to surface in internal recruiter searches.
- **Common myth:** not every ATS works as an autonomous "rejection bot" silently discarding resumes below a secret score. In practice, many systems primarily **store, filter, and rank** applicants for human recruiters to search. The real bottleneck happens when rigid filters, poorly calibrated knockout questions, or opaque ranking algorithms bury qualified candidates at the bottom of the queue.

---

## 2. What verified studies, audits, and meta-analyses show

The first table lists only **peer-reviewed** work and says whether each figure was checked against the full published text. The second lists opinion surveys run by companies and work not yet peer-reviewed: context, not evidence. The website and the README use only the first, with one labeled exception: Gupy's figure about the first 10 resumes, explained in [section 3](#what-being-at-the-top-means).

| Source and type | Year | Verified findings | Reference |
| --- | --- | --- | --- |
| **Moritz, Pomrehn, Steinmetz & Wehner** (*Human Resource Management Review*, **meta-analysis**) | 2026 | Meta-analysis of **53 studies** (**73 samples**, **24,578 participants**, and **365 effect sizes**, published 2019 to 2025) comparing algorithmic and human decisions in HR, across selection, careers, and performance management. Algorithmic decisions are associated with lower perceived justice (including procedural justice), fairness, and trust, and with lower organizational attractiveness and job pursuit intention. Effects are small (correlations of 0.12 to 0.21), come mostly from experimental scenarios, and did not appear among HR managers. Checked against the full text. | [DOI: 10.1016/j.hrmr.2026.101135](https://doi.org/10.1016/j.hrmr.2026.101135) |
| **Wilson & Caliskan** (University of Washington, *AAAI/ACM AIES*, empirical audit) | 2024 | Based on more than **3 million resume-to-job comparisons**, with three open-weight text embedding models and 9 occupations, **85.1%** of the statistical tests for racial bias favored White-associated names and 8.6% favored Black-associated names (p. 1584), with pronounced intersectional disadvantages for Black males. With names of similar frequency in the reference corpus, the pattern reversed: 51.9% of tests favored Black-associated names and 22.2% favored White-associated names (p. 1585). An erratum the authors posted on arXiv in August 2026 states that the gender-only results were inverted, so they are not shown here; the race and intersectional results were replicated. Read in full. | [DOI: 10.1609/aies.v7i1.31748](https://doi.org/10.1609/aies.v7i1.31748) |
| **Wilson, Sim, Gueorguieva & Caliskan** (University of Washington, *AAAI/ACM AIES*, 2025, peer-reviewed experiment) | 2025 | **528 people** screened resumes with and without suggestions from a simulated AI. Without AI, or with AI that had no racial preference, they selected all groups at equal rates. With biased AI, they followed its preference up to **90%** of the time, and even those who found the suggestions poor or unimportant could be influenced. Read in full. | [DOI: 10.1609/aies.v8i3.36749](https://doi.org/10.1609/aies.v8i3.36749) |
| **Wilson, Sim, Gueorguieva, Chatterjee & Caliskan** (*ACM FAccT*, reanalysis of the 2025 experiment) | 2026 | Reanalyzes resume viewing time from the **same experiment with 528 participants**, not an independent sample. After filtering, it analyzes **6,417 resume observations** (pp. 5696–5697). The largest reported contrast was **55.6% longer viewing without AI recommendations than with neutral recommendations** (ratio 1.556; 95% CI: 1.425–1.70; p. 5701). The no-AI condition always came first; practice with the task may explain part of the difference, preventing attribution to AI alone (Appendix I, pp. 5724–5725). These are experimental scenarios in the United States, not real hiring decisions. Published version read in full. | [DOI: 10.1145/3805689.3812381](https://doi.org/10.1145/3805689.3812381) |
| **Hunkenschroer & Luetge** (*Journal of Business Ethics*, **systematic review**) | 2022 | Systematic review of **51 articles**, published across 40 journals in law, management, organizational psychology, and computing (the search also included practitioner-oriented pieces), on the ethics of AI in recruiting and selection. Maps opportunities, risks (bias, lack of transparency and explainability), and ways to reduce those risks. Checked against the full text. | [DOI: 10.1007/s10551-022-05049-6](https://doi.org/10.1007/s10551-022-05049-6) |
| **Köchling & Wehner** (*Business Research*, **systematic review**) | 2020 | Covers **36 articles from 2014 to 2020** on discrimination and fairness in algorithmic recruitment, selection, and employee development (p. 795; methods and selection, pp. 804–808). Most papers are non-empirical; this is not a meta-analysis and does not estimate an overall ATS rejection rate. Discusses how biased historical or unrepresentative data can reproduce discrimination and recommends transparency, data quality controls, and human auditing (pp. 836–840). Published version read in full. | [DOI: 10.1007/s40685-020-00134-w](https://doi.org/10.1007/s40685-020-00134-w) |
| **Raghavan, Barocas, Kleinberg & Levy** (*ACM FAT\*/FAccT*, vendor audit) | 2020 | Reviews what **18 vendors** of algorithmic pre-employment assessments disclosed in April 2019. Their websites generally did not make clear whether or how the models were validated. Also discusses how de-biasing techniques interact with U.S. anti-discrimination law. Read in full. | [arXiv:1906.09208](https://arxiv.org/abs/1906.09208) |

### Opinion surveys and work without peer review

Company surveys often have conflicts of interest and closed methods. Preprints and working papers have not been reviewed yet. Use these figures with care.

| Source and type | Year | Verified findings | Reference |
| --- | --- | --- | --- |
| **Xu, Li & Jiang** (1- and 2-page abstracts reviewed at *ACM EAAMO* and *AAAI/ACM AIES*, 2025; the full paper, with methods and tables, is a preprint) | 2025 | Language models preferred resumes they had written themselves. In simulations of **24 occupations**, applicants who used the same model as the evaluator were **23% to 60%** more likely to be shortlisted than equally qualified people with human-written resumes. | [EAAMO](https://doi.org/10.1145/3757887.3767676), [AIES](https://doi.org/10.1609/aies.v8i3.36755), [arXiv:2509.00462](https://arxiv.org/abs/2509.00462) |
| **Harvard Business School & Accenture** (same study as the row below, adoption data) | 2021 | **63%** of the employers surveyed in the United States, the United Kingdom, and Germany use a recruiting management system (**75%** in the United States and **69%** among companies with more than 1,000 workers). Among those, more than **90%** use it to filter or rank candidates. | [Harvard Business School (Item 60682)](https://www.hbs.edu/faculty/publications/60682) |
| **Harvard Business School & Accenture** (Fuller, Raman, Sage-Gavin & Hines, *Hidden Workers: Untapped Talent*) | 2021 | **88% of employers** agree that automated screening tools vet out qualified high-skills candidates, and **94%** agree on the same failure for middle-skills candidates, because resumes do not match the exact criteria or keywords in the job description. | [Harvard Business School (Item 60682)](https://www.hbs.edu/faculty/publications/60682) |
| **Galdin & Silbert** (labor platform data and simulated model, preprint) | 2025 | When application text stops signaling ability, the **top 20%** of workers are hired **19% less often** and the bottom 20% are hired **14% more often**. | [arXiv:2511.08785](https://arxiv.org/abs/2511.08785) |
| **Gao, Jiang & Yan** (audit of 14 language models, preprint) | 2026 | With **24,024 pairs** of profiles per model, identical except for the name, only the 2023 model favored White-associated names (**2.12 percentage points**). Models released from 2024 on showed no gap or favored Black-associated names (up to **3.01 points**). This contrasts with Wilson & Caliskan: bias depends on the model and the method. | [arXiv:2606.28978](https://arxiv.org/abs/2606.28978) |
| **Pagan, Ebling, Ionescu & Hannák** (cover letter audit, preprint) | 2026 | Across **414,000 evaluations**, with 11 writer and 9 evaluator models, self-preference was weak and went in both directions when the letter was read alone. The larger effect was a disadvantage for letters from small, locally hosted models. This partly contrasts with Xu, Li & Jiang. | [arXiv:2610.41866](https://arxiv.org/abs/2610.41866) |
| **Jabarian & Henkel** (voice agents, field experiment, working paper) | 2026 | Across about **70,000 applications** for customer service jobs in the Philippines, people interviewed by an AI agent were **12%** more likely to get an offer. Human recruiters reviewed the interviews and decided. | [arXiv:2607.28222](https://arxiv.org/abs/2607.28222) |
| **Aka, Palikot, Ansari & Yazdani** (AI interview, two experiments, preprint) | 2026 | For junior technical roles, candidates shortlisted with AI interview information passed the final human interview more often (**17.5 to 20 percentage points**, with wide margins of error). **75%** of invited candidates did not complete the AI interview. Two authors are affiliated with the platform micro1. | [arXiv:2507.08029](https://arxiv.org/abs/2507.08029) |
| **Greenhouse** (opinion survey by a company that sells AI interviews) | 2026 | Among **1,200 job seekers** in the United States, **63%** had been interviewed by an AI, **70%** were not clearly told beforehand, and **38%** had left a hiring process because of it. | [Greenhouse](https://www.greenhouse.com/newsroom/63-of-job-seekers-have-faced-an-ai-interview-most-havent-had-a-good-one-yet) |
| **Robert Half** (opinion survey by a recruiting company, Brazil) | 2026 | **74%** of hiring decision makers say applications made with AI increased the time needed to fill a job. | [Robert Half](https://www.roberthalf.com/br/pt/sobre-robert-half/imprensa/candidaturasgeradas) (in Portuguese) |
| **Michael Page**, *Talent Trends* (opinion survey by a recruiting company) | 2026 | **73%** of Brazilian candidates use AI to adapt their resumes and **55%** of managers use it in recruiting. Figures read in the press, not in the original report. | [InfoMoney](https://www.infomoney.com.br/carreira/todo-mundo-usa-ia-no-curriculo-e-o-rh-ja-nao-sabe-quem-e-quem/) (in Portuguese) |

---

## 3. Platforms operating as ATS today

You have probably applied through an ATS without noticing: click "Apply" on a job board and watch the URL move to one of these recruiting portals.

### Widely used in Brazil

| Platform | Typical usage profile | VagaXcore support |
| --- | --- | --- |
| **[Gupy](https://www.gupy.io)** | Dominant across mid-size and large enterprises in Brazil (also absorbed Kenoby). Uses structured forms, assessments, and relevance sorting for recruiters. | Direct public collection (portal API, no login). |
| **[Sólides](https://solides.com.br/)** | Widely adopted by Brazilian SMBs; combines job management with behavioral profiling. | Direct public collection via official candidate MCP (no login). |
| **[Quickin](https://www.quickin.io/)** | Used by recruiting agencies, lean hiring teams, and tech companies for screening and active sourcing. | Incremental public collection via sitemap and JSON-LD (no login). |

### Common across global and remote tech employers

| Platform | Where you typically encounter it |
| --- | --- |
| **[Workday](https://www.workday.com)** | Large multinationals and Fortune 500 enterprises. |
| **[Greenhouse](https://www.greenhouse.com)** | Growth-stage tech companies, startups, and global teams. |
| **[Lever](https://www.lever.co)** | Engineering, product, and international startup hiring teams. |
| **[Ashby](https://www.ashbyhq.com)** | Modern tech startups and remote-first companies. |
| **[SmartRecruiters](https://www.smartrecruiters.com)** | Mid-market and enterprise teams operating across regions. |
| **[iCIMS](https://www.icims.com)** | High-volume corporate hiring (retail, industrial, enterprise services). |
| **[Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/)** (including legacy Taleo) | Large legacy corporations and global groups. |
| **SAP SuccessFactors** | Multinationals running on the SAP ecosystem. |

*(Note: platforms like LinkedIn, Indeed, Glassdoor, Catho, ProgramaThor, Trampos.co, and MeuHome act primarily as job boards or aggregators that frequently redirect applications into one of the ATS platforms above.)*

### What Gupy says about its own ranking

Summary of Gupy's own pages (in Portuguese), read on 2026-12-30. The main ones are the [technical overview](https://suporte.gupy.io/s/suporte/article/Como-a-Inteligencia-Artificial-da-Gupy-funciona-na-ordenacao-de-pessoas-candidatas-visao-tecnica?language=pt_BR), the [Default ranking](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas) page, and the [help center for candidates](https://suporte-candidatos.gupy.io/s/article/Como-as-empresas-utilizam-a-nova-ordena%C3%A7%C3%A3o-de-candidaturas-da-Gupy?language=pt_BR). This is the company describing its own product; we found no published independent audit.

- **What it does:** sorts applications into four match bands (very high, high, medium, and low). According to Gupy, the ranking does not approve, reject, or apply a cut-off score, and every application stays visible to the company. The [knockout questions](https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy) a company sets up are separate and can eliminate candidates.
- **Default ranking, [ten criteria](https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas):** experience, education, courses and certificates, skills, languages, salary, distance, employee referral, internal application, and pre-interview. Most depend on the job: skills and languages only count if the company registered them, salary only if both the range and the expectation are given, distance only for on-site or hybrid jobs.
- **Custom ranking:** the company picks the criteria and weights, and may add cultural fit.
- **Quick Apply (Candidatura Rápida):** has its own ranking with fixed criteria.

#### Common questions

| Question | What Gupy publishes |
| --- | --- |
| **Does it compare with LinkedIn?** | We found no page saying so. The ranking [does not consider what is not in the application](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). LinkedIn appears as the source of a [file to import](https://www.gupy.io/blog-do-emprego/preenchimento-de-curriculo). A recruiter may still open the profile on their own. |
| **Does it look for keywords or meaning?** | The [technical overview](https://suporte.gupy.io/s/suporte/article/Como-a-Inteligencia-Artificial-da-Gupy-funciona-na-ordenacao-de-pessoas-candidatas-visao-tecnica?language=pt_BR) describes language processing and an in-house machine learning model, with no generative AI in the calculation. Courses and certificates are compared by name or area. |
| **Do referrals count?** | Yes, they are one of the ten criteria. Under the [terms of use](https://www.gupy.io/termos-de-uso-recrutamento-e-selecao-candidatos), the person who referred you must confirm it. |
| **Do skills need proof?** | No page we read says the AI checks whether the information is true. It compares what was written. Showing where you used a skill helps the person reading. |
| **Does a low match mean a bad profile?** | Not necessarily. An incomplete resume tends to lower the match, which indicates [less information, not necessarily a worse profile](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). |

#### What being at the top means

Gupy defines the top as the profile [closest to whom the company, or the market, has historically hired](https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas) for that type of job. It warns that this may [reproduce past hiring behavior](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). It measures similarity, not quality.

The company also reports that [65% of hires come from the first 10 ranked resumes](https://www.gupy.io/blog/gaia-inteligencia-artificial-gupy). The figure comes with no method or sample, and has at least two readings: the order gets it right, or recruiters stop reading early. Both can be true at once.

- **False positive:** someone at the top who does not fit the job. The company finds out in the interview.
- **False negative:** someone who would fit and landed at the bottom. If nobody reads the resume, nobody notices, and the error never becomes data. We found no published rate for either.

#### Where Gupy's pages disagree

- **Criteria:** the [blog](https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy) highlights Experience and Skills; the help center for candidates lists six criteria and leaves skills to the custom ranking; the support pages for companies, dated 2026-12-04, list ten. We use the most recent and detailed ones.
- **PDF:** one page says PDFs are [read as images](https://www.gupy.io/blog-do-emprego/boas-praticas-curriculo-gupy) and recommends `.doc` or `.docx`; another also recommends the [file exported from LinkedIn](https://www.gupy.io/blog-do-emprego/preenchimento-de-curriculo). Both agree on a single column.

**What you can do:** fill in every field that is true for you, describe what you did in each role (not just the title), write in the language of the job, and review what was imported from the file.

### Each platform asks for different things. Prepare each one.

Being found and being chosen are not the same. From the outside, nobody can tell what weighed in each decision: it changes with the company, the job, and who reads. So take care of every field and tell the same story in all of them.

On Gupy, according to its own pages (in Portuguese), read on 2026-12-30:

| What you fill in | Does the AI ranking use it? | How to prepare |
| --- | --- | --- |
| **Profile resume** | Yes. | You [can only have one](<https://www.gupy.io/blog-do-emprego/boas-praticas-curriculo-gupy>), so it goes to every job. Write it for the role you want most, while still serving the other jobs you care about. |
| **Work experience** | Yes, for every job. | Describe what you did, the tools, and the [results it brought](<https://www.gupy.io/blog-do-emprego/informacoes-no-curriculo>), with numbers when they exist. If you do not have the number, do not make one up: say what changed. |
| **Skills ([up to 30](<https://suporte-candidatos.gupy.io/s/article/Como-adicionar-habilidades-ao-seu-curriculo-na-Gupy?language=pt_BR>))** | It depends. [They only count if the company registered skills for the job](<https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas>). | Fill in what is true and shows up in your experience. |
| **Personalize application (Apresente-se)**, up to 1,500 characters | [No](<https://suporte-candidatos.gupy.io/s/article/Como-personalizar-sua-candidatura?language=pt_BR>). The text is sent to the company's HR. | It is optional and changes with each job. Link one or two of your results to the challenge in the posting. You can change it after sending. |
| **Company questions** | They are not among the [ten criteria](<https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas>), but [knockout questions](<https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy>) can eliminate you. | Read carefully: answers [cannot be edited after you send them](<https://conteudos.gupy.io/hubfs/Ebook_Manual_completo_para_conquistar_a_vaga_dos_sonhos_2.pdf>). |

**Being outside the ranking does not mean weighing less.** Someone may show up near the top and move forward because of the Apresente-se text, for example. Gupy does not publish how many HR people read it or how much it weighs.

**Gupy Talent Pool (Banco de Talentos Gupy): companies can also find you without an application.** According to pages read on 2026-12-31:

- **How it works:** recruiters [search profiles with filters or get recommendations](<https://suporte.gupy.io/s/suporte/article/O-que-e-o-Banco-de-Talentos-Gupy?language=pt_BR>) and can add you to a job. This does not guarantee an interview.
- **It may already be on:** when you finish an application, your resume [enters the pool automatically](<https://suporte-candidatos.gupy.io/s/article/Como-aumentar-a-possibilidade-de-seu-perfil-ser-localizado-por-uma-recrutadora-atraves-do-Banco-de-Talentos-Gupy?language=pt_BR>), and a message says so at the end. Diversity data only goes in if you choose to share it.
- **How to change it:** in the job portal, under **Minha conta > Gerenciar compartilhamento com o Banco de Talentos Gupy**. If you leave, you [can no longer be found and stop getting recommendations](<https://suporte-candidatos.gupy.io/s/article/Estou-recebendo-e-mails-que-nao-sao-sobre-o-meu-processo-seletivo-O-que-sao?language=pt_BR>).
- **If you want to be found:** keep your resume up to date and check your email and **Minhas candidaturas**. When a company adds you to a job, [you may still have to answer its questions](<https://suporte-candidatos.gupy.io/s/article/Estou-recebendo-e-mails-que-nao-sao-sobre-o-meu-processo-seletivo-O-que-sao?language=pt_BR>), and it can then see your contact details.

On Sólides, according to its own pages (in Portuguese), read on 2026-12-31:

| What you fill in | What Sólides says | How to prepare |
| --- | --- | --- |
| **Company questions** | They may show up [when you apply](https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas) or [arrive later, by email](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada). In one application we saw, the screen warned that they were knockout questions and could not be edited. | Read all of them before writing and answer only what is true. Check each answer before saving. |
| **"Habilidades para a vaga" (job skills)** | These are the ones the company asks for in that posting. You mark None, Basic, Intermediate, or Advanced for each one. In the same application, the screen said they were knockout items. The criteria and automatic elimination rules are set by [the hiring company](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>), not by Sólides, and the posting may not say which level eliminates you. | Some postings show the required level next to each skill: read it first. Mark the level you can back up with an example in the interview. |
| **"Suas habilidades" (your skills)** | These belong to your profile, also with levels. In the list we saw, almost all were behavioral, with few tools, such as Microsoft Office (Pacote Office). | Do not rely on this list alone to show your technical skills: write the tools in your work experience, with what you did with them. If the same skill is in both fields, use the same level, even if the name changes a little. |
| **Languages** | In the same application, there were seven levels, from None (Nenhum) to full command (Domínio Pleno), each describing what the person can do. | Choose by the description, not by the name of the level. Use the same level in your resume and be ready to talk in that language if the job asks for it. |
| **Pending items after applying** | The [automatic email is sent only once](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada). The "Pré-candidatura" filter, under "Minhas Candidaturas", shows what is missing. | Look there after you apply. If you see "Continuar candidatura", something still needs an answer. On the application screen, look for fields in red: the summary beside them may say nothing is missing. |
| **Profile data** | The quick application (Candidatura Rápida) [uses what is already registered](https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas). | Update your profile first. The full application (Candidatura Completa) takes you there. |
| **Profiler (behavioral test)** | It is [required for the process to move on](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada), but may be requested only later. It takes [about 7 minutes](https://ajuda.solides.com.br/hc/pt-br/articles/49668140706317-Como-preencher-o-teste-Profiler-Para-Candidatos), and Sólides says there are no right or wrong answers. | Answer calmly and honestly when the request arrives. |

**If only an automatic rule eliminated you,** you can ask the hiring company for a review, under article 20 of the LGPD, the Brazilian data protection law. The [ATS terms](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>) say it is up to the company to answer. This does not guarantee a different result.

**Your data on Sólides,** according to its [privacy policy](<https://solides.com.br/politica-de-privacidade/>) of 2026-11-12:

- In steps with AI, it may record voice and video, and needs your consent first. You can refuse, but you do not take that step. Another way to take part depends on being available.
- Your resume may stay in the talent pool for future jobs, with no fixed period in the policy.
- Deleting the account is final: it also erases your history and notifies the company running the hiring process.

The questions change with each job. Some ask for quick facts, such as a driver's license, your city, travel, and start date. Others ask about a specific experience: say where and how you did it or, if you did not, say so.

**On any platform, before you send:**

- Check whether one resume goes to every job or you can send one file per job. With a single one, it has to serve the jobs you care about most. With one per job, highlight what that posting asks for.
- Look for the part that changes with each application, such as a letter, a message, or questions, and use it for what the resume does not show.
- Make sure the resume, skills, answers, and text tell the same story.
- After you send, check the website and your email for any pending question or test.

**Do not pay to take part in a hiring process.** According to pages read on 2026-12-31 (in Portuguese), Gupy [does not charge](<https://www.gupy.io/blog-do-emprego/vagas-falsas>) for sign-up, hiring processes, courses, or certificates. Sólides [says the same](<https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas>) about jobs, exams, courses, and materials, and [forbids companies](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>) from posting jobs that charge candidates. Catho warns that [no legitimate company charges to interview candidates](<https://www.catho.com.br/carreira-sucesso/como-identificar-a-fraude-de-vagas-falsas/>). If someone asks for money on behalf of a company or platform, do not pay, keep the messages, and check the job on the official website, typing the address instead of opening the link you received.

We have not read official pages from other platforms on how many resumes each account keeps, so we make no claims about them.

Gupy and Sólides are here because they publish these explanations, not out of preference. If you know an equivalent page from Quickin or another platform, [open an issue](https://github.com/Taresu/vagaxcore/issues/new/choose).

---

## 4. Where VagaXcore stands

Companies use an ATS to organize candidates. VagaXcore is like an ATS on the job seeker's side: it gathers jobs, compares them with your profile, and tracks your applications.

**VagaXcore** is **not** an official simulator of proprietary ATS algorithms and **not** a punitive score for candidates.

Its local **Fit score (0 to 100)** flips the lens into **transparent job-for-candidate triage**, running strictly on your own machine to show openly:

1. Which technical requirements in a posting are backed by real evidence in your resume, and which ones are genuine gaps.
2. Whether the seniority, track, and work model (remote, hybrid, or on-site) match what you actually want.
3. Which skills appear most often across your target market, helping guide honest study without keyword stuffing or mass auto-apply spam.

### How Fit handles the same problems

Every automated screening makes mistakes. The difference is being able to see the math. Fit adds up requirements (45), area (20), location (20), and seniority (15), and shows the reason for each part.

| Problem | What Fit does | Limit |
| --- | --- | --- |
| **The job uses another name for what you know** | Compares through groups of synonyms and acronyms. | It does no semantic analysis: a term outside the groups goes unnoticed. |
| **One name contains another** | "React Native" alone does not count as React. | Depends on the terms registered for your area. |
| **Repeating words to climb** | Each term counts once, even if repeated. | |
| **Short or vague posting** | With fewer than six recognized terms, the requirements score moves toward the middle, and the screen says so. | A middle score means little information, not an average job. |
| **Generic terms in a job from another area** | Excel, English, and similar terms add no points when the title is from another area. | |
| **A plus treated as a requirement** | What the posting calls a plus counts half. | Depends on the posting separating the two. |
| **Skill without proof** | "Evidence in your profile" means the skill is in the profile you confirmed. | VagaXcore does not check whether it is true. |

Referrals and salary are not part of Fit. It does not predict your position in any company's list. A low Fit can be a false negative: read the posting before dropping a job you care about.

---

## 5. Practical formatting checklist (Canva, Word, and Gupy)

If you maintain a visual resume (especially in **Design**, built with **Canva**, Figma, or Illustrator), keep a clean selectable-text copy specifically for ATS applications:

- **Use single-column selectable text:** export a text-based `.pdf` or plain `.docx`. Avoid image-only or flattened PDFs.
- **Avoid tables, text boxes, and skill bars:** automated parsers frequently scramble reading order across two-column layouts, floating icons, or star/bar meters (e.g., 4/5 stars in Figma).
- **Place contact details and links in the main body:** keep email, LinkedIn, and portfolio (Behance, Dribbble, website) or GitHub links in the document body rather than hidden headers or footers.
- **Mirror acronyms and full names (when truthful):** for example, `IAM (Identity and Access Management)` or `UX/UI (User Experience / User Interface)`.
- **Complete structured form fields on Gupy and similar portals:** attaching a PDF does not replace filling out experience, education, and skills inside the ATS form.
- **Run VagaXcore's local check:** when importing a `.pdf`, `.docx`, `.txt`, or `.md` file on **`/configurar`**, the app separates what to fix, what is worth reviewing, and what only you can check, with the reason and source of each warning, without uploading your resume anywhere. The **resume guide** (`/guia-curriculo`, in Portuguese) gathers the same advice and works without a file.
