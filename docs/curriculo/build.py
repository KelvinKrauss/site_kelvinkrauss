# Builds the résumé in Portuguese and English as HTML, then prints both to PDF with Edge,
# straight into images/ (curriculo.pdf and resume-en.pdf), the files the site links to.
# Usage: python docs/curriculo/build.py
# Text marks: **bold**, [text](link). Measurements copy the earlier Google-Docs-like PDF (Letter, Open Sans).
import os, re, html, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

SITE, GH, IN = 'https://kelvinkrauss.me/', 'https://github.com/KelvinKrauss', 'https://www.linkedin.com/in/kelvin-krauss/'

PT = dict(
  lang='pt-BR', file='curriculo', title='Kelvin Krauss - Currículo',
  place='Blumenau – Santa Catarina – Brasil', site_l='Site pessoal', mail_l='E-mail',
  summary='Estudante de Análise e Desenvolvimento de Sistemas no Instituto Federal de Santa Catarina e estagiário de desenvolvimento na Senior Sistemas, pelo programa GoDEV. Tenho interesse em IA, desenvolvimento web, back-end e AWS, ampliando minha base técnica por meio de projetos acadêmicos e profissionais e da participação em programas como o Entra21 e bootcamps. Com foco em Java, Spring Boot, Angular, SQL e Python, tenho explorado ferramentas de automação para resolver problemas de forma prática e ágil.',
  exp_h='EXPERIÊNCIA',
  exp=[
    ('Estagiário de Desenvolvimento (GoDEV)', 'Senior Sistemas', 'Novembro 2026 - Atualmente',
     'Estágio no **GoDEV**, o programa de formação de desenvolvedores da **Senior Sistemas**, com 6 horas diárias na sede em Blumenau. Trilha intensiva em **Java**, **Spring Boot** e **Angular**, com **testes unitários** (**JUnit** e **Mockito**), **versionamento** com **Git**, **CI/CD**, **documentação** e **boas práticas** de desenvolvimento, além do estudo de **IA aplicada ao desenvolvimento**: quais ferramentas usar e em que contexto. Introdução à plataforma **SeniorX**.'),
    ('Jovem Aprendiz: Auxiliar Administrativo e Contábil', 'Ociani Transportadora', 'Janeiro 2026 - Atualmente',
     'Primeiro emprego, pelo programa **Jovem Aprendiz** (**SEST SENAT** e **Ociani**), atuando entre a **TI** e a **contabilidade** de uma transportadora com mais de 45 anos de mercado. **Desenvolvimento e sistemas**: desenvolvi o **novo site institucional** (projeto abaixo); recuperei o **site legado** (de cerca de 2003), que saiu do ar após a migração de banco de dados do provedor de hospedagem, e o recoloquei no ar em 2 dias; implantei a integração do **e-Frotas (SERPRO)** com o **SSW**, que passou a importar automaticamente as multas da frota e substituiu a conferência manual quinzenal. **Suporte de TI**: manutenção de hardware e **suporte aos usuários**, com upgrades de memória, remoção de vírus e migração de arquivos para armazenamento em nuvem; unificação de contas de e-mail no Thunderbird, simplificando a rotina do comercial; configuração de equipamentos para apresentações da empresa. **Rotinas fiscais e contábeis**: conferência de notas de diesel e Arla 32 (titularidade da matriz, créditos de **PIS/Cofins** e **ICMS**); conciliação entre o **SimplISS** (NFS-e de Blumenau) e o SSW, apontando divergências à contabilidade; baixas no SSW e lançamentos diários dos abastecimentos pagos via Ticket e Alelo; registro de **CT-es** no SSW; monitoramento semanal do **Domicílio Eletrônico Trabalhista** e conferência de multas, com repasse ao RH; digitalização e organização de contratos de financiamento e do arquivo fiscal. Formação teórica no SEST SENAT em logística e administração.'),
    ('Projeto Profissional: Novo site institucional', 'Ociani Transportadora', None,
     'Desenvolvi e coloquei no ar o **novo site institucional** da empresa, substituindo o site antigo. **Cotação de frete**, **pedido de coleta**, **consulta de cotação** e **rastreamento de cargas** integrados ao sistema de gestão **SSW** (webservices SOAP); **Área do Cliente**, mapa de cobertura animado e **CMS headless** (**Sanity**), para o comercial publicar notícias e vagas sem depender de TI. Feito com **Astro** e **TypeScript** e hospedado na **Cloudflare**, eliminando o custo mensal de hospedagem, com migração do DNS sem interromper o e-mail da empresa e redirecionamento dos endereços antigos para preservar o Google. Integrações com o SSW testadas fora do horário comercial, sem impactar a operação, e código versionado em **Git**. ([https://www.ociani.com.br/](https://www.ociani.com.br/))'),
    ('Projeto Acadêmico: Aplicativo de Controle de Transações Financeiras (POO em Java)', 'NTT DATA BootCamp', None,
     'Desenvolvimento de um sistema completo de **emulação bancária**, com funcionalidades como **criação de contas, investimentos, depósitos, saques, transferências, histórico de movimentações e carteira de investimentos**, desenvolvido em **Java**, utilizando princípios de **Programação Orientada a Objetos**, como **classes, métodos, encapsulamento** e **controle de fluxo**. Implementação de **estruturas de dados** personalizadas para gerenciamento de contas, investimentos e movimentações financeiras. Criação de uma interface via console para simular operações bancárias. Registro de data e hora em todas as operações, criando um **histórico rastreável** de cada conta.'),
    ('Projeto Pessoal: Site pessoal e portfólio', 'Desenvolvimento independente', None,
     'Site criado com **HTML**, **CSS** e **JavaScript**, hospedado na **Vercel**. Inclui links para meus repositórios e um assistente de IA que responde perguntas sobre a minha experiência. ([https://kelvinkrauss.me/](https://kelvinkrauss.me/))'),
  ],
  edu_h='FORMAÇÃO ACADÊMICA',
  edu=[
    ('Graduação - Análise e Desenvolvimento de Sistemas,', 'IFSC - Em Andamento', 'Julho 2026 - Previsão de término 31/12/2028'),
    ('Bacharelado - Ciência da Computação,', 'IFC - Transferência Externa', 'Janeiro 2025 - Transferência 30/06/2026'),
    ('Ensino Médio,', 'Alfa Castelo Blumenau - Completo', 'Janeiro 2022 - Dezembro 2024'),
  ],
  more_h='FORMAÇÃO COMPLEMENTAR', cert_l='ID da certificação',
  more=[
    ('SEST SENAT - Formação teórica em Logística e Administração (Jovem Aprendiz)', '', '2026', None),
    ('Bootcamp NTT DATA - Java e IA para Iniciantes', '48h', '2025', ('JMQY7H3V', 'https://hermes.dio.me/certificates/JMQY7H3V.pdf')),
    ('Programa Entra21 - Desenvolvedor Web - Back End (Java)', '220h', '2024', None),
    ('Fundação Bradesco - Fundamentos de Lógica de Programação', '15h', '2023', ('EB616ABF-EC1E-43B8-B4C1-300E111ED5BF', None)),
  ],
  tech_h='Tech Skills',
  tech=['IA', 'Java', 'SQL', 'CSS', 'AWS', 'JavaScript', 'Maven', 'HTML', 'GitHub', 'Python', 'Spring Boot', 'Postman',
        'TypeScript', 'Astro', 'Cloudflare', 'DNS', 'Angular', 'JUnit', 'Mockito', 'Git', 'CI/CD', 'SOAP', 'Sanity'],
  soft_h='Soft Skills',
  soft=['Comunicação', 'Dedicação', 'Organização', 'Flexibilidade', 'Trabalho em Equipe', 'Curiosidade', 'Inovação', 'Empatia'],
  lang_h='IDIOMAS', langs=['Português - Nativo', 'Inglês - Avançado'],
)

