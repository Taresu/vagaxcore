# De onde vêm os termos do exemplo do site

Contagem feita em 30/12/2026 com `uv run python scripts/site_terms.py`, na busca pública do [portal da Gupy](https://portal.gupy.io/), sem login.

Para cada especialidade, o script busca os nomes de cargo da coluna **Buscas**, lê até 100 vagas por busca e fica só com as que têm um desses nomes no título. Depois conta quantas citam cada termo, no título ou na descrição.

Em **Pesquisa UX** quase não há vagas com esse cargo no título. Por isso a contagem usa as vagas de UX e produto cujo texto também cita pesquisa com usuários, testes de usabilidade ou design de serviços.

## Como ler

- Os nomes são os dos botões do site. **Linux** reúne servidores, infraestrutura e banco de dados. **DevSecOps** aparece em duas áreas, com as mesmas vagas.
- Só os seis termos do exemplo são contados, escritos como estão aqui. Sinônimos e outros termos ficam de fora.
- Os termos do exemplo foram escolhidos na contagem de 22/12/2026. As vagas abertas mudam, e um deles pode aparecer com zero.
- A mesma vaga achada em duas buscas conta uma vez. A mesma vaga publicada com códigos diferentes, em várias cidades por exemplo, conta mais de uma.
- Com menos de 15 vagas, a tabela mostra a contagem em vez da porcentagem, porque o sinal é fraco.

## Limites

- **A busca puxa o resultado.** Quando a tecnologia faz parte da busca, como react, aws, power bi, sap ou desenvolvedor java, a porcentagem dela sobe por isso. Não serve para comparar React com Vue, nem AWS com GCP.
- É um retrato de um dia, só da Gupy, com no máximo 100 vagas por busca. Serve para mostrar o que aparece com frequência, não para medir o mercado.
- Um termo citado não quer dizer que é obrigatório.

## Dados e IA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Análise e BI | analista de dados, business intelligence, power bi | 80 | SQL 78%, Power BI 68%, Python 62%, Excel 35%, ETL 26%, DAX 20% |
| Engenharia | engenheiro de dados, engenharia de dados | 39 | SQL 79%, ETL 62%, Python 59%, Azure 51%, Git 49%, Databricks 46% |
| Ciência | cientista de dados, ciência de dados | 43 | Python 84%, SQL 67%, Scikit-learn 30%, Git 30%, Pandas 26%, TensorFlow 12% |
| IA generativa | inteligência artificial, ia generativa, engenheiro de ia | 57 | Python 72%, SQL 44%, RAG 44%, Azure 40%, Embeddings 26%, LangChain 16% |
| MLOps | mlops, machine learning | 5 | Python 5 de 5, Linux 2 de 5, Azure 2 de 5, AWS 2 de 5, Docker 1 de 5, CI/CD 1 de 5 |

## Design

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| UX/UI | ux, product designer, ui designer | 39 | Usabilidade 64%, Figma 62%, Sketch 18%, Adobe XD 15%, HTML 13%, CSS 13% |
| Gráfico | designer gráfico, design gráfico | 28 | Photoshop 82%, Illustrator 82%, InDesign 54%, Figma 29%, Tipografia 29%, Premiere 25% |
| Marca | branding, diretor de arte | 13 | Branding 12 de 13, Photoshop 1 de 13, Figma 1 de 13, Storytelling 1 de 13, Copywriting 1 de 13, InDesign 0 de 13 |
| Motion | motion, editor de vídeo, videomaker, 3d | 13 | Premiere 8 de 13, After Effects 7 de 13, Photoshop 4 de 13, 3D 3 de 13, Illustrator 3 de 13, Blender 2 de 13 |
| Redes sociais | social media, redes sociais | 50 | Canva 38%, Storytelling 18%, Branding 18%, Photoshop 14%, Copywriting 10%, Premiere 8% |
| Pesquisa UX | ux, product designer, ui designer, designer de produto | 23 | Usabilidade 87%, Figma 74%, Acessibilidade 57%, Design system 35%, Design thinking 30%, Service design 13% |

## Infra e cloud

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| DevOps | devops | 41 | CI/CD 83%, Kubernetes 76%, Terraform 73%, AWS 63%, Docker 56%, Python 49% |
| Cloud | cloud, aws, azure | 75 | AWS 67%, Azure 45%, CI/CD 40%, Terraform 39%, GCP 28%, Kubernetes 27% |
| SRE | sre, site reliability | 21 | Kubernetes 71%, CI/CD 71%, AWS 67%, Linux 48%, Terraform 48%, Grafana 48% |
| Redes | analista de redes, analista redes | 27 | Cisco 67%, Fortinet 37%, TCP/IP 37%, Firewall 37%, DNS 30%, VPN 22% |
| Linux | infraestrutura de ti, analista de infraestrutura, sysadmin, dba, administrador de banco de dados | 93 | Windows 52%, Linux 52%, Azure 34%, DNS 32%, VMware 26%, DHCP 25% |
| DevSecOps | devsecops | 10 | CI/CD 9 de 10, SAST 6 de 10, IAM 5 de 10, Kubernetes 5 de 10, OWASP 5 de 10, Python 3 de 10 |

## Programação

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Backend | backend, back-end, desenvolvedor java, desenvolvedor python, .net | 129 | SQL 51%, Git 50%, Java 43%, CI/CD 40%, AWS 38%, Docker 34% |
| Frontend | frontend, front-end, react | 46 | React 93%, TypeScript 67%, Git 61%, CI/CD 50%, JavaScript 48%, CSS 24% |
| Fullstack | fullstack, full stack | 104 | Git 62%, React 56%, Java 47%, CI/CD 45%, TypeScript 45%, AWS 44% |
| Mobile | mobile, android, flutter, ios | 36 | Android 69%, iOS 53%, Git 50%, Kotlin 47%, CI/CD 33%, Swift 31% |
| SAP | abap, sap | 76 | SAP 100%, ABAP 34%, ITIL 11%, SQL 7%, Excel 4%, Power BI 3% |

## QA

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| Testes | qa, quality assurance, analista de testes | 56 | SQL 45%, Postman 43%, Java 39%, Jenkins 38%, CI/CD 34%, Git 34% |
| Automação | automação de testes, qa automation, sdet | 4 | Java 4 de 4, Selenium 4 de 4, Appium 4 de 4, Jira 3 de 4, Cucumber 3 de 4, BDD 3 de 4 |

## Segurança

| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |
| --- | --- | --- | --- |
| AppSec | appsec, segurança de aplicações, application security | 8 | OWASP 7 de 8, SAST 6 de 8, CI/CD 5 de 8, DAST 4 de 8, Python 4 de 8, JWT 3 de 8 |
| Blue Team | soc, blue team, resposta a incidentes, cyber security | 34 | SIEM 74%, SOC 74%, EDR 50%, NIST 35%, SOAR 32%, WAF 29% |
| Red Team | pentest, red team, segurança ofensiva | 11 | Pentest 7 de 11, OWASP 6 de 11, Python 4 de 11, Linux 2 de 11, API security 2 de 11, JWT 1 de 11 |
| GRC | grc, governança de segurança, privacidade | 22 | LGPD 68%, NIST 41%, COBIT 18%, ISO 22301 14%, Excel 14%, Power BI 9% |
| Identidade | iam, gestão de acessos, gestão de identidade | 9 | IAM 8 de 9, PAM 5 de 9, Entra ID 4 de 9, MFA 4 de 9, LGPD 3 de 9, Python 2 de 9 |
| DevSecOps | devsecops | 10 | CI/CD 9 de 10, SAST 6 de 10, IAM 5 de 10, Kubernetes 5 de 10, OWASP 5 de 10, Python 3 de 10 |
