# De onde vêm os termos do exemplo do site

Contagem feita em 22/12/2026 com `uv run python scripts/site_terms.py`, na busca pública do [portal da Gupy](https://portal.gupy.io/), sem login.

Para cada especialidade, o script busca os nomes de cargo da coluna **Buscas**, lê até 100 vagas por busca e fica só com as que têm um desses nomes no título. Depois conta quantas citam cada termo, no título ou na descrição.

Em **Pesquisa UX** quase não há vagas com esse cargo no título. Por isso a contagem usa as vagas de UX e produto cujo texto também cita pesquisa com usuários, testes de usabilidade ou design de serviços.

## Como ler

- Os nomes são os dos botões do site. **Linux** reúne servidores, infraestrutura e banco de dados. **DevSecOps** aparece em duas áreas, com as mesmas vagas.
- Só os seis termos do exemplo são contados, escritos como estão aqui. Sinônimos e outros termos ficam de fora.
- A mesma vaga achada em duas buscas conta uma vez. A mesma vaga publicada com códigos diferentes, em várias cidades por exemplo, conta mais de uma.
- Com menos de 15 vagas, a tabela mostra a contagem em vez da porcentagem, porque o sinal é fraco.

## Limites

- **A busca puxa o resultado.** Quando a tecnologia faz parte da busca, como react, aws, power bi, sap ou desenvolvedor java, a porcentagem dela sobe por isso. Não serve para comparar React com Vue, nem AWS com GCP.
- É um retrato de um dia, só da Gupy, com no máximo 100 vagas por busca. Serve para mostrar o que aparece com frequência, não para medir o mercado.
- Um termo citado não quer dizer que é obrigatório.

## Dados e IA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Análise e BI | analista de dados, business intelligence, power bi | 82 | SQL 78%, Power BI 73%, Python 59%, Excel 39%, ETL 28%, DAX 26% |
| Engenharia | engenheiro de dados, engenharia de dados | 37 | SQL 81%, ETL 59%, Databricks 59%, Azure 57%, Python 51%, Git 51% |
| Ciência | cientista de dados, ciência de dados | 50 | Python 84%, SQL 68%, Git 38%, Scikit-learn 34%, Pandas 24%, TensorFlow 22% |
| IA generativa | inteligência artificial, ia generativa, engenheiro de ia | 54 | Python 65%, RAG 41%, SQL 39%, Azure 35%, Embeddings 22%, LangChain 19% |
| MLOps | mlops, machine learning | 9 | Python 7 de 9, Docker 3 de 9, Linux 3 de 9, CI/CD 3 de 9, Azure 3 de 9, AWS 3 de 9 |

## Design

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| UX/UI | ux, product designer, ui designer | 36 | Usabilidade 64%, Figma 58%, Sketch 17%, Adobe XD 14%, HTML 11%, CSS 11% |
| Gráfico | designer gráfico, design gráfico | 29 | Photoshop 79%, Illustrator 79%, InDesign 55%, Figma 31%, Tipografia 28%, Premiere 21% |
| Marca | branding, diretor de arte | 15 | Branding 93%, Photoshop 13%, Figma 13%, Storytelling 13%, Copywriting 13%, InDesign 7% |
| Motion | motion, editor de vídeo, videomaker, 3d | 15 | Premiere 67%, After Effects 60%, Photoshop 40%, 3D 27%, Illustrator 20%, Blender 13% |
| Redes sociais | social media, redes sociais | 58 | Canva 38%, Storytelling 17%, Copywriting 14%, Branding 14%, Photoshop 10%, Premiere 7% |
| Pesquisa UX | ux, product designer, ui designer, designer de produto | 21 | Usabilidade 86%, Figma 71%, Acessibilidade 62%, Design system 38%, Design thinking 29%, Service design 19% |

## Infra e cloud

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| DevOps | devops | 51 | CI/CD 80%, Kubernetes 71%, Terraform 63%, AWS 63%, Python 59%, Docker 53% |
| Cloud | cloud, aws, azure | 75 | AWS 71%, Azure 55%, Terraform 43%, CI/CD 41%, Kubernetes 36%, GCP 29% |
| SRE | sre, site reliability | 26 | Kubernetes 77%, CI/CD 69%, AWS 62%, Linux 54%, Terraform 54%, Grafana 46% |
| Redes | analista de redes, redes | 72 | Cisco 36%, Fortinet 28%, VPN 17%, TCP/IP 15%, Firewall 15%, DNS 14% |
| Linux | infraestrutura de ti, analista de infraestrutura, sysadmin, dba, administrador de banco de dados | 113 | Windows 49%, Linux 49%, Azure 37%, DNS 27%, VMware 20%, DHCP 20% |
| DevSecOps | devsecops | 12 | CI/CD 10 de 12, IAM 7 de 12, SAST 7 de 12, Python 6 de 12, Kubernetes 6 de 12, OWASP 6 de 12 |

## Programação

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Backend | backend, back-end, desenvolvedor java, desenvolvedor python, .net | 137 | Git 47%, SQL 47%, Java 43%, CI/CD 39%, AWS 38%, Docker 29% |
| Frontend | frontend, front-end, react | 51 | React 94%, Git 59%, TypeScript 55%, CI/CD 49%, JavaScript 47%, CSS 25% |
| Fullstack | fullstack, full stack | 106 | Git 62%, React 58%, Java 48%, AWS 45%, CI/CD 45%, TypeScript 42% |
| Mobile | mobile, android, flutter, ios | 42 | Android 74%, Git 55%, iOS 52%, Kotlin 38%, CI/CD 31%, Swift 26% |
| SAP | abap, sap | 76 | SAP 100%, ABAP 32%, ITIL 9%, SQL 9%, Excel 5%, Power BI 5% |

## QA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Testes | qa, quality assurance, analista de testes | 60 | Postman 45%, SQL 43%, CI/CD 40%, Git 38%, Java 33%, Jenkins 33% |
| Automação | automação de testes, qa automation, sdet | 4 | Java 4 de 4, Selenium 4 de 4, Appium 4 de 4, Jira 3 de 4, Cucumber 3 de 4, BDD 3 de 4 |

## Segurança

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| AppSec | appsec, segurança de aplicações, application security | 8 | OWASP 7 de 8, CI/CD 6 de 8, SAST 6 de 8, DAST 5 de 8, Python 5 de 8, JWT 4 de 8 |
| Blue Team | soc, blue team, resposta a incidentes, cyber security | 24 | SIEM 71%, SOC 71%, EDR 46%, NIST 38%, WAF 29%, SOAR 29% |
| Red Team | pentest, red team, segurança ofensiva | 11 | Pentest 7 de 11, OWASP 4 de 11, Python 3 de 11, Linux 2 de 11, API security 2 de 11, JWT 1 de 11 |
| GRC | grc, governança de segurança, privacidade | 15 | LGPD 60%, NIST 40%, COBIT 13%, ISO 22301 13%, Excel 13%, Power BI 13% |
| Identidade | iam, gestão de acessos, gestão de identidade | 11 | IAM 10 de 11, Python 5 de 11, PAM 4 de 11, LGPD 3 de 11, Entra ID 3 de 11, MFA 3 de 11 |
| DevSecOps | devsecops | 12 | CI/CD 10 de 12, IAM 7 de 12, SAST 7 de 12, Python 6 de 12, Kubernetes 6 de 12, OWASP 6 de 12 |