EN = dict(
  lang='en', file='resume-en', title='Kelvin Krauss - Resume',
  place='Blumenau – Santa Catarina – Brazil', site_l='Website', mail_l='Email',
  summary='Systems Analysis and Development student at the Federal Institute of Santa Catarina (IFSC) and software development intern at Senior Sistemas, in the GoDEV program. I am interested in AI, web development, back-end and AWS, and I have been building my technical foundation through academic and professional projects and programs such as Entra21 and bootcamps. With a focus on Java, Spring Boot, Angular, SQL and Python, I have been exploring automation tools to solve problems in a practical and agile way.',
  exp_h='EXPERIENCE',
  exp=[
    ('Software Development Intern (GoDEV)', 'Senior Sistemas', 'November 2026 - Present',
     'Internship in **GoDEV**, the developer training program of **Senior Sistemas**, a Brazilian business software company, 6 hours a day at the head office in Blumenau. Intensive track in **Java**, **Spring Boot** and **Angular**, with **unit testing** (**JUnit** and **Mockito**), **version control** with **Git**, **CI/CD**, **documentation** and development **best practices**, plus the study of **AI applied to software development**: which tools to use and in what context. Introduction to the **SeniorX** platform.'),
    ('Apprentice: Administrative and Accounting Assistant', 'Ociani Transportadora', 'January 2026 - Present',
     'First job, through the **Young Apprentice** program (**SEST SENAT** and **Ociani**), working between **IT** and **accounting** at a trucking company with more than 45 years in business. **Development and systems**: built the **new corporate website** (project below); recovered the **legacy website** (from around 2003), which went offline after the hosting provider migrated its databases, and brought it back online in 2 days; set up the integration between **e-Frotas (SERPRO)** and **SSW**, which now imports the fleet\'s traffic fines automatically and replaced a manual check every two weeks. **IT support**: hardware maintenance and **user support**, including memory upgrades, virus removal and moving files to cloud storage; merged email accounts in Thunderbird, simplifying the sales team\'s routine; set up equipment for company presentations. **Tax and accounting routines**: checking diesel and Arla 32 invoices (head office ownership, **PIS/Cofins** and **ICMS** credits); reconciling **SimplISS** (Blumenau\'s service invoices) with SSW and reporting differences to accounting; daily SSW entries for fuel paid with Ticket and Alelo cards; registering **CT-e** freight documents in SSW; weekly monitoring of the **Electronic Labor Mailbox** (DET) and checking traffic fines, passing them to HR; scanning and organizing financing contracts and the tax archive. Theory classes at SEST SENAT in logistics and administration.'),
    ('Professional Project: New corporate website', 'Ociani Transportadora', None,
     'I built and launched the company\'s **new corporate website**, replacing the old one. **Freight quotes**, **pickup requests**, **quote lookup** and **shipment tracking** integrated with the **SSW** management system (SOAP web services); **Customer Area**, an animated coverage map and a **headless CMS** (**Sanity**), so the sales team can publish news and job openings without IT. Built with **Astro** and **TypeScript** and hosted on **Cloudflare**, which removed the monthly hosting cost, with a DNS migration that kept the company\'s email running and redirects from the old addresses to preserve Google rankings. SSW integrations tested outside business hours without affecting operations, with the code under version control in **Git**. ([https://www.ociani.com.br/](https://www.ociani.com.br/))'),
    ('Academic Project: Financial Transactions Control App (OOP in Java)', 'NTT DATA Bootcamp', None,
     'Development of a complete **banking simulation system**, with features such as **account creation, investments, deposits, withdrawals, transfers, transaction history and investment portfolio**, built in **Java** using **Object-Oriented Programming** principles such as **classes, methods, encapsulation** and **control flow**. Implementation of custom **data structures** to manage accounts, investments and financial transactions. Creation of a console interface to simulate banking operations. Date and time recorded for every operation, creating a **traceable history** for each account.'),
    ('Personal Project: Personal website and portfolio', 'Independent development', None,
     'Website built with **HTML**, **CSS** and **JavaScript**, hosted on **Vercel**. Includes links to my repositories and an AI assistant that answers questions about my experience. ([https://kelvinkrauss.me/](https://kelvinkrauss.me/))'),
  ],
  edu_h='EDUCATION',
  edu=[
    ('Undergraduate Degree - Systems Analysis and Development,', 'IFSC - In Progress', 'July 2026 - Expected graduation: December 2028'),
    ("Bachelor's Degree - Computer Science,", 'IFC - External Transfer', 'January 2025 - Transferred in June 2026'),
    ('High School,', 'Alfa Castelo Blumenau - Completed', 'January 2022 - December 2024'),
  ],
  more_h='ADDITIONAL TRAINING', cert_l='Certificate ID',
  more=[
    ('SEST SENAT - Logistics and Administration theory classes (Young Apprentice)', '', '2026', None),
    ('NTT DATA Bootcamp - Java and AI for Beginners', '48h', '2025', ('JMQY7H3V', 'https://hermes.dio.me/certificates/JMQY7H3V.pdf')),
    ('Entra21 Program - Web Developer - Back End (Java)', '220h', '2024', None),
    ('Fundação Bradesco - Programming Logic Fundamentals', '15h', '2023', ('EB616ABF-EC1E-43B8-B4C1-300E111ED5BF', None)),
  ],
  tech_h='Tech Skills',
  tech=['AI', 'Java', 'SQL', 'CSS', 'AWS', 'JavaScript', 'Maven', 'HTML', 'GitHub', 'Python', 'Spring Boot', 'Postman',
        'TypeScript', 'Astro', 'Cloudflare', 'DNS', 'Angular', 'JUnit', 'Mockito', 'Git', 'CI/CD', 'SOAP', 'Sanity'],
  soft_h='Soft Skills',
  soft=['Communication', 'Dedication', 'Organization', 'Flexibility', 'Teamwork', 'Curiosity', 'Innovation', 'Empathy'],
  lang_h='LANGUAGES', langs=['Portuguese - Native', 'English - Advanced'],
)

