# Mini site do guia

Este é o site de leitura do guia, publicado no GitHub Pages:

<https://isaacmendonca31-sudo.github.io/django-ifgoiano-guia-concursados/>

Os textos ficam em capítulos Markdown dentro de `fonte/`. O HTML publicado
fica em `../docs/` e é gerado pelo script `gerar_site.py`, usando só a
biblioteca padrão do Python.

## Como regenerar

Na raiz do repositório:

```bash
python3 site/gerar_site.py
```

Depois confira o resultado abrindo `docs/index.html` ou servindo a pasta:

```bash
python3 -m http.server 8000 --directory docs
```

E abra <http://127.0.0.1:8000/>.

Não edite os HTML de `docs/` na mão: a próxima geração sobrescreve. Edite
os capítulos em `site/fonte/`, o CSS/JS em `site/fonte/assets/` ou o modelo
em `site/gerar_site.py`, gere de novo e publique a pasta `docs/` atualizada.

## Leitura ajustável

No computador, a barra de capítulos e o sumário “Nesta página” podem ser
recolhidos pelos botões nas próprias barras e redimensionados arrastando a
borda. O botão de modo foco no topo recolhe as duas de uma vez. Larguras e
estados ficam salvos no navegador; duplo clique na borda restaura o padrão.

## Arquitetura (v4)

- **Fonte única:** capítulos em `fonte/*.md`, CSS/JS em `fonte/assets/`,
  dados dos minigames em `fonte/minigames/<capitulo>.json` (um arquivo por
  capítulo, fora do gerador) e o manifesto de vídeos em `fonte/videos.json`.
- **Gerador:** `gerar_site.py` (só biblioteca padrão) escreve `../docs/`
  com home, 8 capítulos, `certificado.html`, `404.html` e o índice de
  busca. CSS/JS/busca são versionados por hash de conteúdo na URL, para o
  navegador nunca misturar HTML novo com asset velho em cache.
- **Vídeos:** uma cópia só, publicada em `../docs/videos/`. O gerador não
  copia MP4: marcador `[[video:arquivo.mp4]]` numa linha do capítulo vira
  player se o arquivo existir em `docs/videos/`, ou cartão honesto de
  "vídeo em preparação" se ainda não existir. Marcador fora do manifesto
  ou de outro capítulo aborta a geração. As legendas já estão embutidas nos vídeos;
  o manifesto registra isso em cada item.
- **Progresso:** tudo no navegador (`localStorage`, chaves
  `guia-django-*`), sem conta e sem e-mail. Exportar/importar usa JSON
  versionado (`formato: guia-django-progresso`, `versao: 4`) só com essas
  chaves. Minigames dão XP discreto, uma vez por jogo, sem travar leitura
  nem conclusão. O certificado de 8/8 é simbólico e não substitui o
  certificado oficial do IF Goiano.
- **Acessibilidade:** botões de texto maior e reduzir movimento no topo,
  aplicados antes da pintura (script no `<head>`) e salvos no navegador;
  `prefers-reduced-motion` do sistema também é respeitado.
