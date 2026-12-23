#!/usr/bin/env python3
"""Gera o mini site do guia a partir dos capítulos em site/fonte/.

Sem dependências externas: usa só a biblioteca padrão do Python.
Uso, na raiz do repositório: python3 site/gerar_site.py
A saída vai para docs/, que é a pasta publicada no GitHub Pages.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONTE = ROOT / "fonte"
SAIDA = ROOT.parent / "docs"
REPO = "https://github.com/isaacmendonca31-sudo/django-ifgoiano-guia-concursados"
CURSO = "https://mooc.ifgoiano.edu.br/enrol/index.php?id=394"
ASSET_VERSION = "dev"

CHAPTERS = [
    {
        "file": "01-comecando.md", "slug": "comecando", "number": "01",
        "title": "Antes de começar", "short": "Antes de começar",
        "kicker": "Antes da primeira aula",
        "summary": "Para quem é o guia, o que você vai construir, como estudar junto dos vídeos e os conceitos que voltam o curso inteiro.",
        "scope": "Público · método · conceitos", "offset": 0,
    },
    {
        "file": "02-ambiente.md", "slug": "ambiente", "number": "02",
        "title": "Preparar o computador", "short": "Preparar o computador",
        "kicker": "Prepare uma vez, use sempre",
        "summary": "Python, VS Code, .venv, dependências, Git, SQLite e o caminho opcional com PostgreSQL — sem instalar as versões antigas do material.",
        "scope": "Instalação · .venv · banco", "offset": 0,
    },
    {
        "file": "03-modulos-1-a-3.md", "slug": "modulos-1-a-3", "number": "03",
        "title": "Primeira página e a base do sistema", "short": "Primeira página",
        "kicker": "Projeto, rotas, views e templates",
        "summary": "O mapa do projeto final e os primeiros passos: subir o servidor, criar o app edu e trocar a tela padrão por páginas suas com estilo.",
        "scope": "Arquitetura · MVT · estáticos", "offset": 0,
    },
    {
        "file": "04-modulo-4-partes-1-a-3.md", "slug": "modulo-4-partes-1-a-3", "number": "04",
        "title": "Templates melhores e Admin", "short": "Templates e Admin",
        "kicker": "Templates melhores e Admin",
        "summary": "Herança e partials sem repetir cabeçalho, dados aparecendo na tela, página de detalhe e um Admin configurado para trabalhar de verdade.",
        "scope": "Partials · dados · Admin", "offset": -1,
    },
    {
        "file": "05-modulo-4-partes-4-a-7.md", "slug": "modulo-4-partes-4-a-7", "number": "05",
        "title": "Modelos, cadastro e login", "short": "Modelos e login",
        "kicker": "Modelos, cursos e formulários",
        "summary": "Aluno ligado ao usuário, modelo Curso com upload, telas de cadastro e login e a diferença prática entre GET, POST e CSRF.",
        "scope": "Relacionamentos · mídia · CSRF", "offset": -1,
    },
    {
        "file": "06-modulo-4-partes-8-a-11.md", "slug": "modulo-4-partes-8-a-11", "number": "06",
        "title": "Fechar o ciclo: entrar, matricular e cadastrar", "short": "Fechar o ciclo",
        "kicker": "O sistema fecha o ciclo",
        "summary": "Autenticação, dashboard, matrícula, busca, mensagens, paginação e o cadastro completo com Forms e ModelForms validados.",
        "scope": "Login · matrícula · validação", "offset": -1,
    },
    {
        "file": "07-avaliacao-e-suap.md", "slug": "avaliacao-e-suap", "number": "07",
        "title": "Vale a pena? Avaliação e SUAP", "short": "Avaliação e SUAP",
        "kicker": "Vale a pena? Para quem?",
        "summary": "Notas por módulo com o porquê de cada uma, pontos fortes, limitações, veredito e o que o curso realmente ajuda a entender do SUAP.",
        "scope": "Notas · veredito · próximos estudos", "offset": 0,
    },
    {
        "file": "08-adaptacoes-e-erros.md", "slug": "adaptacoes-e-erros", "number": "08",
        "title": "Erros rápidos e adaptações", "short": "Erros rápidos",
        "kicker": "Consulta rápida",
        "summary": "Tudo que foi corrigido em relação ao material original e uma tabela de sintomas para destravar sem reler o guia inteiro.",
        "scope": "Correções · sintomas · soluções", "offset": 0,
    },
]

CHAPTER_META = [
    ("Orientação", "Leitura + método", "Entender o caminho antes de abrir o editor"),
    ("Preparação", "Instalação guiada", "Deixar Windows, VS Code e .venv prontos"),
    ("Módulos 1–3", "Aula + prática", "Subir o projeto e criar as primeiras páginas"),
    ("Módulo 4 · 4.1–4.3", "Aula + prática", "Organizar templates e trabalhar no Admin"),
    ("Módulo 4 · 4.4–4.7", "Aula + prática", "Modelar dados, cursos e formulários"),
    ("Módulo 4 · 4.8–4.11", "Projeto guiado", "Fechar autenticação, matrícula e cadastro"),
    ("Avaliação", "Análise + decisão", "Entender notas, limites e ponte com o SUAP"),
    ("Consulta", "Referência rápida", "Corrigir adaptações e destravar erros"),
]
for _ch, (_module, _activity, _objective) in zip(CHAPTERS, CHAPTER_META):
    _ch.update(module=_module, activity=_activity, objective=_objective)

ADAPTATIONS = {
    "comecando": [("Material antigo como referência única", "Mapa do que será traduzido para o ambiente atual"), ("Conceitos soltos", "Objetivo, método e marcos de leitura")],
    "ambiente": [("Ubuntu + PyCharm", "Windows 11 + VS Code"), ("Django 3.2 / Python antigo", "Django 5.2 LTS / Python atual"), ("PostgreSQL como ponto de partida", "SQLite primeiro; PostgreSQL opcional")],
    "modulos-1-a-3": [("Ubuntu/PyCharm no vídeo", "PowerShell e VS Code aqui"), ("Django 3.2", "Django 5.2: path(), render() e estáticos atuais")],
    "modulo-4-partes-1-a-3": [("Link digitado na mão", "{% url %} com nome de rota"), ("Admin só para cadastrar", "Admin com colunas, busca e filtro")],
    "modulo-4-partes-4-a-7": [("psycopg2 e caminhos antigos", "psycopg atual e media/ separado de static/"), ("Login sem proteção clara", "POST + {% csrf_token %}, sem senha na URL")],
    "modulo-4-partes-8-a-11": [("Logout/exclusão por GET", "POST com confirmação"), ("Cadastro que salva pela metade", "Validação + usuário e aluno juntos")],
    "avaliacao-e-suap": [("Impressão geral do curso", "Notas por critério e limites claros"), ("SUAP como caixa-preta", "Ponte conceitual sem inventar versão interna")],
    "adaptacoes-e-erros": [("Correções espalhadas", "Tabela única de adaptações e sintomas"), ("Erro sem contexto", "Sintoma → causa provável → correção")],
}

# Missões práticas: o guia não vira curso novo nem executa Django no navegador.
# Fluxo do Isaac: vídeo do IF Goiano -> material -> guia -> programar no VS Code.
MISSIONS = {
    "comecando": {
        "goal": "Montar seu mapa de estudo antes de programar",
        "gate": "Ficou claro?",
        "checks": [
            "Confirmei os pré-requisitos: Python e HTML básicos e acesso ao curso",
            "Localizei vídeo, material, etapas/ e projeto-final/",
            "Escrevi nas anotações o caminho rota → view → model/banco → template → navegador",
            "Sei que dados de teste são fictícios e que o código real fica no VS Code",
        ],
        "expected": "Você sabe onde assistir, onde conferir a adaptação, onde comparar código e onde programar.",
        "command": None,
        "links": [("Curso oficial", CURSO), ("Código por etapa", f"{REPO}/tree/main/etapas"), ("Projeto final", f"{REPO}/tree/main/projeto-final")],
        "lab": "flow",
        "expected_code": "# Mapa conferido:\n# vídeo do IF Goiano → material → guia adaptado → seu projeto no VS Code",        "symptoms": ["Não acho o material: volte ao painel do curso oficial e procure a disciplina/módulo atual.", "Não sei onde comparar: etapas/ mostra a fase; projeto-final/ mostra o sistema completo."],
    },
    "ambiente": {
        "goal": "Deixar o ambiente pronto e provar as versões",
        "gate": "Seu ambiente respondeu?",
        "checks": [
            "python --version responde 3.12.x ou 3.13.x",
            "Terminal mostra (.venv) e o VS Code usa o interpretador da .venv",
            "python -m django --version responde 5.2.x",
            ".gitignore existe com ponto e traz .venv/ na primeira linha",
        ],
        "expected": "Versões certas dentro da .venv, antes de criar o projeto no próximo capítulo.",
        "command": ".venv\\Scripts\\Activate.ps1\npython --version\npython -m django --version",        "links": [("Código por etapa", f"{REPO}/tree/main/etapas"), ("Projeto final", f"{REPO}/tree/main/projeto-final")],
        "lab": "command",
        "expected_code": "(.venv) PS ...\\curso-django> python -m django --version\n5.2.x",        "symptoms": ["ExecutionPolicy: libere scripts para o usuário atual e ative a .venv de novo.", "Django não encontrado: confira (.venv) e instale pelo requirements.txt.", "python abre a Microsoft Store: Python não está no PATH ou foi instalado pela loja."],
    },
    "modulos-1-a-3": {
        "goal": "Fazer a primeira página responder por rota, view e template",
        "gate": "Seu código funcionou?",
        "checks": [
            "[M1] manage.py está na raiz, migrate rodou e o foguete abre em http://127.0.0.1:8000/",
            "[M1] LANGUAGE_CODE e TIME_ZONE estão em pt-br e America/Sao_Paulo",
            "[M2] A rota '' chama views.home e a tela troca o foguete pela página do app edu",
            "[M3] A view renderiza edu/home.html, sem HTML solto em HttpResponse",
            "[M3] O log do runserver mostra GET /static/... 200 e nenhum 404 de estático",
        ],
        "expected": "Página própria abre na raiz, com template e estático servidos pelo Django.",
        "command": "python manage.py migrate\npython manage.py runserver",        "links": [("Etapa módulo 1", f"{REPO}/tree/main/etapas/modulo-01"), ("Etapa módulo 2", f"{REPO}/tree/main/etapas/modulo-02"), ("Etapa módulo 3", f"{REPO}/tree/main/etapas/modulo-03")],
        "lab": "route",
        "expected_code": "path('', views.home, name='home')\nreturn render(request, 'edu/home.html')",        "symptoms": ["404 na raiz: confira path('', include('edu.urls')) no urls.py do projeto.", "TemplateDoesNotExist: confira templates/edu/home.html e o caminho do render().", "CSS 404: confira {% load static %} no topo e o caminho em {% static %}."],
    },
    "modulo-4-partes-1-a-3": {
        "goal": "Organizar templates e enxergar dados reais no Admin e na tela",
        "gate": "Seu código funcionou?",
        "checks": [
            "[4.1] Base e partials evitam repetir cabeçalho/rodapé e o contexto aparece na home",
            "[4.1] Links internos usam {% url %} com nome de rota",
            "[4.2] createsuperuser feito e registro cadastrado pelo Admin sem virar Matricula object (1)",
            "[4.2] Registro aparece na lista e abre na página de detalhe",
            "[4.3] Admin mostra colunas nomeadas, busca por nome/matrícula e filtra por curso",
        ],
        "expected": "Template limpo, Admin de trabalho e dado aparecendo fora do Admin.",
        "command": "python manage.py runserver",        "links": [("Etapa 4.1", f"{REPO}/tree/main/etapas/modulo-04-01"), ("Etapa 4.2", f"{REPO}/tree/main/etapas/modulo-04-02"), ("Etapa 4.3", f"{REPO}/tree/main/etapas/modulo-04-03")],
        "lab": "template",
        "expected_code": "{% url 'matricula_detalhe' matricula.id %}\nclass AdminMatriculas(admin.ModelAdmin):\n    list_display = ('id', 'nome_aluno', 'curso')\n    search_fields = ('nome_aluno', 'matricula')",        "symptoms": ["NoReverseMatch: confira name= da rota e os parâmetros do {% url %}.", "Admin vazio: confira admin.site.register e se o app está em INSTALLED_APPS.", "Matricula object (1): falta __str__ no model."],
    },
    "modulo-4-partes-4-a-7": {
        "goal": "Modelar aluno/curso e enviar formulário sem cair no CSRF",
        "gate": "Seu código funcionou?",
        "checks": [
            "[4.4] Aluno está ligado ao User por OneToOne e Matricula aponta para Aluno; migração aplicada",
            "[4.5] Curso virou modelo próprio e a home lista só cursos ativos em ordem de código",
            "[4.5] Foto/PPC enviados ficam em media/ e a foto aparece na tela",
            "[4.6] /comum/cadastro/, /comum/login/ e /comum/dashboard/ abrem pelo menu",
            "[4.7] Enviar o login por POST redireciona para a home, sem 403 e sem senha na URL/terminal",
        ],
        "expected": "Dados relacionados, mídia separada de estáticos e POST protegido aceito.",
        "command": "python manage.py check\npython manage.py runserver",        "links": [("Etapa 4.4", f"{REPO}/tree/main/etapas/modulo-04-04"), ("Etapa 4.5", f"{REPO}/tree/main/etapas/modulo-04-05"), ("Etapa 4.6", f"{REPO}/tree/main/etapas/modulo-04-06"), ("Etapa 4.7", f"{REPO}/tree/main/etapas/modulo-04-07")],
        "lab": "csrf",
        "expected_code": "<form method=\"post\">\n  {% csrf_token %}\n  ...\n</form>\n# enviar login -> redireciona para a home, sem senha na URL",        "symptoms": ["403 Forbidden: token CSRF precisa estar dentro do <form method=\"post\">.", "Foto não aparece: confira MEDIA_ROOT, MEDIA_URL, static() em desenvolvimento e foto.url.", "Migração pede padrão estranho: confira FK nova e registros de teste antes de responder."],
    },
    "modulo-4-partes-8-a-11": {
        "goal": "Fechar o ciclo: entrar, matricular, buscar e cadastrar com validação",
        "gate": "Seu código funcionou?",
        "checks": [
            "[4.8] Login errado mostra mensagem genérica; login certo cai na dashboard e o menu muda",
            "[4.8] Deslogado, /comum/dashboard/ redireciona para o login; logout é POST",
            "[4.8] Matricular duas vezes não duplica nem dá 500; desmatricular confirma e usa POST",
            "[4.9] Busca filtra pelo termo na URL e a home pagina de 3 em 3 sem repetir item",
            "[4.10–4.11] Cadastro inválido mostra erro no campo; válido cria usuário + aluno e esse login entra",
        ],
        "expected": "Fluxo completo no VS Code: autenticação, matrícula, busca, mensagens, paginação e cadastro validado.",
        "command": "python manage.py makemigrations\npython manage.py migrate\npython manage.py runserver",        "links": [("Etapa 4.8", f"{REPO}/tree/main/etapas/modulo-04-08"), ("Etapa 4.9", f"{REPO}/tree/main/etapas/modulo-04-09"), ("Etapa 4.10", f"{REPO}/tree/main/etapas/modulo-04-10"), ("Etapa 4.11", f"{REPO}/tree/main/etapas/modulo-04-11"), ("Projeto final", f"{REPO}/tree/main/projeto-final")],
        "lab": "enroll",
        "expected_code": "# prova manual:\n# login errado -> mensagem genérica\n# login certo -> dashboard\n# matrícula repetida -> não duplica\n# cadastro válido -> novo login entra",        "symptoms": ["Login sempre falha: confira authenticate/login e se o usuário foi criado com senha com hash.", "Matrícula duplicada: confira UniqueConstraint/get_or_create e migração aplicada.", "Cadastro salva pela metade: usuário e aluno precisam nascer juntos, com validação antes."],
    },
    "avaliacao-e-suap": {
        "goal": "Decidir com critério o que o curso entrega para o SUAP",
        "gate": "Ficou claro?",
        "checks": [
            "Sei dizer os 5 critérios da régua e onde o curso perde pontos",
            "Nas anotações, registrei para qual perfil ele serve e qual ressalva mais pesa para mim",
            "Sei uma coisa que o curso não cobre para o SUAP, como testes, produção ou arquitetura interna",
            "Anotei meu próximo estudo a partir da seção de estudos seguintes",
        ],
        "expected": "Decisão sua, com critério: para quem serve, quais ressalvas e qual próximo passo.",
        "command": None,
        "links": [("Projeto final", f"{REPO}/tree/main/projeto-final"), ("Repositório", REPO)],
        "lab": "decision",
        "expected_code": "# Minha decisão:\n# serve para: ...\n# maior ressalva: ...\n# próximo estudo: ...",        "symptoms": ["Confundiu nota com gosto pessoal: volte à régua e ao porquê de cada nota.", "SUAP virou promessa: o curso dá base Django; versão e regras internas não são públicas aqui."],
    },
    "adaptacoes-e-erros": {
        "goal": "Destravar pelo sintoma, sem reler o guia inteiro",
        "gate": "Resolveu ou achou o próximo passo?",
        "checks": [
            "Achei na tabela o sintoma exato, ou um parecido, e sei a causa provável",
            "Sei em qual parte do guia está o passo completo da correção",
            "Se eu tinha o erro, apliquei a correção no VS Code",
            "Se eu tinha o erro, a tela voltou a funcionar, não só o check passou",
        ],
        "expected": "Erro resolvido na tela ou próximo passo claro, sem chute.",
        "command": None,
        "links": [("Código por etapa", f"{REPO}/tree/main/etapas"), ("Projeto final", f"{REPO}/tree/main/projeto-final")],
        "lab": "error",
        "expected_code": "# sintoma -> causa provável -> correção -> tela funcionando\n# manage.py check sozinho não prova a tela",        "symptoms": ["Check passa e a tela quebra: procure pelo sintoma exato, não pelo comando.", "Erro voltou depois da correção: compare com a etapa correspondente e confira se salvou o arquivo certo."],
    },
}


def lab_html(kind: str, slug: str) -> str:
    """Laboratório rápido e honesto: simulação local, sem Django/servidor/banco."""
    labs = {
        "flow": ("Monte o fluxo", "Escolha a ordem que o guia propõe e veja se o caminho fecha.", """
          <label>Primeiro passo <select data-lab-field="a"><option value="">Escolha…</option><option>VS Code</option><option>Vídeo do IF Goiano</option><option>Guia</option><option>Material</option></select></label>
          <label>Depois <select data-lab-field="b"><option value="">Escolha…</option><option>VS Code</option><option>Vídeo do IF Goiano</option><option>Guia</option><option>Material</option></select></label>
          <label>Em seguida <select data-lab-field="c"><option value="">Escolha…</option><option>VS Code</option><option>Vídeo do IF Goiano</option><option>Guia</option><option>Material</option></select></label>
          <label>Por fim <select data-lab-field="d"><option value="">Escolha…</option><option>VS Code</option><option>Vídeo do IF Goiano</option><option>Guia</option><option>Material</option></select></label>"""),
        "command": ("Qual comando prova o ambiente?", "Escolha o comando e veja o que ele deveria mostrar no terminal do VS Code.", """
          <label>Comando <select data-lab-field="command"><option value="check">python manage.py check</option><option value="run">python manage.py runserver</option><option value="migrate">python manage.py migrate</option><option value="pip">pip install django</option></select></label>"""),
        "route": ("Simulador de rota", "Digite um caminho e veja qual view responderia neste mapa simplificado.", """
          <label>Caminho <input data-lab-field="path" type="text" value="/cursos/3/" autocomplete="off" spellcheck="false"></label>
          <p class="lab-hint">Teste também <code>/</code>, <code>/buscar/</code>, <code>/admin/</code> e um endereço inventado.</p>"""),
        "template": ("Variável e filtro de template", "Treine a leitura de <code>{{ nome|filtro }}</code> sem rodar o Django.", """
          <label>Valor de <code>nome</code> <input data-lab-field="name" type="text" value="isaac mendonça" autocomplete="off"></label>
          <label>Filtro <select data-lab-field="filter"><option value="title">title</option><option value="upper">upper</option><option value="lower">lower</option><option value="length">length</option><option value="default">default:\"aluno\"</option></select></label>"""),
        "csrf": ("GET, POST e CSRF", "Simule o envio do formulário e veja quando o Django barraria com 403.", """
          <label>Método <select data-lab-field="method"><option>POST</option><option>GET</option></select></label>
          <label class="lab-check"><input data-lab-field="csrf" type="checkbox" checked> Formulário tem {% csrf_token %}</label>
          <label class="lab-check"><input data-lab-field="password" type="checkbox"> Tem campo de senha</label>"""),
        "enroll": ("Estado da matrícula", "Mexa nos interruptores e veja qual botão/mensagem faria sentido na tela.", """
          <label class="lab-check"><input data-lab-field="logged" type="checkbox" checked> Usuário logado</label>
          <label class="lab-check"><input data-lab-field="active" type="checkbox" checked> Curso ativo</label>
          <label class="lab-check"><input data-lab-field="enrolled" type="checkbox"> Já matriculado</label>"""),
        "decision": ("Para qual objetivo?", "Escolha o objetivo e veja a leitura recomendada do veredito.", """
          <label>Objetivo <select data-lab-field="goal"><option value="ambientacao">Ambientação em Django</option><option value="suap">Entender o SUAP</option><option value="producao">Manter sistema em produção</option><option value="certificado">Certificado rápido</option></select></label>"""),
        "error": ("Busca pelo sintoma", "Escolha o erro e veja causa provável e primeiro passo.", """
          <label>Erro <select data-lab-field="error"><option>NoReverseMatch</option><option>TemplateDoesNotExist</option><option>403 Forbidden</option><option>ExecutionPolicy</option><option>ModuleNotFoundError</option></select></label>"""),
    }
    title, intro, controls = labs[kind]
    return f"""
      <section class="lab-card" data-lab="{kind}" aria-labelledby="lab-{slug}">
        <div class="lab-head">
          <div><p class="eyebrow">Laboratório rápido · simulação</p><h3 id="lab-{slug}">{title}</h3><p>{intro}</p></div>
          <span class="lab-badge">Não roda Django</span>
        </div>
        <div class="lab-grid">
          <div class="lab-controls">{controls}</div>
          <output class="lab-output" data-lab-output></output>
        </div>
        <p class="lab-limit">Treino rápido no navegador. O projeto real, com servidor, banco e arquivos, roda no seu <strong>VS Code</strong>.</p>
      </section>"""


