# De onde vêm os termos do exemplo do site

Contagem feita em 21/12/2026 com `uv run python scripts/site_terms.py`, na busca pública do [portal da Gupy](https://portal.gupy.io/), sem login.

Para cada especialidade, o script busca os nomes de cargo da coluna **Buscas**, lê até 100 vagas por busca e fica só com as que têm um desses nomes no título. Depois conta quantas citam cada termo, no título ou na descrição.

Limites: é um retrato de um dia, só da Gupy, e as buscas trazem no máximo 100 vagas cada. Um termo citado não quer dizer que é obrigatório. Onde foram lidas menos de 15 vagas, o número é um sinal fraco. Serve para mostrar o que aparece com frequência, não para medir o mercado.

## Dados e IA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Análise e BI | analista de dados, business intelligence, power bi | 84 | SQL 79%, Power BI 74%, Python 58%, Excel 39%, DAX 26%, ETL 25% |
| Engenharia | engenheiro de dados, engenharia de dados | 37 | SQL 81%, ETL 59%, Databricks 59%, Azure 57%, Python 51%, Git 51% |
| Ciência | cientista de dados, ciência de dados | 50 | Python 86%, SQL 70%, Scikit-learn 36%, Git 40%, Pandas 26%, TensorFlow 22% |
| IA generativa | inteligência artificial, ia generativa, engenheiro de ia | 54 | Python 65%, SQL 39%, RAG 41%, Azure 35%, Embeddings 22%, LangChain 19% |
| MLOps | mlops, machine learning | 9 | Python 78%, Docker 33%, Linux 33%, CI/CD 33%, Azure 33%, AWS 33% |

## Design

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| UX/UI | ux, product designer, ui designer | 36 | Figma 58%, Usabilidade 61%, Sketch 17%, Adobe XD 14%, HTML 14%, CSS 14% |
| Gráfico | designer gráfico, design gráfico | 31 | Photoshop 81%, Illustrator 74%, InDesign 58%, Figma 29%, Tipografia 26%, Premiere 19% |
| Marca | branding, diretor de arte | 18 | Branding 83%, Photoshop 22%, InDesign 17%, Figma 11%, Storytelling 11%, Copywriting 11% |
| Vídeo e 3D | motion, editor de vídeo, videomaker, 3d | 16 | Premiere 62%, After Effects 56%, Photoshop 38%, 3D 25%, Illustrator 19%, Blender 12% |
| Redes sociais | social media, redes sociais | 61 | Canva 36%, Storytelling 16%, Copywriting 13%, Branding 13%, Photoshop 10%, Premiere 7% |

## Infra e cloud

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| DevOps | devops | 53 | CI/CD 81%, Kubernetes 72%, Terraform 64%, AWS 64%, Python 60%, Docker 53% |
| Cloud | cloud, aws, azure | 77 | AWS 70%, Azure 55%, Terraform 43%, CI/CD 40%, Kubernetes 36%, GCP 29% |
| SRE | sre, site reliability | 26 | Kubernetes 77%, CI/CD 69%, AWS 62%, Linux 54%, Terraform 54%, Grafana 46% |
| Redes | analista de redes, redes | 73 | Cisco 36%, Fortinet 27%, VPN 16%, TCP/IP 15%, Firewall 15%, DNS 14% |
| Servidores | infraestrutura de ti, analista de infraestrutura, sysadmin | 87 | Windows 56%, Linux 47%, Azure 36%, DNS 36%, VMware 26%, DHCP 26% |
| DevSecOps | devsecops | 12 | CI/CD 83%, IAM 58%, SAST 58%, Python 50%, Kubernetes 50%, OWASP 50% |

## Programação

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Backend | backend, back-end, desenvolvedor java, desenvolvedor python, .net | 137 | Java 43%, Git 46%, SQL 48%, AWS 37%, CI/CD 39%, Docker 29% |
| Frontend | frontend, front-end, react | 53 | React 94%, Git 57%, TypeScript 55%, CI/CD 49%, JavaScript 45%, CSS 25% |
| Fullstack | fullstack, full stack | 107 | Git 63%, React 58%, Java 50%, AWS 46%, CI/CD 46%, TypeScript 42% |
| Mobile | mobile, android, flutter, ios | 42 | Android 74%, Git 55%, iOS 52%, Kotlin 38%, CI/CD 31%, Swift 26% |
| SAP | abap, sap | 77 | SAP 100%, ABAP 31%, ITIL 10%, SQL 9%, Excel 5%, Power BI 5% |

## QA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Geral | qa, quality assurance, analista de testes | 59 | SQL 44%, Postman 46%, CI/CD 41%, Java 34%, Jenkins 34%, Git 39% |
| Automação | automação de testes, qa automation, sdet | 4 | Java 100%, Selenium 100%, Appium 100%, Jira 75%, Cucumber 75%, BDD 75% |

## Segurança

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| AppSec | appsec, segurança de aplicações, application security | 8 | OWASP 88%, CI/CD 75%, SAST 75%, DAST 62%, Python 62%, JWT 50% |
| Blue Team | soc, blue team, resposta a incidentes, cyber security | 26 | SIEM 69%, SOC 69%, EDR 46%, NIST 42%, WAF 31%, SOAR 27% |
| Red Team | pentest, red team, segurança ofensiva | 11 | Pentest 64%, OWASP 36%, Python 27%, Linux 18%, API security 18%, JWT 9% |
| GRC | grc, governança de segurança, privacidade | 15 | LGPD 60%, NIST 40%, COBIT 13%, ISO 22301 13%, Excel 13%, Power BI 13% |
| Identidade | iam, gestão de acessos, gestão de identidade | 10 | IAM 90%, PAM 40%, Python 40%, LGPD 30%, Entra ID 30%, MFA 30% |
| DevSecOps | devsecops | 12 | CI/CD 83%, IAM 58%, SAST 58%, Python 50%, Kubernetes 50%, OWASP 50% |
