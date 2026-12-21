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

Below are verifiable public references (institutional reports, empirical audits, systematic reviews, and peer-reviewed meta-analysis) examining ATS adoption and automated screening effects:

| Source and type | Year | Verified findings | Reference |
| --- | --- | --- | --- |
| **Jobscan** (annual audit of Fortune 500 career pages) | Ongoing | Roughly **97% to 99%** of Fortune 500 companies use an ATS (such as Workday, Oracle/Taleo, SAP SuccessFactors, iCIMS, and Greenhouse) to process online applications. The report also notes that ATS platforms operate largely as searchable databases and filters rather than automatic rejectors. | [Jobscan: Fortune 500 ATS](https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/) |
| **Harvard Business School & Accenture** (Fuller, Raman, Sage-Gavin & Hines, *Hidden Workers: Untapped Talent*) | 2021 | **88% of employers** agree that automated screening tools vet out qualified high-skills candidates, and **94%** agree on the same failure for middle-skills candidates, because resumes do not match the exact criteria or keywords in the job description. | [Harvard Business School (Item 60682)](https://www.hbs.edu/faculty/publications/60682) |
| **Moritz, Pomrehn, Steinmetz & Wehner** (*Human Resource Management Review*, **meta-analysis**) | 2026 | Meta-analysis of **30 studies** (**42 samples**, **10,601 participants**, and **591 effect sizes**) comparing algorithmic and human HR decision-making. Algorithmic hiring reduces perceived procedural justice, trust, and organizational attractiveness relative to human evaluation. | [DOI: 10.1016/j.hrmr.2026.101135](https://doi.org/10.1016/j.hrmr.2026.101135) |
| **Wilson & Caliskan** (University of Washington, *AAAI/ACM AIES*, empirical audit) | 2024 | Across more than **3 million resume-to-job comparisons** using open-weight text embedding models (an architecture widely used in modern AI screening tools), White-associated names were favored in **85.1%** of cases and female-associated names in **11.1%**, with pronounced intersectional disadvantages for Black males. | [arXiv:2407.20371](https://arxiv.org/abs/2407.20371) |
| **Hunkenschroer & Luetge** (*Journal of Business Ethics*, **systematic review**) | 2022 | Systematic review of **51 academic articles** on the ethics of AI-enabled recruiting and selection, mapping efficiency gains, bias risks, opacity ("black box" scoring), and mitigation measures across hiring stages. | [DOI: 10.1007/s10551-022-05049-6](https://doi.org/10.1007/s10551-022-05049-6) |
| **Raghavan, Barocas, Kleinberg & Levy** (*ACM FAT\*/FAccT*, vendor audit) | 2020 | Evaluates commercial claims and technical practices of algorithmic hiring vendors, highlighting opacity around scoring criteria and calling for independent auditing and human oversight. | [arXiv:1906.09208](https://arxiv.org/abs/1906.09208) |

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

---

## 4. Where VagaXcore stands

**VagaXcore** is **not** an official simulator of proprietary ATS algorithms and **not** a punitive score for candidates.

Its local **Fit score (0 to 100)** flips the lens into **transparent job-for-candidate triage**, running strictly on your own machine to show openly:

1. Which technical requirements in a posting are backed by real evidence in your resume, and which ones are genuine gaps.
2. Whether the seniority, track, and work model (remote, hybrid, or on-site) match what you actually want.
3. Which skills appear most often across your target market, helping guide honest study without keyword stuffing or mass auto-apply spam.

---

## 5. Practical formatting checklist (Canva, Word, and Gupy)

If you maintain a visual resume (especially in **Design**, built with **Canva**, Figma, or Illustrator), keep a clean selectable-text copy specifically for ATS applications:

- **Use single-column selectable text:** export a text-based `.pdf` or plain `.docx`. Avoid image-only or flattened PDFs.
- **Avoid tables, text boxes, and skill bars:** automated parsers frequently scramble reading order across two-column layouts, floating icons, or star/bar meters (e.g., 4/5 stars in Figma).
- **Place contact details and links in the main body:** keep email, LinkedIn, and portfolio (Behance, Dribbble, website) or GitHub links in the document body rather than hidden headers or footers.
- **Mirror acronyms and full names (when truthful):** for example, `IAM (Identity and Access Management)` or `UX/UI (User Experience / User Interface)`.
- **Complete structured form fields on Gupy and similar portals:** attaching a PDF does not replace filling out experience, education, and skills inside the ATS form.
- **Run VagaXcore's local readability checklist:** when importing a `.pdf`, `.docx`, `.txt`, or `.md` file on **`/configurar`**, the app runs a deterministic local check (selectable text, sections, contact links, table/textbox warnings, and concrete evidence) without uploading your resume anywhere.