def mission_html(ch: dict) -> str:
    mission = MISSIONS[ch["slug"]]
    checks = "".join(
        f'<li><label><input type="checkbox" data-mission-check="{ch["slug"]}" data-mission-index="{i}"> <span>{html.escape(item)}</span></label></li>'
        for i, item in enumerate(mission["checks"])
    )
    links = "".join(
        f'<a class="btn btn-ghost btn-small" href="{url}" target="_blank" rel="noopener noreferrer">{html.escape(label)} {ICONS["external"]}<span class="sr-only"> (abre em nova aba)</span></a>'
        for label, url in mission["links"]
    )
    command = ""
    if mission.get("command"):
        command = f"""
        <figure class="codeblock mission-command"><figcaption><span>Confira no terminal do VS Code</span><button type="button" class="copy-btn" data-copy>Copiar</button></figcaption><pre><code>{html.escape(mission['command'])}</code></pre></figure>"""
    return f"""
      <section class="mission-card" id="missao-pratica" aria-labelledby="missao-{ch['slug']}">
        <div class="mission-head">
          <div>
            <p class="eyebrow">Missão prática · faça no VS Code</p>
            <h2 id="missao-{ch['slug']}">{html.escape(mission['goal'])}</h2>
            <p>Fluxo: <strong>vídeo → material → guia → VS Code</strong>. O guia assimila e adapta; quem executa o projeto é você, no editor.</p>
          </div>
          <div class="mission-progress" aria-label="Progresso da missão">
            <strong data-mission-count="{ch['slug']}">0 de {len(mission['checks'])}</strong>
            <span>checks feitos</span>
            <div class="progress-track" role="progressbar" aria-label="Checks da missão" aria-valuemin="0" aria-valuemax="{len(mission['checks'])}" aria-valuenow="0" data-mission-bar="{ch['slug']}"><span></span></div>
          </div>
        </div>
        <ol class="mission-checks">{checks}</ol>
        <div class="mission-expected"><strong>Checkpoint · resultado esperado:</strong> {html.escape(mission['expected'])}</div>
        <figure class="codeblock mission-command"><figcaption><span>Código/resultado final para conferir</span><button type="button" class="copy-btn" data-copy>Copiar</button></figcaption><pre><code>{html.escape(mission.get('expected_code', ''))}</code></pre></figure>
        {command}
        <div class="mission-actions">{links}</div>
        <div class="mission-code">
          <label for="missao-codigo-{ch['slug']}">Seu código ou observação <span>(opcional, só neste navegador)</span></label>
          <textarea id="missao-codigo-{ch['slug']}" data-mission-code="{ch['slug']}" rows="6" spellcheck="false" placeholder="Cole aqui o trecho que você fez no VS Code ou anote o que aconteceu. Nada é enviado para servidor e nada é corrigido automaticamente."></textarea>
          <p>Comparação é visual e sua: confira com o código da etapa/projeto final. O guia não executa nem corrige seu Django.</p>
        </div>
        {lab_html(mission['lab'], ch['slug'])}
        <fieldset class="mission-worked">
          <legend>{html.escape(mission.get('gate', 'Seu código funcionou?'))}</legend>
          <label><input type="radio" name="missao-funcionou-{ch['slug']}" value="sim" data-mission-worked="{ch['slug']}"> Funcionou</label>
          <label><input type="radio" name="missao-funcionou-{ch['slug']}" value="nao" data-mission-worked="{ch['slug']}"> Ainda não</label>
        </fieldset>
        <div class="mission-unlock" data-mission-unlock="{ch['slug']}" hidden>
          <strong>Quebrou? Caminho de destrave</strong>
          <ol>
            <li>Compare com o checkpoint e o código final esperado acima.</li>
            {''.join(f'<li>{html.escape(item)}</li>' for item in mission.get('symptoms', []))}
            <li>Busque pelo sintoma exato na busca do topo e abra <a href="adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos">erros rápidos</a>.</li>
            <li>Confira o código da etapa e volte ao vídeo no trecho do passo.</li>
          </ol>
          <div class="mission-ai-help">
            <p><strong>Se nada resolver, peça ajuda com contexto.</strong> Copie o erro completo do terminal ou tire um print e mande para uma IA da sua preferência — ChatGPT, Claude, Muse ou outra. Quanto mais contexto, melhor a resposta.</p>
            <p class="mission-ai-warning">Antes de enviar, apague senha, token, chave secreta e dados pessoais do texto ou do print.</p>
            <figure class="codeblock mission-command"><figcaption><span>Modelo copiável de pedido de ajuda</span><button type="button" class="copy-btn" data-copy>Copiar modelo</button></figcaption><pre><code>Estou seguindo o guia de Django do IF Goiano adaptado para Windows 11, VS Code e Django 5.2.

Capítulo/missão: {html.escape(ch['title'])} — {html.escape(mission['goal'])}
Comando que rodei: {html.escape(mission.get('command') or '[cole o comando]')}
Resultado esperado: {html.escape(mission['expected'])}
O que já tentei: [conte em 2 ou 3 linhas]

Erro completo do terminal:
[cole o erro inteiro aqui]

Arquivo e trecho relevante do meu código:
[arquivo: caminho/nome.py]
[cole só o trecho ligado ao erro]

Me explique a causa provável e o próximo passo, sem refazer o projeto inteiro.</code></pre></figure>
          </div>
        </div>
        <p class="mission-status" id="missao-status-{ch['slug']}" data-mission-status="{ch['slug']}" aria-live="polite">Para concluir o capítulo: checks essenciais + “Funcionou”. Ler e navegar continua livre.</p>
      </section>"""