def rich(s):
  s = html.escape(s, quote=False)
  s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
  return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)

def grid(items):
  return '<ul class="grid">' + ''.join(f'<li>{html.escape(i)}</li>' for i in items) + '</ul>'

def page(d):
  exp = ''.join(f'''
  <div class="entry">
    <h3>{html.escape(t)} <i>- {html.escape(c)}</i></h3>{f'<p class="when">{html.escape(w)}</p>' if w else ''}
    <p class="body">{rich(b)}</p>
  </div>''' for t, c, w, b in d['exp'])
  edu = ''.join(f'''
  <div class="entry"><h3>{html.escape(t)} <i>{html.escape(c)}</i></h3><p class="when">{html.escape(w)}</p></div>''' for t, c, w in d['edu'])
  def course(t, h, y, cert):
    hours = f'<i>{h} - {y}</i>' if h else f'<i>{y}</i>'
    if cert:
      cid = f'<a href="{cert[1]}">{cert[0]}</a>' if cert[1] else cert[0]
      cert = f'<br><span class="cert">{d["cert_l"]}: {cid}</span>'
    return f'<li><b>{html.escape(t)}</b> {hours}{cert or ""}</li>'
  more = '<ul class="courses">' + ''.join(course(*m) for m in d['more']) + '</ul>'
  return f'''<!DOCTYPE html>
<html lang="{d['lang']}">
<head>
<meta charset="utf-8">
<title>{d['title']}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:ital,wght@0,400;0,500;0,700;1,400;1,500&display=swap">
<style>
@page {{ size: letter; margin: 36pt 53pt 40pt 61.5pt; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; font: 10.2pt/14.2pt "Open Sans", sans-serif; color: #3c3c3c; }}
a {{ color: #1155cc; }}
b {{ color: #444; font-weight: 700; }}
.head {{ display: flex; align-items: center; padding: 3pt 0 12pt; border-bottom: .75pt solid #888; }}
.head h1 {{ flex: 0 0 221pt; margin: 0; padding-left: 24pt; font: 400 23pt/1.2 "Open Sans", sans-serif; color: #111; }}
.head p {{ margin: 0; font-size: 11.2pt; line-height: 15.1pt; color: #111; }}
.head .gh, .head .mail {{ font-style: italic; }}
.summary {{ margin: 0; padding: 12.5pt 4pt 15.5pt; border-bottom: .75pt solid #888; color: #555; text-align: justify; }}
h2 {{ margin: 18pt 0 11.5pt; font: 700 12.5pt/1.2 "Open Sans", sans-serif; color: #111; break-after: avoid; }}
h2.sub {{ margin: 18pt 0 10pt 12pt; }}
.entry {{ margin: 0 0 11.5pt; orphans: 3; widows: 3; }}
h3, .when, h2.sub {{ break-after: avoid; }}
.grid, .courses li {{ break-inside: avoid; }}
h3 {{ margin: 0; font: 500 12.8pt/17.4pt "Open Sans", sans-serif; color: #2a7bd0; }}
h3 i {{ font-style: italic; }}
.when {{ margin: 3pt 0 0; font-size: 10.4pt; line-height: 13pt; color: #555; }}
.body {{ margin: 6.5pt 0 0; }}
.courses {{ margin: 0; padding-left: 42pt; list-style: none; }}
.courses li {{ position: relative; margin: 0 0 13pt; color: #2a7bd0; }}
.courses li::before {{ content: "●"; position: absolute; left: -22pt; top: 0; font: 9pt Calibri, sans-serif; color: #111; }}
.courses b {{ color: #2a7bd0; }}
.courses i {{ color: #111; font-size: 9.4pt; }}
.cert {{ display: inline-block; margin-top: 5pt; color: #444; }}
.grid {{ display: grid; grid-template-columns: 167.4pt 110.6pt 101.9pt auto; row-gap: 12.9pt; margin: 0; padding: 0 0 0 52pt; list-style: none; color: #2a7bd0; }}
.grid li {{ position: relative; }}
.grid li::before {{ content: "●"; position: absolute; left: -22pt; top: -.5pt; font: 9pt Calibri, sans-serif; color: #2a7bd0; }}
</style>
</head>
<body>
<header class="head">
  <h1>Kelvin Krauss</h1>
  <div>
    <p>{d['place']}</p>
    <p>{d['site_l']}: <a href="{SITE}">{SITE}</a></p>
    <p>GitHub: <a class="gh" href="{GH}">github.com/KelvinKrauss</a></p>
    <p>{d['mail_l']}: <span class="mail">kelvin.krauss.br@gmail.com</span></p>
    <p>LinkedIn: <a href="{IN}">linkedin.com/in/kelvin-krauss</a></p>
  </div>
</header>
<p class="summary">{rich(d['summary'])}</p>
<h2>{d['exp_h']}</h2>{exp}
<h2>{d['edu_h']}</h2>{edu}
<h2>{d['more_h']}</h2>
{more}
<h2 class="sub">{d['tech_h']}</h2>
{grid(d['tech'])}
<h2 class="sub">{d['soft_h']}</h2>
{grid(d['soft'])}
<h2 class="sub">{d['lang_h']}</h2>
{grid(d['langs'])}
</body>
</html>
'''

for d in (PT, EN):
  src = HERE / f"{d['file']}.html"
  src.write_text(page(d), encoding='utf-8')
  out = ROOT / 'images' / f"{d['file']}.pdf"
  subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
                  f'--print-to-pdf={out}', src.as_uri()], check=True, capture_output=True)
  print('ok', out.name, out.stat().st_size)
