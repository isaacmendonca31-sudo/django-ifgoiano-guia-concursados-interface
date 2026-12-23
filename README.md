# Django (IF Goiano) — guia para concursados

Este material ajuda você a acompanhar o curso **Desenvolvimento Web com
Python e Framework Django** (IF Goiano) no **VS Code**, com **Django 5.2 LTS**
no Windows. Ele também mostra, em palavras simples, como o que você aprende
no curso se liga ao trabalho com Python/Django, inclusive em sistemas como
o SUAP.

> **Aviso:** este é um guia de estudo **independente**. Ele não é material
> oficial do IF Goiano nem da Câmara Municipal de Goiânia e não substitui
> o curso oficial:
> [Desenvolvimento Web com Python e Framework Django](https://mooc.ifgoiano.edu.br/enrol/index.php?id=394).
> Aqui você não encontra vídeos, slides nem arquivos do curso. O texto, o
> código e o CSS são próprios, simples e comentados, sem depender de CDN.
> Os vídeos curtos de revisão do mini site são produção própria do guia
> (colaboração de Luis Renato), um por seção, com legenda embutida no vídeo.
> A ideia é você ler e comparar com o código que escrever seguindo as aulas.

## Ler no mini site

Se preferir ler por capítulos, com busca e progresso, abra o mini site:

**<https://isaacmendonca31-sudo.github.io/django-ifgoiano-guia-concursados/>**

O conteúdo é o mesmo do [GUIA.md](GUIA.md), dividido em partes menores,
com missões práticas e checkpoints por capítulo ("seu código funcionou?"),
minigames de revisão opcionais, busca, texto maior, reduzir movimento e
progresso salvo no navegador — sem conta e sem e-mail, com exportar e
importar progresso. Ao concluir os 8 capítulos, o site libera um
certificado simbólico do guia, que **não** substitui o certificado
oficial do IF Goiano. A leitura dos capítulos é livre: nada trava.

## Como usar

1. Leia o [GUIA.md](GUIA.md) junto das aulas. Ele traz o passo a passo no
   VS Code, mostra o que deve aparecer em cada passo e tem caixas "Quebrou?"
   com os erros mais comuns.
2. Ao fim de cada módulo (e de cada parte do módulo 4), abra a etapa
   correspondente em [etapas/](etapas/README.md). Lá você revê, em arquivos
   separados, como o código fica naquela fase.
3. Quando quiser ver o sistema completo e funcionando, rode o
   [projeto-final/](projeto-final/). As instruções estão logo abaixo.
4. No fim do [GUIA.md](GUIA.md) estão a avaliação do curso (pertinência,
   clareza, prática, material e atualidade) e as adaptações feitas em
   relação ao material original.

## Estrutura

```text
.
├── README.md         # esta porta de entrada
├── GUIA.md           # passo a passo completo, avaliação e adaptações
├── LICENSE           # MIT para o material original deste repositório
├── docker-compose.yml # PostgreSQL opcional (Docker não é requisito)
├── site/             # fonte e gerador do mini site
│   └── fonte/        # capítulos, assets, minigames/ (JSON) e videos.json
├── docs/             # mini site gerado, publicado no GitHub Pages
│   └── videos/       # vídeos de revisão (colaboração de Luis Renato)
├── etapas/           # retrato didático do código em cada módulo/parte
│   ├── modulo-01/ ... modulo-03/
│   └── modulo-04-01/ ... modulo-04-11/
└── projeto-final/    # sistema completo e executável
    ├── manage.py
    ├── academico/    # configurações do projeto (settings, urls)
    ├── edu/          # cursos, busca, matrícula
    ├── comum/        # aluno, cadastro, login, dashboard
    ├── templates/    # base, partials e páginas
    └── static/       # CSS e imagem próprios, sem CDN
```

Rotas do projeto final: `home`, `buscar`, `curso_detalhe`, `matricular`,
`desmatricular`, `cadastro`, `login`, `logout` e `dashboard`.

## Como rodar o projeto final (Windows, PowerShell)

Antes de começar, você precisa do Python instalado e do PowerShell aberto
na raiz deste repositório.

```powershell
cd projeto-final
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py criar_cursos_exemplo
python manage.py runserver
```

Depois, abra <http://127.0.0.1:8000/> no navegador. Para parar o servidor,
volte ao terminal e aperte `Ctrl+C`.

Se der erro ao ativar o `.venv`, geralmente é a política de execução do
PowerShell. Rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
e tente ativar de novo. Os detalhes estão no [GUIA.md](GUIA.md).

## Dois "servidores" diferentes (não confunda)

- **Servidor de desenvolvimento (`runserver`)**: é ele que entrega as
  páginas do site em <http://127.0.0.1:8000/> enquanto você estuda. Ele serve
  só para testar no seu computador. **Não é servidor de produção.**
- **Banco de dados**: por padrão, o projeto usa **SQLite**, que é só um
  arquivo local criado pelo `migrate`. Você não precisa instalar nem ligar
  nenhum servidor de banco. Basta instalar as dependências, rodar `migrate`
  e depois `runserver`.

**SQL** é a linguagem que o banco de dados entende. Na prática, você quase
não escreve SQL na mão. Quem gera esse SQL é o **ORM** do Django, a partir
dos seus `models` e das consultas que você escreve em Python.

Se um dia você quiser usar **PostgreSQL** (como no curso e em sistemas
maiores), o projeto aceita as variáveis de ambiente
`DB_ENGINE=postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` e
`DB_PORT`. Nunca commite a senha no repositório. Também há um
`docker-compose.yml` opcional, só com o PostgreSQL, para estudo local.
Docker **não** é requisito. O passo a passo está no [GUIA.md](GUIA.md).

Para conferir se o projeto está funcionando, rode `python manage.py test`
dentro de `projeto-final/`. No GitHub, uma ação de integração contínua roda
a verificação do projeto, a conferência das migrations e os testes a cada
push ou pull request.

**Privacidade:** os dados de exemplo são fictícios. O CPF aparece só como
identificador de estudo. Não use CPF, e-mail ou senha reais em testes,
capturas de tela ou repositórios públicos. O banco local, a mídia enviada,
o `.env` e o ambiente virtual ficam fora do Git, pelo `.gitignore`.

## Etapas

- [Módulo 1 — Introdução e primeira aplicação](etapas/modulo-01/)
- [Módulo 2 — Apps, rotas e views](etapas/modulo-02/)
- [Módulo 3 — Templates e arquivos estáticos](etapas/modulo-03/)
- [Módulo 4.1 — Herança, partials, contexto e URLs nomeadas](etapas/modulo-04-01/)
- [Módulo 4.2 — Admin, exibindo dados e página de detalhe](etapas/modulo-04-02/)
- [Módulo 4.3 — Melhorando o Admin](etapas/modulo-04-03/)
- [Módulo 4.4 — App comum, Aluno e relacionamentos](etapas/modulo-04-04/)
- [Módulo 4.5 — Modelo Curso, filtros e mídia](etapas/modulo-04-05/)
- [Módulo 4.6 — Rotas de cadastro, login e dashboard](etapas/modulo-04-06/)
- [Módulo 4.7 — Requisições GET, POST e token CSRF](etapas/modulo-04-07/)
- [Módulo 4.8 — Autenticação, dashboard, matrícula e desmatrícula](etapas/modulo-04-08/)
- [Módulo 4.9 — Busca, mensagens e paginação](etapas/modulo-04-09/)
- [Módulo 4.10 — Django Forms e validações](etapas/modulo-04-10/)
- [Módulo 4.11 — ModelForms e salvando o cadastro](etapas/modulo-04-11/)

## Créditos

Guia e projeto de referência de Isaac Mendonça. Conteúdo direto para quem
está chegando, contexto da Câmara/TI, vídeos curtos de revisão e
minigames com colaboração de **Luis Renato** (fork e PR #1 integrados em
fatias nesta versão).

## Origem e uso

O código e os textos originais deste repositório estão sob a
[licença MIT](LICENSE). Essa licença não cobre o curso do IF Goiano, os
vídeos e materiais do curso nem as marcas de terceiros citadas como
referência. Tudo isso pertence aos seus respectivos titulares.