# --- v4: vídeos (manifesto) e minigames de revisão (dados por capítulo) ---
# Vídeos: uma cópia só, publicada em docs/videos/. O gerador NÃO copia MP4:
# se o arquivo existir lá, mostra o player; se não, mostra cartão honesto de
# "vídeo em preparação". Marcador no markdown: [[video:arquivo.mp4]] numa linha só.
def _load_json(path: Path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


VIDEOS = {v["arquivo"]: v for v in _load_json(FONTE / "videos.json", {}).get("videos", [])}
MINIGAMES = {
    ch["slug"]: _load_json(FONTE / "minigames" / f"{ch['slug']}.json", {}).get("jogos", [])
    for ch in CHAPTERS
}


def video_html(arquivo: str) -> str:
    info = VIDEOS.get(arquivo)
    if not info:
        raise SystemExit(f"Vídeo {arquivo} marcado no texto, mas fora de site/fonte/videos.json.")
    if info.get("capitulo") != CURRENT_CHAPTER:
        raise SystemExit(f"Vídeo {arquivo} é do capítulo {info.get('capitulo')}, não de {CURRENT_CHAPTER}.")
    titulo = html.escape(info.get("titulo", arquivo))
    dur = info.get("duracao_segundos")
    dur_txt = f" · {dur // 60}min{dur % 60:02d}s" if isinstance(dur, int) and dur else ""
    if (SAIDA / "videos" / arquivo).is_file():
        return f"""
      <figure class="video-card">
        <figcaption><strong>Vídeo de revisão · {titulo}</strong><span>Assista ao lado do VS Code, pausando para fazer junto.{dur_txt} Legenda/transcrição: {html.escape(str(info.get('legenda', 'pendente')))}.</span></figcaption>
        <video controls preload="metadata" playsinline src="../videos/{html.escape(arquivo, quote=True)}"></video>
      </figure>"""
    return f"""
      <aside class="video-card video-pending" aria-label="Vídeo de revisão em preparação: {titulo}">
        <p class="eyebrow">Vídeo de revisão · em preparação</p>
        <strong>{titulo}</strong>
        <p>Este vídeo curto (colaboração de Luis Renato) ainda está sendo comprimido e conferido, com legenda pendente. Por enquanto, siga pelo texto desta seção e pelo vídeo oficial do curso.</p>
      </aside>"""


def _game_body(game: dict, slug: str) -> str:
    tipo = game.get("tipo")
    if tipo == "flashcards":
        cards = "".join(
            f'<li class="flashcard"><button type="button" class="flashcard-btn" data-flashcard aria-expanded="false">'
            f'<span class="flashcard-front">{html.escape(c["frente"])}</span>'
            f'<span class="flashcard-back" hidden>{html.escape(c["verso"])}</span>'
            f'<span class="flashcard-hint">Toque para virar</span></button></li>'
            for c in game.get("cartoes", []))
        return f'<ul class="flashcards">{cards}</ul><p class="game-note">Vire todos os cartões para fechar o jogo.</p>'
    if tipo == "ordenar":
        passos = game.get("passos", [])
        ordem = list(reversed(range(len(passos)))) if len(passos) > 2 else list(range(len(passos)))
        items = "".join(
            f'<li data-order-item="{i}"><span class="order-text">{html.escape(passos[i])}</span>'
            f'<span class="order-btns"><button type="button" data-order-up aria-label="Subir: {html.escape(passos[i], quote=True)}">↑</button>'
            f'<button type="button" data-order-down aria-label="Descer: {html.escape(passos[i], quote=True)}">↓</button></span></li>'
            for i in ordem)
        return (f'<p class="game-note">{html.escape(game.get("instrucao", "Coloque na ordem certa."))}</p>'
                f'<ol class="order-list" data-order-list>{items}</ol>'
                f'<button type="button" class="btn btn-ghost btn-small" data-order-check>Conferir ordem</button>')
    if tipo == "caca-erro":
        lines = "".join(
            f'<li><button type="button" class="code-line" data-error-line="{i}"><code>{html.escape(linha)}</code></button></li>'
            for i, linha in enumerate(game.get("linhas", [])))
        return (f'<p class="game-note">{html.escape(game.get("instrucao", "Toque na linha errada."))}</p>'
                f'<ol class="code-lines" data-error-lines data-correct-line="{game.get("linha_errada", -1)}">{lines}</ol>')
    if tipo == "quiz":
        opts = "".join(
            f'<li><button type="button" class="quiz-option" data-quiz-option data-correct="{1 if o.get("correta") else 0}">{html.escape(o["texto"])}</button></li>'
            for o in game.get("opcoes", []))
        return f'<p class="quiz-question">{html.escape(game.get("pergunta", ""))}</p><ul class="quiz-options">{opts}</ul>'
    return ""


def minigame_html(ch: dict) -> str:
    games = MINIGAMES.get(ch["slug"], [])
    if not games:
        return ""
    blocks = []
    for game in games:
        feedback = ""
        if game.get("feedback_certo") or game.get("feedback_errado"):
            feedback = (f'<p class="game-feedback" data-feedback-certo hidden>{html.escape(game.get("feedback_certo", ""))}</p>'
                        f'<p class="game-feedback" data-feedback-errado hidden>{html.escape(game.get("feedback_errado", ""))}</p>')
        blocks.append(f"""
        <article class="game-card" data-game="{ch['slug']}:{html.escape(game.get('id', ''), quote=True)}" data-game-type="{html.escape(game.get('tipo', ''), quote=True)}" data-game-xp="{int(game.get('xp', 0))}">
          <div class="game-head"><h3>{html.escape(game.get('titulo', 'Revisão'))}</h3><span class="game-xp" data-game-xp-label>+{int(game.get('xp', 0))} XP</span></div>
          {_game_body(game, ch['slug'])}
          {feedback}
          <p class="game-status" data-game-status aria-live="polite"></p>
        </article>""")
    return f"""
      <section class="minigames-card" id="revisao-jogando" aria-labelledby="revisao-{ch['slug']}">
        <div class="minigames-head">
          <div><p class="eyebrow">Revisão depois da missão · opcional</p><h2 id="revisao-{ch['slug']}">Grava jogando</h2>
          <p>Jogos curtos de revisão deste capítulo. Não travam a leitura nem a conclusão; o XP é só um marcador seu, neste navegador.</p></div>
          <span class="xp-chip" data-xp-total>0 XP</span>
        </div>
        {''.join(blocks)}
      </section>"""


# slug do título -> (capítulo, slug) para reescrever links internos do GUIA.md
HEADING_MAP: dict[str, tuple[str, str]] = {}
CURRENT_CHAPTER = ""


def slugify(text: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[\s_]+", "-", text)
    return text.strip("-")


def plain(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[#>*_|]", " ", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def rewrite_url(url: str) -> str:
    if url.startswith("#"):
        target = HEADING_MAP.get(url[1:])
        if target:
            chapter, anchor = target
            if chapter == CURRENT_CHAPTER:
                return f"#{anchor}"
            return f"{chapter}.html#{anchor}"
        return url
    if re.match(r"^(https?:|mailto:)", url):
        return url
    clean = url.lstrip("./")
    if clean.startswith(("etapas/", "projeto-final/")):
        kind = "tree" if clean.endswith("/") else "blob"
        return f"{REPO}/{kind}/main/{clean.rstrip('/')}"
    if clean in {"LICENSE", "GUIA.md", "README.md", "docker-compose.yml"}:
        return f"{REPO}/blob/main/{clean}"
    return url


def inline(text: str) -> str:
    """Markdown inline suficiente para este guia, com HTML sempre escapado."""
    stash: list[str] = []

    def keep(value: str) -> str:
        stash.append(value)
        return f"\x00{len(stash)-1}\x00"

    # código inline primeiro: nada dentro dele é interpretado
    text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m.group(1))}</code>"), text)
    # links
    def link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2).strip()
        final_url = rewrite_url(url)
        href = html.escape(final_url, quote=True)
        external = ' target="_blank" rel="noopener noreferrer"' if final_url.startswith("http") else ""
        suffix = '<span class="sr-only"> (abre em nova aba)</span>' if external else ""
        return keep(f'<a href="{href}"{external}>{inline(label)}{suffix}</a>')
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
    # autolinks <https://...>
    text = re.sub(r"<(https?://[^>\s]+)>",
                  lambda m: keep(f'<a href="{html.escape(m.group(1), quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(m.group(1))}<span class="sr-only"> (abre em nova aba)</span></a>'),
                  text)
    text = html.escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", text)
    # Links podem conter código inline já guardado; repetir até resolver aninhados.
    for _ in range(len(stash) + 1):
        if "\x00" not in text:
            break
        for i, value in enumerate(stash):
            text = text.replace(f"\x00{i}\x00", value)
    return text


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def is_table_sep(line: str) -> bool:
    return bool(re.fullmatch(r"\|(?:\s*:?-{3,}:?\s*\|)+", line.strip()))


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def render_list(lines: list[str], i: int, base_indent: int, offset: int) -> tuple[str, int]:
    first = LIST_RE.match(lines[i])
    ordered = bool(re.match(r"\d", first.group(2)))
    start = int(re.match(r"\d+", first.group(2)).group()) if ordered else 1
    items: list[list[str]] = []
    while i < len(lines):
        line = lines[i]
        m = LIST_RE.match(line)
        if m and len(m.group(1)) == base_indent and bool(re.match(r"\d", m.group(2))) == ordered:
            items.append([m.group(3)])
            i += 1
            continue
        if not line.strip():
            # linha em branco só continua a lista se o próximo bloco pertencer a ela
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                nm = LIST_RE.match(lines[j])
                indent = len(lines[j]) - len(lines[j].lstrip())
                if items and ((nm and len(nm.group(1)) >= base_indent) or indent > base_indent):
                    items[-1].append("")
                    i += 1
                    continue
            break
        indent = len(line) - len(line.lstrip())
        if items and indent > base_indent:
            items[-1].append(line[base_indent + 2:] if len(line) > base_indent + 2 else line.strip())
            i += 1
            continue
        break
    tag = "ol" if ordered else "ul"
    start_attr = f' start="{start}"' if ordered and start != 1 else ""
    out = [f"<{tag} class=\"steps\"{start_attr}>" if ordered else f"<{tag}{start_attr}>"]
    for item in items:
        body = render_blocks(item, offset, in_list=True)
        # item simples não precisa de <p> dentro do <li>
        if body.startswith("<p>") and body.count("<p>") == 1 and body.endswith("</p>"):
            body = body[3:-4]
        out.append(f"<li>{body}</li>")
    out.append(f"</{tag}>")
    return "\n".join(out), i


def render_blocks(lines: list[str], offset: int = 0, in_list: bool = False) -> str:
    out: list[str] = []
    i = 0
    code_no = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = re.match(r"^(\s*)```(\S*)\s*$", line)
        if fence:
            indent, lang = len(fence.group(1)), fence.group(2) or "texto"
            i += 1
            buf = []
            while i < len(lines) and not re.match(r"^\s*```\s*$", lines[i]):
                buf.append(lines[i][indent:] if len(lines[i]) >= indent else lines[i])
                i += 1
            i += 1
            code_no += 1
            code = "\n".join(buf).rstrip("\n")
            out.append(
                f'<figure class="codeblock"><figcaption><span>{html.escape(lang)}</span>'
                f'<button type="button" class="copy-btn" data-copy aria-label="Copiar código">Copiar</button></figcaption>'
                f'<pre><code class="language-{html.escape(lang, quote=True)}">{html.escape(code)}</code></pre></figure>'
            )
            continue
        video_marker = re.fullmatch(r"\[\[video:([\w.-]+)\]\]", line.strip())
        if video_marker:
            out.append(video_html(video_marker.group(1)))
            i += 1
            continue
        heading = HEADING_RE.match(line)
        if heading:
            level = min(6, max(2, len(heading.group(1)) + offset))
            title = heading.group(2).strip()
            anchor = slugify(title)
            out.append(
                f'<h{level} id="{anchor}"><a class="anchor" href="#{anchor}" tabindex="-1" '
                f'aria-label="Link direto para {html.escape(title, quote=True)}">#</a>{inline(title)}</h{level}>'
            )
            i += 1
            continue
        if re.fullmatch(r"\s*(-{3,}|\*{3,}|_{3,})\s*", line):
            out.append("<hr>")
            i += 1
            continue
        if line.lstrip().startswith(">"):
            buf = []
            while i < len(lines) and (lines[i].lstrip().startswith(">") or (lines[i].strip() and buf and not HEADING_RE.match(lines[i]))):
                if lines[i].lstrip().startswith(">"):
                    buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                else:
                    break
            inner = render_blocks(buf, offset)
            text_plain = plain(" ".join(buf)).lower()
            kind = "warning" if text_plain.startswith("aviso") else "note"
            label = "Aviso" if kind == "warning" else "Para situar"
            icon = "!" if kind == "warning" else "i"
            out.append(f'<aside class="callout callout-{kind}"><p class="callout-label"><span class="callout-icon" aria-hidden="true">{icon}</span>{label}</p>{inner}</aside>')
            continue
        if "|" in line and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            headers = split_row(line)
            aligns = []
            for cell in split_row(lines[i + 1]):
                aligns.append("center" if cell.startswith(":") and cell.endswith(":") else
                              "right" if cell.endswith(":") else "left")
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            head = "".join(f'<th scope="col" style="text-align:{a}">{inline(h)}</th>' for h, a in zip(headers, aligns))
            body_rows = []
            for row in rows:
                cells = []
                for idx, cell in enumerate(row):
                    align = aligns[idx] if idx < len(aligns) else "left"
                    if re.fullmatch(r"[1-5]", cell):
                        cells.append(f'<td style="text-align:{align}"><span class="score score-{cell}" role="img" aria-label="nota {cell} de 5">{cell}</span></td>')
                    else:
                        cells.append(f'<td style="text-align:{align}">{inline(cell)}</td>')
                body_rows.append("<tr>" + "".join(cells) + "</tr>")
            out.append(
                '<div class="table-wrap" tabindex="0" role="region" aria-label="Tabela rolável">'
                f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>'
            )
            continue
        lm = LIST_RE.match(line)
        if lm:
            rendered, i = render_list(lines, i, len(lm.group(1)), offset)
            out.append(rendered)
            continue
        # parágrafo: junta linhas até um bloco novo
        buf = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip():
            nxt = lines[i]
            if (HEADING_RE.match(nxt) or re.match(r"^\s*```", nxt) or LIST_RE.match(nxt)
                    or nxt.lstrip().startswith(">") or ("|" in nxt and i + 1 < len(lines) and is_table_sep(lines[i + 1]))):
                break
            buf.append(nxt.strip())
            i += 1
        text = " ".join(buf)
        rendered = inline(text)
        if text.startswith("**Resultado esperado:**"):
            clean = re.sub(r"^<strong>Resultado esperado:</strong>\s*", "", rendered)
            out.append(f'<aside class="callout callout-success"><p class="callout-label"><span class="callout-icon" aria-hidden="true">✓</span>Checkpoint · resultado esperado</p><p>{clean}</p></aside>')
        elif text.startswith("**Se der errado:**") and text.rstrip().endswith(":**"):
            # título do bloco; a lista seguinte é agrupada no pós-processamento
            out.append( '<div class="callout callout-danger"><p class="callout-label"><span class="callout-icon" aria-hidden="true">×</span>Quebrou?</p><!--danger-list--></div>')
        elif text.startswith("**Se der errado:**"):
            clean = re.sub(r"^<strong>Se der errado:</strong>\s*", "", rendered)
            out.append(f'<aside class="callout callout-danger"><p class="callout-label"><span class="callout-icon" aria-hidden="true">×</span>Quebrou?</p><p>{clean}</p></aside>')
        elif re.match(r"^\*\*(Objetivo|Arquivos|Ação|Resultado|Importante|Atenção|Dica):\*\*", text):
            label = re.match(r"^\*\*([^:]+):\*\*", text).group(1)
            kinds = {"Objetivo":"objective","Atenção":"warning","Importante":"warning","Dica":"tip"}
            icons = {"objective":"◎","warning":"!","tip":"✦"}
            kind = kinds.get(label)
            if kind:
                clean = re.sub(r"^<strong>[^<]+:</strong>\s*", "", rendered)
                out.append(f'<aside class="callout callout-{kind}"><p class="callout-label"><span class="callout-icon" aria-hidden="true">{icons[kind]}</span>{label}</p><p>{clean}</p></aside>')
            else:
                out.append(f'<p class="lead-label">{rendered}</p>')
        else:
            out.append(f"<p>{rendered}</p>")
    result = "\n".join(out)
    # agrupa a lista que vem logo depois de um título "Se der errado"
    result = re.sub(
        r'<div class="callout callout-danger"><p class="callout-label"><span class="callout-icon" aria-hidden="true">×</span>Quebrou\?</p><!--danger-list--></div>\s*(<ul>.*?</ul>)',
        r'<aside class="callout callout-danger"><p class="callout-label"><span class="callout-icon" aria-hidden="true">×</span>Quebrou?</p>\1</aside>',
        result, flags=re.S)
    result = result.replace("<!--danger-list-->", "")
    return result


def headings_of(text: str, offset: int) -> list[tuple[int, str, str]]:
    found = []
    in_code = False
    for line in text.splitlines():
        if re.match(r"^\s*```", line):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING_RE.match(line)
        if m:
            level = min(6, max(2, len(m.group(1)) + offset))
            title = plain(m.group(2))
            found.append((level, title, slugify(m.group(2))))
    return found


def search_entries(chapter: dict, text: str) -> list[dict]:
    entries = []
    current_title = chapter["title"]
    current_anchor = ""
    buf: list[str] = []

    def flush():
        body = plain("\n".join(buf))
        if body:
            entries.append({
                "chapter": chapter["short"], "title": current_title,
                "url": f"capitulos/{chapter['slug']}.html" + (f"#{current_anchor}" if current_anchor else ""),
                "text": body,
            })

    in_code = False
    for line in text.splitlines():
        if re.match(r"^\s*```", line):
            in_code = not in_code
            continue
        if re.fullmatch(r"\[\[video:[\w.-]+\]\]", line.strip()):
            continue
        m = HEADING_RE.match(line) if not in_code else None
        if m and len(m.group(1)) <= 3:
            flush()
            buf = []
            current_title = plain(m.group(2))
            current_anchor = slugify(m.group(2))
        else:
            buf.append(line)
    flush()
    return entries



# Busca pelos três vocabulários: termo atual, termo do vídeo/material antigo e sintoma.
SEARCH_ALIASES = [
    ("Ambiente", "No vídeo: Linux/Ubuntu e PyCharm", "capitulos/ambiente.html#4-ambiente-no-windows-11-com-vs-code",
     "Ubuntu PyCharm Linux terminal bash apt ambiente antigo vídeo material tradução Windows VS Code"),
    ("Ambiente", "Django 3.2, Python antigo e psycopg2 no material", "capitulos/ambiente.html#46-instalar-as-dependências",
     "Django 3.2 Python 3.9 versão antiga psycopg2 psycopg requirements instalar dependências"),
    ("Ambiente", "runserver: porta ocupada / servidor não sobe", "capitulos/ambiente.html#49-dois-servidores-diferentes-aplicação-e-banco-de-dados",
     "porta ocupada 8000 runserver endereço já em uso servidor não sobe connection refused"),
    ("Adaptações e erros", "Quebrou? Buscar pelo sintoma", "capitulos/adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos",
     "erro sintoma NoReverseMatch TemplateDoesNotExist 403 CSRF ModuleNotFoundError ExecutionPolicy"),
    ("Adaptações e erros", "TemplateDoesNotExist: destrave rápido", "capitulos/adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos",
     "TemplateDoesNotExist template não encontrado pasta nome render caminho"),
    ("Adaptações e erros", "NoReverseMatch: destrave rápido", "capitulos/adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos",
     "NoReverseMatch rota nomeada name url parâmetros namespace"),
    ("Ambiente", "ExecutionPolicy: PowerShell bloqueou o script", "capitulos/ambiente.html#45-ativar-o-ambiente-virtual",
     "ExecutionPolicy PowerShell script bloqueado ativar venv Activate.ps1"),
    ("Adaptações e erros", "ModuleNotFoundError: pacote fora da .venv", "capitulos/adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos",
     "ModuleNotFoundError módulo não encontrado pacote venv requirements"),
    ("Módulo 4 · 4.4–4.7", "403 Forbidden: provável token CSRF", "capitulos/modulo-4-partes-4-a-7.html#missao-pratica",
     "403 forbidden csrf token formulário post login cadastro destrave"),
    ("Módulo 4 · 4.4–4.7", "Senha na URL: troque GET por POST", "capitulos/modulo-4-partes-4-a-7.html#missao-pratica",
     "senha url get post login formulário csrf segurança"),
    ("Módulo 4 · 4.8–4.11", "Matrícula duplicada: destrave rápido", "capitulos/modulo-4-partes-8-a-11.html#missao-pratica",
     "matrícula duplicada repetida uniqueconstraint get_or_create banco"),
    ("Módulos 1–3", "Termo do vídeo: aplicação, rota e view", "capitulos/modulos-1-a-3.html",
     "app aplicação rota url view template MVT startapp include path"),
]

LOGO = """<svg class="logo-mark" viewBox="0 0 45 45" aria-hidden="true"><rect class="logo-bg" x="1" y="1" width="43" height="43" rx="9"/><rect class="logo-mod" x="7" y="7" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="18" y="7" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="7" y="18" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="29" y="18" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="7" y="29" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="18" y="29" width="9.5" height="9.5" rx="2"/><rect class="logo-mod" x="29" y="29" width="9.5" height="9.5" rx="2"/><circle class="logo-ponto" cx="33.8" cy="11.8" r="4.8"/></svg>"""

ICONS = {
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>',
    "theme": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>',
    "external": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 5h5v5M19 5l-8 8M19 14v5H5V5h5"/></svg>',
    "top": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5m-6 6 6-6 6 6"/></svg>',
    "collapse-left": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14 6-6 6 6 6M20 5v14"/></svg>',
    "collapse-right": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m10 6 6 6-6 6M4 5v14"/></svg>',
    "focus": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
    "toc": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></svg>',
    "close": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>',
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4Z"/></svg>',
    "book": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5Z"/><path d="M4 18V5.5M20 18H6.5"/></svg>',
    "code": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m8 8-4 4 4 4m8-8 4 4-4 4m-2-13-4 18"/></svg>',
    "note": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h11l3 3v15H5Z"/><path d="M8 9h8M8 13h8M8 17h5"/></svg>',
    "target": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/></svg>',
}


def sidebar(prefix: str, current: str | None) -> str:
    items = []
    home_current = ' aria-current="page"' if current is None else ""
    items.append(
        f'<li><a class="nav-link{" is-current" if current is None else ""}" href="{prefix}index.html"{home_current} aria-label="Início" title="Início">'
        f'<span class="nav-num" aria-hidden="true">⌂</span><span class="nav-label">Início</span></a></li>'
    )
    for ch in CHAPTERS:
        cur = ' aria-current="page"' if current == ch["slug"] else ""
        label = html.escape(ch["short"])
        items.append(
            f'<li><a class="nav-link{" is-current" if current == ch["slug"] else ""}" href="{prefix}capitulos/{ch["slug"]}.html"{cur} aria-label="Capítulo {ch["number"]}: {label}" title="Capítulo {ch["number"]}: {label}">'
            f'<span class="nav-num" aria-hidden="true">{ch["number"]}</span><span class="nav-main"><span class="nav-label">{label}</span><small class="nav-status" data-status-for="{ch["slug"]}">Não iniciado</small></span>'
            f'<span class="nav-check" data-check-for="{ch["slug"]}" aria-hidden="true">{ICONS["check"]}</span></a></li>'
        )
    links = [
        (REPO, "Repositório"),
        (f"{REPO}/tree/main/projeto-final", "Projeto final"),
        (f"{REPO}/tree/main/etapas", "Código por etapa"),
        (CURSO, "Curso oficial"),
    ]
    links_html = f'<a href="{prefix}certificado.html" aria-label="Certificado simbólico do guia" title="Certificado simbólico do guia"><span class="nav-label">Certificado do guia</span></a>' + "".join(
        f'<a href="{url}" target="_blank" rel="noopener noreferrer" aria-label="{name} (abre em nova aba)" title="{name} (abre em nova aba)"><span class="nav-label">{name}</span>{ICONS["external"]}</a>'
        for url, name in links
    )
    return f"""
<aside class="sidebar" id="sidebar" aria-label="Capítulos do guia">
  <div class="sidebar-head">
    <a class="brand" href="{prefix}index.html" aria-label="Guia Django, página inicial">{LOGO}<span class="brand-text"><strong>Guia Django</strong><small>IF Goiano · VS Code</small></span></a>
    <button type="button" class="rail-btn" data-collapse-left aria-expanded="true" aria-controls="sidebar" aria-label="Recolher barra de capítulos" title="Recolher capítulos">{ICONS['collapse-left']}</button>
  </div>
  <p class="progress-line nav-label">Progresso: <strong><span data-progress-percent>0%</span> · <span data-progress-label>0 de {len(CHAPTERS)}</span></strong></p>
  <div class="progress-track progress-track-slim" role="progressbar" aria-label="Capítulos concluídos" aria-valuemin="0" aria-valuemax="{len(CHAPTERS)}" aria-valuenow="0" data-progress-bar><span></span></div>
  <nav aria-label="Capítulos"><ol class="nav-list">{''.join(items)}</ol></nav>
  <div class="sidebar-links">{links_html}</div>
  <div class="sidebar-prefs nav-label" aria-label="Preferências de leitura">
    <button type="button" class="pref-btn" data-pref-texto aria-pressed="false">Texto maior</button>
    <button type="button" class="pref-btn" data-pref-movimento aria-pressed="false">Reduzir movimento</button>
  </div>
  <div class="resize-handle handle-left" data-resize="left" role="separator" tabindex="0" aria-orientation="vertical" aria-label="Redimensionar barra de capítulos. Use as setas do teclado ou arraste. Duplo clique restaura o padrão." aria-valuemin="220" aria-valuemax="360" aria-valuenow="264" title="Arraste para redimensionar · duplo clique restaura"></div>
</aside>
<div class="scrim" data-close-menu hidden></div>"""

def shell(*, title: str, description: str, prefix: str, current: str | None, main: str, body_class: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description, quote=True)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 45 45'%3E%3Crect x='1' y='1' width='43' height='43' rx='9' fill='%230b2e5c'/%3E%3Cg fill='%23bcd6ff'%3E%3Crect x='7' y='7' width='9.5' height='9.5' rx='2'/%3E%3Crect x='18' y='7' width='9.5' height='9.5' rx='2'/%3E%3Crect x='7' y='18' width='9.5' height='9.5' rx='2'/%3E%3Crect x='29' y='18' width='9.5' height='9.5' rx='2'/%3E%3Crect x='7' y='29' width='9.5' height='9.5' rx='2'/%3E%3Crect x='18' y='29' width='9.5' height='9.5' rx='2'/%3E%3Crect x='29' y='29' width='9.5' height='9.5' rx='2'/%3E%3C/g%3E%3Ccircle cx='33.8' cy='11.8' r='4.8' fill='%23fdb022'/%3E%3C/svg%3E">
<script>try{{var t=localStorage.getItem('guia-django-tema');if(t==='dark'||t==='light')document.documentElement.dataset.theme=t;else if(matchMedia('(prefers-color-scheme: dark)').matches)document.documentElement.dataset.theme='dark';var l=JSON.parse(localStorage.getItem('guia-django-layout-v2')||'null');if(l&&typeof l==='object'){{var lw=Math.min(360,Math.max(220,Number(l.leftW)||264));var tw=Math.min(340,Math.max(180,Number(l.tocW)||240));document.documentElement.style.setProperty('--sidebar-w',lw+'px');document.documentElement.style.setProperty('--toc-w',tw+'px');}}var pr=JSON.parse(localStorage.getItem('guia-django-preferencias-v4')||'null');if(pr&&typeof pr==='object'){{if(pr.textoGrande===true)document.documentElement.dataset.texto='grande';if(pr.reduzirMovimento===true)document.documentElement.dataset.movimento='reduzido';var pals=['azul','verde','roxo','laranja','rosa','turquesa','dourado','grafite'];if(pals.indexOf(pr.paleta)>=0)document.documentElement.dataset.paleta=pr.paleta;}}}}catch(e){{}}</script>
<link rel="stylesheet" href="{prefix}assets/style.css?v={ASSET_VERSION}">
</head>
<body class="{body_class}" data-current="{current or 'inicio'}">
<script>try{{var l=JSON.parse(localStorage.getItem('guia-django-layout-v2')||'null');if(l&&typeof l==='object'){{if(l.leftCollapsed===true)document.body.classList.add('left-collapsed');if(l.tocCollapsed===true)document.body.classList.add('toc-collapsed');}}}}catch(e){{}}</script>
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
<div class="reading-progress" aria-hidden="true"><span data-reading-progress></span></div>
{sidebar(prefix, current)}
<div class="page">
  <header class="topbar">
    <button type="button" class="icon-btn menu-btn" data-open-menu aria-label="Abrir capítulos" aria-controls="sidebar" aria-expanded="false">{ICONS['menu']}</button>
    <a class="top-brand" href="{prefix}index.html">{LOGO}<span>Guia Django</span></a>
    <div class="search" role="search">
      <label class="sr-only" for="busca">Buscar no guia</label>
      {ICONS['search']}
      <input id="busca" type="search" placeholder="Buscar termo, comando ou erro…" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="resultados-busca">
      <kbd aria-hidden="true">Ctrl K</kbd>
      <div class="search-results" id="resultados-busca" role="listbox" aria-label="Resultados da busca" hidden></div>
    </div>
    <div class="palette-wrap">
      <button type="button" class="icon-btn" data-palette-toggle aria-haspopup="true" aria-expanded="false" aria-label="Trocar combinação de cores" title="Cores do tema">🎨</button>
      <div class="palette-panel" data-palette-panel hidden role="group" aria-label="Combinações de cores">
        <p>Combinação de cores</p>
        <button type="button" class="palette-option" data-palette-option="azul" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#175cd3 55%,#bcd6ff 55%)" aria-hidden="true"></span>Azul e branco</button>
        <button type="button" class="palette-option" data-palette-option="verde" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#0c4b33 55%,#b8f1cc 55%)" aria-hidden="true"></span>Verde Django</button>
        <button type="button" class="palette-option" data-palette-option="roxo" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#6d28d9 55%,#ddd6fe 55%)" aria-hidden="true"></span>Roxo lavanda</button>
        <button type="button" class="palette-option" data-palette-option="laranja" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#ea580c 55%,#fed7aa 55%)" aria-hidden="true"></span>Laranja pôr do sol</button>
        <button type="button" class="palette-option" data-palette-option="rosa" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#be123c 55%,#fecdd3 55%)" aria-hidden="true"></span>Rosa magenta</button>
        <button type="button" class="palette-option" data-palette-option="turquesa" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#0f766e 55%,#99f6e4 55%)" aria-hidden="true"></span>Turquesa</button>
        <button type="button" class="palette-option" data-palette-option="dourado" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#b45309 55%,#fde68a 55%)" aria-hidden="true"></span>Dourado âmbar</button>
        <button type="button" class="palette-option" data-palette-option="grafite" aria-pressed="false"><span class="palette-swatch" style="background:linear-gradient(135deg,#344054 55%,#eaecf0 55%)" aria-hidden="true"></span>Grafite</button>
      </div>
    </div>
    <button type="button" class="icon-btn" data-theme-toggle aria-label="Alternar tema claro e escuro">{ICONS['theme']}</button>
  </header>
  <p class="storage-warning" data-storage-warning hidden role="status">Este navegador não está salvando progresso, checks e anotações. Você pode estudar normalmente, mas o estado pode sumir ao fechar a página.</p>
  <main id="conteudo" class="main" tabindex="-1">
{main}
  </main>
  <footer class="footer">
    <p><strong>Guia de estudo independente.</strong> Não é material oficial do IF Goiano nem da Câmara Municipal de Goiânia e não substitui o curso.</p>
    <p><a href="{CURSO}" target="_blank" rel="noopener noreferrer">Curso oficial no IF Goiano<span class="sr-only"> (abre em nova aba)</span></a> · <a href="{REPO}" target="_blank" rel="noopener noreferrer">Repositório de referência<span class="sr-only"> (abre em nova aba)</span></a> · Material original sob licença MIT. Conteúdo, vídeos de revisão e minigames com colaboração de Luis Renato.</p>
  </footer>
</div>
<button type="button" class="to-top" data-to-top aria-label="Voltar ao topo">{ICONS['top']}</button>
<script src="{prefix}assets/search-index.js?v={ASSET_VERSION}"></script>
<script src="{prefix}assets/app.js?v={ASSET_VERSION}"></script>
</body>
</html>
"""

def chapter_page(ch: dict, text: str, index: int) -> str:
    global CURRENT_CHAPTER
    CURRENT_CHAPTER = ch["slug"]
    body = render_blocks(text.splitlines(), ch["offset"])
    prev_ch = CHAPTERS[index - 1] if index > 0 else None
    next_ch = CHAPTERS[index + 1] if index + 1 < len(CHAPTERS) else None
    prev_link = (f'<a href="{prev_ch["slug"]}.html">← Capítulo {prev_ch["number"]}: {html.escape(prev_ch["title"])}</a>'
                 if prev_ch else '<a href="../index.html">← Início</a>')
    next_link = (f'<a href="{next_ch["slug"]}.html">Capítulo {next_ch["number"]}: {html.escape(next_ch["title"])} →</a>'
                 if next_ch else f'<a href="{REPO}" target="_blank" rel="noopener noreferrer">Repositório de referência →<span class="sr-only"> (abre em nova aba)</span></a>')
    main = f"""
<article class="chapter">
  <nav class="breadcrumb" aria-label="Você está aqui"><a href="../index.html">Início</a> <span aria-hidden="true">›</span> <span aria-current="page">Capítulo {ch['number']}: {html.escape(ch['short'])}</span></nav>
  <header class="chapter-head">
    <p class="eyebrow">{html.escape(ch['module'])} · Capítulo {ch['number']} de {len(CHAPTERS)} · <span data-chapter-status="{ch['slug']}">Não iniciado</span></p>
    <h1>{html.escape(ch['title'])}</h1>
    <p class="chapter-summary">{html.escape(ch['summary'])}</p>
    <p class="chapter-meta">Objetivo: {html.escape(ch['objective'])} · ≈ {ch.get('reading_minutes', 1)} min de leitura, prática à parte · <a href="{CURSO}" target="_blank" rel="noopener noreferrer">curso oficial<span class="sr-only"> (abre em nova aba)</span></a> · <a href="adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos">erros rápidos</a></p>
  </header>

  <div class="steps-bar" data-steps-bar>
    <p class="steps-indicator" data-steps-indicator aria-live="polite">Passo 1 de 1</p>
    <div class="steps-actions">
      <button type="button" class="btn btn-ghost btn-small" data-steps-toggle aria-pressed="true">Ver capítulo inteiro</button>
    </div>
  </div>

  <div class="lesson-surface">
    <div class="prose" data-steps-content>
{body}
    </div>

    <nav class="steps-nav" data-steps-nav aria-label="Navegação por passos">
      <button type="button" class="btn btn-ghost" data-step-prev>← Anterior</button>
      <div class="steps-check">
        <span>Terminou este passo?</span>
        <button type="button" class="btn btn-primary" data-step-ok>Deu certo</button>
        <button type="button" class="btn btn-ghost" data-step-error>Deu erro</button>
      </div>
      <button type="button" class="btn btn-ghost" data-step-next>Próximo →</button>
    </nav>

    {mission_html(ch)}
    {minigame_html(ch)}
    <section class="notes-card" aria-labelledby="anotacoes-{ch['slug']}">
      <div class="notes-head">
        <h2 id="anotacoes-{ch['slug']}">Anotações deste capítulo</h2>
        <span data-notes-status>Salva automaticamente neste navegador</span>
      </div>
      <label class="sr-only" for="notas-{ch['slug']}">Anotações do capítulo {ch['number']}</label>
      <textarea id="notas-{ch['slug']}" data-notes-for="{ch['slug']}" rows="4" placeholder="Ex.: erro que apareceu, comando que funcionou, dúvida para revisar depois…"></textarea>
      <div class="notes-actions">
        <p>Fica só neste aparelho e neste navegador.</p>
        <button type="button" class="btn btn-ghost btn-small" data-notes-clear="{ch['slug']}">Limpar anotações</button>
      </div>
    </section>
    <section class="done-card" aria-label="Concluir capítulo">
      <div><h2>Terminou este capítulo?</h2><p>Concluir exige missão prática com checks + “Funcionou”. Você pode ler os próximos sem concluir este.</p></div>
      <button type="button" class="done-btn" data-done-toggle="{ch['slug']}" aria-pressed="false">{ICONS['check']}<span>Marcar como concluído</span></button>
    </section>
    <nav class="pager" aria-label="Capítulo anterior e próximo">{prev_link}{next_link}</nav>
  </div>
</article>"""
    return shell(title=f"{ch['title']} · Guia Django", description=ch["summary"],
                 prefix="../", current=ch["slug"], main=main, body_class="chapter-page")


def home_page(intro_text: str) -> str:
    global CURRENT_CHAPTER
    CURRENT_CHAPTER = ""
    lines = intro_text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith(">")), 0)
    intro_html = render_blocks(lines[start:], 0)
    rows = []
    for ch in CHAPTERS:
        rows.append(f"""
<a class="chapter-row" href="capitulos/{ch['slug']}.html" data-chapter-card="{ch['slug']}">
  <span class="row-number" aria-hidden="true">{ch['number']}</span>
  <span class="row-main">
    <strong>{html.escape(ch['title'])}</strong>
    <span>{html.escape(ch['summary'])}</span>
  </span>
  <span class="status-pill" data-status-pill="{ch['slug']}">Não iniciado</span>
  <span class="row-check" data-check-for="{ch['slug']}" aria-hidden="true">{ICONS['check']}</span>
</a>""")
    main = f"""
<section class="home-hero" aria-labelledby="titulo-curso">
  <p class="eyebrow">Curso do IF Goiano · Windows · VS Code · Django 5.2</p>
  <h1 id="titulo-curso">Django sem brigar com o ambiente.</h1>
  <p class="hero-lead">Guia para acompanhar os vídeos e o material do curso: um capítulo de cada vez, com o que muda do vídeo (Ubuntu e PyCharm) para o seu computador.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" data-continue-link href="capitulos/comecando.html"><span data-continue-label>Começar a trilha</span> {ICONS['arrow']}</a>
    <a class="hero-secondary" href="{CURSO}" target="_blank" rel="noopener noreferrer">ou abra o curso oficial<span class="sr-only"> (abre em nova aba)</span></a>
  </div>
  <p class="progress-line">Progresso: <strong><span data-progress-percent>0%</span> · <span data-progress-label>0 de {len(CHAPTERS)}</span> capítulos</strong> · <span data-continue-note>salvo neste navegador</span></p>
  <div class="progress-track progress-track-slim" role="progressbar" aria-label="Capítulos concluídos" aria-valuemin="0" aria-valuemax="{len(CHAPTERS)}" aria-valuenow="0" data-progress-bar><span></span></div>
</section>

<section class="path-section" id="trilha" aria-labelledby="caminho">
  <h2 id="caminho">Capítulos</h2>
  <div class="chapter-list">{''.join(rows)}</div>
</section>

<section class="home-links" id="recursos" aria-label="Recursos">
  <h2>Recursos</h2>
  <p>
    <a href="{REPO}/tree/main/projeto-final" target="_blank" rel="noopener noreferrer">Projeto final<span class="sr-only"> (abre em nova aba)</span></a> ·
    <a href="{REPO}/tree/main/etapas" target="_blank" rel="noopener noreferrer">Código por etapa<span class="sr-only"> (abre em nova aba)</span></a> ·
    <a href="capitulos/adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos">Erros rápidos</a> ·
    <a href="certificado.html">Certificado do guia</a>
  </p>
  <p>Travou num erro? Busque pelo sintoma no topo, ex.: <button type="button" class="inline-search" data-search-term="NoReverseMatch">NoReverseMatch</button>, <button type="button" class="inline-search" data-search-term="CSRF verification failed">CSRF verification failed</button>, <button type="button" class="inline-search" data-search-term="OperationalError">OperationalError</button>.</p>
  <div class="progress-tools" aria-label="Meu progresso neste navegador">
    <p>Progresso fica só neste navegador, sem conta. <span data-checkpoints-total hidden></span><span data-xp-total hidden></span><span data-current-place hidden></span><span data-next-step hidden></span><span data-remaining hidden></span></p>
    <div class="progress-tools-actions">
      <button type="button" class="btn btn-ghost btn-small" data-export-progress>Exportar progresso</button>
      <label class="btn btn-ghost btn-small import-label">Importar progresso<input type="file" accept="application/json,.json" data-import-progress hidden></label>
    </div>
    <p class="progress-tools-status" data-progress-tools-status aria-live="polite"></p>
  </div>
</section>

<section class="intro-section" aria-labelledby="sobre-guia">
  <h2 id="sobre-guia">Sobre este guia</h2>
  <div class="prose intro-prose">{intro_html}</div>
</section>"""
    return shell(title="Guia Django do IF Goiano no VS Code",
                 description="Ambiente de estudo para acompanhar o curso de Django do IF Goiano no Windows 11 com VS Code e Django 5.2 LTS.",
                 prefix="", current=None, main=main, body_class="home-page")

def certificate_page() -> str:
    main = """
<section class="cert-page" aria-labelledby="cert-titulo">
  <p class="eyebrow">Lembrança de conclusão · opcional</p>
  <h1 id="cert-titulo" data-cert-title>Certificado do guia</h1>
  <p class="cert-warning"><strong>Este certificado é simbólico, do guia.</strong> Ele não substitui o certificado oficial do IF Goiano, que depende das regras da plataforma do curso (nota, pesquisa de satisfação e prazo). Conclusão aqui é autodeclarada, neste navegador.</p>
  <p data-cert-status aria-live="polite">Conferindo seu progresso…</p>
  <div class="cert-name-row">
    <label for="cert-nome">Nome no certificado <span>(opcional, fica só neste navegador)</span></label>
    <input id="cert-nome" type="text" data-cert-name autocomplete="name" placeholder="Seu nome">
  </div>
  <article class="cert-card" data-cert-card aria-label="Prévia do certificado simbólico">
    <p class="cert-kicker">Guia de estudo independente · Django do IF Goiano no VS Code</p>
    <h2>Certificado de conclusão do guia</h2>
    <p>Concluiu os 8 capítulos do guia, com missões práticas e checkpoints:</p>
    <p class="cert-person" data-cert-person>Seu nome aqui</p>
    <p>Windows 11 · VS Code · Django 5.2 LTS · projeto de matrículas completo</p>
    <p class="cert-meta"><span data-cert-date></span> · <span data-cert-count>0 de 8 capítulos</span></p>
    <p class="cert-fine">Conclusão autodeclarada em guia de estudo independente. Não é certificado oficial do IF Goiano nem da Câmara Municipal de Goiânia.</p>
  </article>
  <div class="cert-actions">
    <button type="button" class="btn btn-lime" data-cert-print disabled>Imprimir / salvar em PDF</button>
    <a class="btn btn-ghost" href="index.html#trilha">Voltar para a trilha</a>
  </div>
  <p class="cert-note">O botão libera ao concluir os 8 capítulos. Dá para ler e revisar qualquer capítulo a qualquer momento; nada aqui trava a trilha.</p>
</section>"""
    return shell(title="Certificado do guia · Guia Django",
                 description="Lembrança simbólica de conclusão dos 8 capítulos do guia. Não substitui o certificado oficial do IF Goiano.",
                 prefix="", current=None, main=main, body_class="cert-page-body")


def not_found_page() -> str:
    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Página não encontrada · Guia Django</title>
<meta name="description" content="Essa página não existe no guia. Volte para a trilha e continue de onde parou.">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#eef4fb;color:#0b1f3a;
font-family:ui-sans-system,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;padding:24px;box-sizing:border-box}
main{max-width:520px;text-align:center;background:#fff;border:1px solid #c9d9ee;border-radius:16px;padding:36px 28px}
h1{margin:0 0 10px;font-size:1.7rem} p{line-height:1.6;color:#43597a}
a{display:inline-block;margin-top:14px;background:#175cd3;color:#fff;text-decoration:none;font-weight:700;
padding:12px 20px;border-radius:10px}
@media(prefers-color-scheme:dark){body{background:#000;color:#fff}main{background:#071426;border-color:#1c3a66}p{color:#b8cbe8}}
</style>
</head>
<body>
<main>
<h1>Essa página não existe.</h1>
<p>O endereço pode ter mudado ou ter um erro de digitação. Volte para a trilha e continue de onde parou — seu progresso continua salvo neste navegador.</p>
<a id="voltar" href="index.html">Voltar para o guia</a>
</main>
<script>
// No GitHub Pages de projeto, a raiz do site é o primeiro trecho do caminho.
try{var seg=location.pathname.split('/').filter(Boolean)[0];
if(seg&&location.hostname.endsWith('github.io'))document.getElementById('voltar').href='/'+seg+'/';}catch(e){}
</script>
</body>
</html>
"""


def main() -> None:
    global ASSET_VERSION
    texts = {ch["slug"]: (FONTE / ch["file"]).read_text(encoding="utf-8") for ch in CHAPTERS}
    intro = (FONTE / "inicio.md").read_text(encoding="utf-8")
    digest = hashlib.sha256()
    for asset in ("style.css", "app.js"):
        digest.update((FONTE / "assets" / asset).read_bytes())
    digest.update(intro.encode("utf-8"))
    for extra in [FONTE / "videos.json", *sorted((FONTE / "minigames").glob("*.json"))]:
        if extra.is_file():
            digest.update(extra.read_bytes())
    for ch in CHAPTERS:
        digest.update(texts[ch["slug"]].encode("utf-8"))
    ASSET_VERSION = digest.hexdigest()[:12]
    for ch in CHAPTERS:
        words = len(plain(texts[ch["slug"]]).split())
        ch["reading_minutes"] = max(1, round(words / 170))
        ch["section_count"] = len([h for h in headings_of(texts[ch["slug"]], ch["offset"]) if h[0] <= 3])
    for ch in CHAPTERS:
        for _level, _title, anchor in headings_of(texts[ch["slug"]], ch["offset"]):
            HEADING_MAP.setdefault(anchor, (ch["slug"], anchor))

    out_chapters = SAIDA / "capitulos"
    out_assets = SAIDA / "assets"
    SAIDA.mkdir(exist_ok=True)
    out_chapters.mkdir(exist_ok=True)
    out_assets.mkdir(exist_ok=True)
    for asset in (FONTE / "assets").iterdir():
        if asset.is_file():
            shutil.copyfile(asset, out_assets / asset.name)

    (SAIDA / "index.html").write_text(home_page(intro), encoding="utf-8")
    (SAIDA / "certificado.html").write_text(certificate_page(), encoding="utf-8")
    (SAIDA / "404.html").write_text(not_found_page(), encoding="utf-8")
    entries: list[dict] = []
    for idx, ch in enumerate(CHAPTERS):
        page = chapter_page(ch, texts[ch["slug"]], idx)
        (out_chapters / f"{ch['slug']}.html").write_text(page, encoding="utf-8")
        entries.extend(search_entries(ch, texts[ch["slug"]]))
    entries.extend(
        {"chapter": chapter, "title": title, "url": url, "text": text}
        for chapter, title, url, text in SEARCH_ALIASES
    )
    for ch in CHAPTERS:
        for game in MINIGAMES.get(ch["slug"], []):
            entries.append({
                "chapter": ch["short"], "title": f"Revisão jogando: {game.get('titulo', '')}",
                "url": f"capitulos/{ch['slug']}.html#revisao-jogando",
                "text": plain(json.dumps(game, ensure_ascii=False)),
            })
    for video in VIDEOS.values():
        ch = next((c for c in CHAPTERS if c["slug"] == video.get("capitulo")), None)
        if ch:
            entries.append({
                "chapter": ch["short"], "title": f"Vídeo de revisão: {video.get('titulo', '')}",
                "url": f"capitulos/{ch['slug']}.html",
                "text": f"vídeo revisão {video.get('titulo', '')} {video.get('secao', '')}",
            })
    index_js = "window.GUIA_SEARCH_INDEX = " + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (out_assets / "search-index.js").write_text(index_js, encoding="utf-8")
    print(f"Geradas {len(CHAPTERS) + 3} páginas e {len(entries)} trechos de busca.")


if __name__ == "__main__":
    main()
