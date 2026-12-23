(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(key, fallback) {
      try { const v = localStorage.getItem(key); return v === null ? fallback : JSON.parse(v); }
      catch (_) { return fallback; }
    },
    set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (_) { return false; } }
  };
  const normalize = (s) => (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const prefix = document.body.dataset.current === "inicio" ? "" : "../";
  const scrollBehavior = () => (window.matchMedia("(prefers-reduced-motion: reduce)").matches || document.documentElement.dataset.movimento === "reduzido") ? "auto" : "smooth";
  try {
    localStorage.setItem("guia-django-teste-armazenamento", "1");
    localStorage.removeItem("guia-django-teste-armazenamento");
  } catch (_) {
    const warning = $("[data-storage-warning]");
    if (warning) warning.hidden = false;
  }

  /* Tema */
  const themeBtn = $("[data-theme-toggle]");
  const syncThemeLabel = () => {
    const dark = document.documentElement.dataset.theme === "dark";
    themeBtn?.setAttribute("aria-label", dark ? "Usar tema claro" : "Usar tema escuro");
    themeBtn?.setAttribute("title", dark ? "Tema claro" : "Tema escuro");
  };
  syncThemeLabel();
  themeBtn?.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("guia-django-tema", next); } catch (_) {}
    syncThemeLabel();
  });

  /* Layout: barras laterais recolhíveis e redimensionáveis */
  const LAYOUT_KEY = "guia-django-layout-v2";
  const LIMITS = { left: { min: 220, max: 360, def: 264 }, toc: { min: 180, max: 340, def: 240 } };
  const clampW = (side, w) => Math.round(Math.min(LIMITS[side].max, Math.max(LIMITS[side].min, w)));
  const rawLayout = store.get(LAYOUT_KEY, null);
  const savedLayout = rawLayout && typeof rawLayout === "object" && !Array.isArray(rawLayout) ? rawLayout : null;
  const layout = {
    leftW: clampW("left", Number(savedLayout?.leftW) || LIMITS.left.def),
    leftCollapsed: savedLayout?.leftCollapsed === true,
    tocW: clampW("toc", Number(savedLayout?.tocW) || LIMITS.toc.def),
    // Em telas médias, sem preferência salva, o sumário começa recolhido.
    tocCollapsed: savedLayout ? savedLayout.tocCollapsed === true
      : window.innerWidth <= 1180 && window.innerWidth > 900,
  };
  const collapseLeftBtn = $("[data-collapse-left]");
  const collapseTocBtn = $("[data-collapse-toc]");
  const focusBtn = $("[data-focus-toggle]");
  const hasToc = Boolean($(".toc"));
  let focusActive = false;
  const applyLayout = (save = true) => {
    document.documentElement.style.setProperty("--sidebar-w", `${layout.leftW}px`);
    document.documentElement.style.setProperty("--toc-w", `${layout.tocW}px`);
    document.body.classList.toggle("left-collapsed", layout.leftCollapsed);
    document.body.classList.toggle("toc-collapsed", layout.tocCollapsed);
    collapseLeftBtn?.setAttribute("aria-expanded", String(!layout.leftCollapsed));
    collapseLeftBtn?.setAttribute("aria-label", layout.leftCollapsed ? "Expandir barra de capítulos" : "Recolher barra de capítulos");
    collapseLeftBtn?.setAttribute("title", layout.leftCollapsed ? "Expandir capítulos" : "Recolher capítulos");
    collapseTocBtn?.setAttribute("aria-expanded", String(!layout.tocCollapsed));
    collapseTocBtn?.setAttribute("aria-label", layout.tocCollapsed ? "Expandir sumário" : "Recolher sumário");
    collapseTocBtn?.setAttribute("title", layout.tocCollapsed ? "Expandir sumário" : "Recolher sumário");
    focusBtn?.setAttribute("aria-pressed", String(focusActive));
    focusBtn?.setAttribute("aria-label", focusActive ? "Sair do modo foco" : "Modo foco: recolher as barras laterais");
    focusBtn?.setAttribute("title", focusActive ? "Sair do modo foco" : "Modo foco");
    $$("[data-resize]").forEach((h) => {
      const side = h.dataset.resize;
      h.setAttribute("aria-valuenow", String(side === "left" ? layout.leftW : layout.tocW));
    });
    if (save) store.set(LAYOUT_KEY, layout);
  };
  collapseLeftBtn?.addEventListener("click", () => { focusActive = false; layout.leftCollapsed = !layout.leftCollapsed; applyLayout(); });
  collapseTocBtn?.addEventListener("click", () => { focusActive = false; layout.tocCollapsed = !layout.tocCollapsed; applyLayout(); });
  let beforeFocus = null;
  focusBtn?.addEventListener("click", () => {
    if (focusActive) {
      const prev = beforeFocus || { leftCollapsed: false, tocCollapsed: false };
      layout.leftCollapsed = prev.leftCollapsed;
      if (hasToc) layout.tocCollapsed = prev.tocCollapsed;
      beforeFocus = null;
      focusActive = false;
    } else {
      beforeFocus = { leftCollapsed: layout.leftCollapsed, tocCollapsed: layout.tocCollapsed };
      layout.leftCollapsed = true;
      if (hasToc) layout.tocCollapsed = true;
      focusActive = true;
    }
    applyLayout();
  });
  $$("[data-resize]").forEach((handle) => {
    const side = handle.dataset.resize;
    handle.addEventListener("pointerdown", (event) => {
      if (window.innerWidth <= 900) return;
      event.preventDefault();
      const startX = event.clientX;
      const startW = side === "left" ? layout.leftW : layout.tocW;
      document.body.classList.add("resizing");
      handle.setPointerCapture?.(event.pointerId);
      const move = (e) => {
        const delta = e.clientX - startX;
        const next = clampW(side, side === "left" ? startW + delta : startW - delta);
        focusActive = false;
        if (side === "left") { layout.leftW = next; layout.leftCollapsed = false; }
        else { layout.tocW = next; layout.tocCollapsed = false; }
        applyLayout(false);
      };
      const up = () => {
        document.body.classList.remove("resizing");
        handle.removeEventListener("pointermove", move);
        handle.removeEventListener("pointerup", up);
        handle.removeEventListener("pointercancel", up);
        applyLayout();
      };
      handle.addEventListener("pointermove", move);
      handle.addEventListener("pointerup", up);
      handle.addEventListener("pointercancel", up);
    });
    handle.addEventListener("dblclick", () => {
      focusActive = false;
      if (side === "left") { layout.leftW = LIMITS.left.def; layout.leftCollapsed = false; }
      else { layout.tocW = LIMITS.toc.def; layout.tocCollapsed = false; }
      applyLayout();
    });
    handle.addEventListener("keydown", (event) => {
      const step = event.shiftKey ? 28 : 12;
      let handled = true;
      if (event.key === "ArrowRight") {
        if (side === "left") layout.leftW = clampW(side, layout.leftW + step);
        else layout.tocW = clampW(side, layout.tocW - step);
      } else if (event.key === "ArrowLeft") {
        if (side === "left") layout.leftW = clampW(side, layout.leftW - step);
        else layout.tocW = clampW(side, layout.tocW + step);
      } else if (event.key === "Home") {
        if (side === "left") layout.leftW = LIMITS.left.min; else layout.tocW = LIMITS.toc.min;
      } else if (event.key === "End") {
        if (side === "left") layout.leftW = LIMITS.left.max; else layout.tocW = LIMITS.toc.max;
      } else if (event.key === "Enter" || event.key === " ") {
        if (side === "left") layout.leftCollapsed = !layout.leftCollapsed;
        else layout.tocCollapsed = !layout.tocCollapsed;
      } else handled = false;
      if (handled && event.key !== "Enter" && event.key !== " ") {
        focusActive = false;
        if (side === "left") layout.leftCollapsed = false; else layout.tocCollapsed = false;
      }
      if (handled) { event.preventDefault(); applyLayout(); }
    });
  });
  applyLayout(false);

  /* Gavetas mobile: capítulos e sumário */
  const openBtn = $("[data-open-menu]");
  const scrim = $("[data-close-menu]");
  const tocOpenBtn = $("[data-open-toc]");
  const syncScrim = () => {
    const menuOpen = document.body.classList.contains("menu-open");
    const tocOpen = document.body.classList.contains("toc-open");
    const anyOpen = menuOpen || tocOpen;
    if (scrim) scrim.hidden = !anyOpen;
    document.body.style.overflow = anyOpen ? "hidden" : "";
    const page = $(".page");
    if (page) page.inert = anyOpen;
    const sidebarEl = $(".sidebar");
    if (sidebarEl) sidebarEl.inert = tocOpen;
    const tocEl = $(".toc");
    if (tocEl) tocEl.inert = menuOpen;
  };
  const setMenu = (open, returnFocus = true) => {
    const wasOpen = document.body.classList.contains("menu-open");
    if (open) setTocDrawer(false, false);
    document.body.classList.toggle("menu-open", open);
    openBtn?.setAttribute("aria-expanded", String(open));
    syncScrim();
    if (open) $(".sidebar .nav-link.is-current, .sidebar .nav-link")?.focus();
    else if (wasOpen && returnFocus) openBtn?.focus();
  };
  const setTocDrawer = (open, returnFocus = true) => {
    const wasOpen = document.body.classList.contains("toc-open");
    if (open && document.body.classList.contains("menu-open")) setMenu(false, false);
    document.body.classList.toggle("toc-open", open);
    tocOpenBtn?.setAttribute("aria-expanded", String(open));
    syncScrim();
    if (open) $("[data-close-toc]")?.focus();
    else if (wasOpen && returnFocus) tocOpenBtn?.focus();
  };
  const trapDrawerTab = (event) => {
    if (event.key !== "Tab") return;
    const drawer = document.body.classList.contains("menu-open") ? $(".sidebar")
      : document.body.classList.contains("toc-open") ? $(".toc") : null;
    if (!drawer) return;
    const focusable = $$("a[href], button:not([disabled]), [tabindex]:not([tabindex='-1'])", drawer)
      .filter((el) => el.getClientRects().length && getComputedStyle(el).visibility !== "hidden");
    if (!focusable.length) return;
    const first = focusable[0], last = focusable[focusable.length - 1];
    if (!drawer.contains(document.activeElement)) { event.preventDefault(); (event.shiftKey ? last : first).focus(); }
    else if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  };
  document.addEventListener("keydown", trapDrawerTab);
  window.matchMedia("(min-width: 901px)").addEventListener?.("change", (event) => {
    if (event.matches) { setMenu(false, false); setTocDrawer(false, false); }
  });
  openBtn?.addEventListener("click", () => setMenu(true));
  scrim?.addEventListener("click", () => { setMenu(false); setTocDrawer(false); });
  $$(".sidebar a").forEach((a) => a.addEventListener("click", () => setMenu(false, false)));
  tocOpenBtn?.addEventListener("click", () => setTocDrawer(true));
  $("[data-close-toc]")?.addEventListener("click", () => setTocDrawer(false));
  $$(".toc a").forEach((a) => a.addEventListener("click", () => setTocDrawer(false, false)));

  /* Progresso de capítulos */
  const DONE_KEY = "guia-django-concluidos";
  const chapterIds = ["comecando","ambiente","modulos-1-a-3","modulo-4-partes-1-a-3","modulo-4-partes-4-a-7","modulo-4-partes-8-a-11","avaliacao-e-suap","adaptacoes-e-erros"];
  const savedDone = store.get(DONE_KEY, []);
  let done = new Set(Array.isArray(savedDone) ? savedDone.filter((id) => chapterIds.includes(id)) : []);
  const renderProgress = () => {
    const count = chapterIds.filter((id) => done.has(id)).length;
    $$("[data-check-for]").forEach((el) => el.classList.toggle("is-done", done.has(el.dataset.checkFor)));
    $$("[data-progress-label]").forEach((el) => { el.textContent = `${count} de ${chapterIds.length}`; });
    $$("[data-progress-bar]").forEach((bar) => {
      bar.setAttribute("aria-valuenow", String(count));
      const fill = bar.querySelector("span");
      if (fill) fill.style.width = `${(count / chapterIds.length) * 100}%`;
    });
    $$("[data-done-toggle]").forEach((btn) => {
      const isDone = done.has(btn.dataset.doneToggle);
      btn.setAttribute("aria-pressed", String(isDone));
      const label = btn.querySelector("span");
      if (label) label.textContent = isDone ? "Capítulo concluído" : "Marcar como concluído";
    });
  };
  $$("[data-done-toggle]").forEach((btn) => btn.addEventListener("click", () => {
    const id = btn.dataset.doneToggle;
    done.has(id) ? done.delete(id) : done.add(id);
    store.set(DONE_KEY, [...done]);
    renderProgress();
  }));
  renderProgress();
  window.addEventListener("storage", (event) => {
    if (event.key !== DONE_KEY) return;
    const next = store.get(DONE_KEY, []);
    done = new Set(Array.isArray(next) ? next.filter((id) => chapterIds.includes(id)) : []);
    renderProgress();
  });
  document.addEventListener("click", (event) => {
    const btn = event.target.closest?.("[data-done-toggle]");
    if (btn?.getAttribute("aria-disabled") === "true") {
      event.preventDefault(); event.stopPropagation();
      document.querySelector(`[data-mission-status="${btn.dataset.doneToggle}"]`)?.scrollIntoView({ behavior: scrollBehavior(), block: "center" });
    }
  }, true);

  /* Copiar código */
  $$("[data-copy]").forEach((btn) => btn.addEventListener("click", async () => {
    const code = btn.closest(".codeblock")?.querySelector("code")?.innerText || "";
    const original = btn.dataset.originalLabel || btn.textContent;
    btn.dataset.originalLabel = original;
    clearTimeout(Number(btn.dataset.copyTimer || 0));
    btn.setAttribute("aria-live", "polite");
    const fallbackCopy = () => {
      const ta = document.createElement("textarea");
      ta.value = code; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      let ok = false;
      try { ok = document.execCommand("copy"); } catch (_) { ok = false; }
      ta.remove();
      return ok;
    };
    let copied = false;
    try {
      if (navigator.clipboard?.writeText) { await navigator.clipboard.writeText(code); copied = true; }
    } catch (_) { copied = false; }
    if (!copied) copied = fallbackCopy();
    btn.textContent = copied ? "Copiado ✓" : "Não consegui copiar";
    btn.classList.add("is-copied");
    btn.dataset.copyTimer = String(setTimeout(() => { btn.textContent = original; btn.classList.remove("is-copied"); }, 1800));
  }));

  /* Busca instantânea */
  const input = $("#busca");
  const resultsBox = $("#resultados-busca");
  const index = Array.isArray(window.GUIA_SEARCH_INDEX) ? window.GUIA_SEARCH_INDEX : [];
  let activeIndex = -1;
  let currentResults = [];

  const accentPattern = (term) => [...normalize(term)].map((ch) => ({
    a: "[aáàâãä]", e: "[eéèêë]", i: "[iíìîï]", o: "[oóòôõö]", u: "[uúùûü]", c: "[cç]", n: "[nñ]",
  }[ch] || ch.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))).join("");
  const highlight = (text, terms) => {
    const usable = [...new Set(terms.map(normalize).filter((term) => term.length >= 2))]
      .sort((a, b) => b.length - a.length);
    if (!usable.length) return escapeHtml(text);
    const pattern = new RegExp(`(${usable.map(accentPattern).join("|")})`, "ig");
    let out = "";
    let last = 0;
    for (const match of text.matchAll(pattern)) {
      out += escapeHtml(text.slice(last, match.index));
      out += `<mark>${escapeHtml(match[0])}</mark>`;
      last = match.index + match[0].length;
    }
    return out + escapeHtml(text.slice(last));
  };
  const snippetFor = (entry, terms) => {
    const text = entry.text || "";
    const normalized = normalize(text);
    let pos = -1;
    for (const term of terms) { pos = normalized.indexOf(normalize(term)); if (pos >= 0) break; }
    if (pos < 0) return text.slice(0, 190);
    const start = Math.max(0, pos - 75);
    const end = Math.min(text.length, pos + 155);
    return `${start ? "…" : ""}${text.slice(start, end)}${end < text.length ? "…" : ""}`;
  };
  const closeSearch = () => {
    if (!resultsBox || !input) return;
    resultsBox.hidden = true;
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
    activeIndex = -1;
  };
  const renderSearch = () => {
    if (!input || !resultsBox) return;
    const query = input.value.trim();
    if (query.length < 2) { closeSearch(); return; }
    const stopwords = new Set(["a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos", "um", "uma", "para", "por"]);
    const rawTerms = query.split(/\s+/).filter(Boolean);
    const usefulTerms = rawTerms.filter((term) => !stopwords.has(normalize(term)));
    const terms = usefulTerms.length ? usefulTerms : rawTerms;
    const normalizedTerms = terms.map(normalize);
    currentResults = index.map((entry) => {
      const title = normalize(entry.title);
      const chapter = normalize(entry.chapter);
      const text = normalize(entry.text);
      let score = 0;
      for (const term of normalizedTerms) {
        if (!title.includes(term) && !chapter.includes(term) && !text.includes(term)) return { entry, score: 0 };
        if (title.includes(term)) score += 12;
        if (chapter.includes(term)) score += 5;
        if (text.includes(term)) score += 2;
      }
      if (title.includes(normalize(query))) score += 14;
      else if (text.includes(normalize(query))) score += 8;
      return { entry, score };
    }).filter((r) => r.score > 0).sort((a, b) => b.score - a.score).slice(0, 9).map((r) => r.entry);

    activeIndex = currentResults.length ? 0 : -1;
    resultsBox.innerHTML = currentResults.length
      ? currentResults.map((entry, i) => `
        <a id="resultado-busca-${i}" class="search-result${i === activeIndex ? " is-active" : ""}" role="option" tabindex="-1" aria-selected="${i === activeIndex}" href="${prefix}${escapeHtml(entry.url)}">
          <small>${escapeHtml(entry.chapter)}</small>
          <strong>${highlight(entry.title, terms)}</strong>
          <span>${highlight(snippetFor(entry, terms), terms)}</span>
        </a>`).join("")
      : `<div class="search-empty" role="status">Nada por aqui com “${escapeHtml(query)}”. Tente o nome do erro ou do conceito.</div>`;
    resultsBox.hidden = false;
    input.setAttribute("aria-expanded", "true");
    if (activeIndex >= 0) input.setAttribute("aria-activedescendant", `resultado-busca-${activeIndex}`);
    else input.removeAttribute("aria-activedescendant");
  };
  input?.addEventListener("input", renderSearch);
  input?.addEventListener("focus", () => { if (input.value.trim().length >= 2) renderSearch(); });
  input?.addEventListener("keydown", (event) => {
    const links = $$(".search-result", resultsBox || document);
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      if (!links.length) return;
      activeIndex = (activeIndex + (event.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
      links.forEach((link, i) => {
        link.classList.toggle("is-active", i === activeIndex);
        link.setAttribute("aria-selected", String(i === activeIndex));
      });
      input.setAttribute("aria-activedescendant", links[activeIndex].id);
      links[activeIndex].scrollIntoView({ block: "nearest" });
    } else if (event.key === "Enter" && activeIndex >= 0 && links[activeIndex]) {
      event.preventDefault();
      window.location.href = links[activeIndex].href;
    } else if (event.key === "Escape") {
      closeSearch();
    }
  });
  document.addEventListener("click", (event) => {
    if (!event.target.closest(".search")) closeSearch();
  });
  $$("[data-search-term]").forEach((btn) => btn.addEventListener("click", () => {
    if (!input) return;
    input.value = btn.dataset.searchTerm;
    input.focus();
    renderSearch();
    window.scrollTo({ top: 0, behavior: scrollBehavior() });
  }));

  /* Atalhos */
  document.addEventListener("keydown", (event) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "") || document.activeElement?.isContentEditable;
    if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && !typing) { event.preventDefault(); input?.focus(); input?.select(); }
    if (event.key === "Escape") { setMenu(false); setTocDrawer(false); }
  });

  /* Progresso de leitura e voltar ao topo */
  const progress = $("[data-reading-progress]");
  const toTop = $("[data-to-top]");
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const pct = max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0;
    if (progress) progress.style.width = `${pct}%`;
    toTop?.classList.toggle("is-visible", window.scrollY > 700);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  toTop?.addEventListener("click", () => window.scrollTo({ top: 0, behavior: scrollBehavior() }));

  /* Destacar seção atual no sumário */
  const tocLinks = new Map($$("[data-toc-link]").map((a) => [a.dataset.tocLink, a]));
  if (tocLinks.size && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        tocLinks.forEach((link) => { link.classList.remove("is-active"); link.removeAttribute("aria-current"); });
        const active = tocLinks.get(entry.target.id);
        active?.classList.add("is-active");
        active?.setAttribute("aria-current", "location");
      });
    }, { rootMargin: "-18% 0px -72% 0px" });
    tocLinks.forEach((_, id) => { const el = document.getElementById(id); if (el) observer.observe(el); });
  }
})();

/* v3 — painel de estudo: continuar, status e anotações locais */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const chapters = [
    ["comecando", "01", "Antes de começar"],
    ["ambiente", "02", "Preparar o computador"],
    ["modulos-1-a-3", "03", "Primeira página e a base do sistema"],
    ["modulo-4-partes-1-a-3", "04", "Templates melhores e Admin"],
    ["modulo-4-partes-4-a-7", "05", "Modelos, cadastro e login"],
    ["modulo-4-partes-8-a-11", "06", "Fechar o ciclo: entrar, matricular e cadastrar"],
    ["avaliacao-e-suap", "07", "Vale a pena? Avaliação e SUAP"],
    ["adaptacoes-e-erros", "08", "Erros rápidos e adaptações"],
  ];
  const ids = chapters.map(([id]) => id);
  const readJson = (key, fallback) => {
    try { const v = JSON.parse(localStorage.getItem(key) || "null"); return v ?? fallback; }
    catch (_) { return fallback; }
  };
  const writeJson = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (_) { return false; } };
  const current = document.body.dataset.current;
  let visited = readJson("guia-django-visitados", []);
  if (!Array.isArray(visited)) visited = [];
  visited = visited.filter((id) => ids.includes(id));
  if (ids.includes(current)) {
    if (!visited.includes(current)) visited.push(current);
    writeJson("guia-django-visitados", visited);
    writeJson("guia-django-ultimo-capitulo", current);
  }
  const renderStudyState = () => {
    const savedDone = readJson("guia-django-concluidos", []);
    const done = new Set(Array.isArray(savedDone) ? savedDone.filter((id) => ids.includes(id)) : []);
    const last = readJson("guia-django-ultimo-capitulo", null);
    const count = done.size;
    const percent = Math.round((count / chapters.length) * 100);
    const firstOpen = chapters.find(([id]) => !done.has(id));
    const lastChapter = chapters.find(([id]) => id === last && !done.has(id) && visited.includes(id));
    const continueChapter = lastChapter || firstOpen;
    $$("[data-progress-percent]").forEach((el) => { el.textContent = `${percent}%`; });
    $$("[data-remaining]").forEach((el) => {
      const left = chapters.length - count;
      el.textContent = left === 0 ? "Trilha concluída" : `${left} ${left === 1 ? "capítulo" : "capítulos"}`;
    });
    $$("[data-remaining-chapters]").forEach((el) => {
      const left = chapters.length - count;
      el.textContent = left === 0 ? "Todos os capítulos concluídos"
        : `Faltam ${left} ${left === 1 ? "capítulo" : "capítulos"} para concluir`;
    });
    $$("[data-current-place]").forEach((el) => {
      el.textContent = count === chapters.length ? "Trilha concluída"
        : continueChapter ? `Capítulo ${continueChapter[1]}`
        : "Começo da trilha";
    });
    $$("[data-next-step]").forEach((el) => {
      el.textContent = continueChapter ? `Capítulo ${continueChapter[1]} · ${continueChapter[2]}` : "Revisar o projeto final";
    });
    const link = $("[data-continue-link]");
    const label = $("[data-continue-label]");
    const note = $("[data-continue-note]");
    if (link && label) {
      if (!continueChapter) {
        link.href = "capitulos/avaliacao-e-suap.html";
        label.textContent = "Revisar a avaliação e o SUAP";
        if (note) note.textContent = "Você marcou todos os capítulos como concluídos. Dá para revisar qualquer um na trilha.";
      } else {
        link.href = `capitulos/${continueChapter[0]}.html`;
        const resuming = ids.includes(last) && continueChapter[0] === last && visited.includes(last);
        label.textContent = resuming ? "Continuar de onde parou" : count ? "Ir para o próximo capítulo" : "Começar a trilha";
        if (note) note.textContent = resuming && firstOpen && firstOpen[0] !== continueChapter[0]
          ? `Você parou no capítulo ${continueChapter[1]}. O capítulo ${firstOpen[1]} continua aberto na trilha.`
          : resuming ? `Continue pelo capítulo ${continueChapter[1]} · ${continueChapter[2]}.`
          : count || visited.length ? "O botão leva ao primeiro capítulo ainda não concluído."
          : "Seu progresso fica salvo neste navegador.";
      }
    }
    chapters.forEach(([id]) => {
      let status = "Não iniciado";
      if (done.has(id)) status = "Concluído";
      else if (id === current) status = "Você está aqui";
      else if (id === last && lastChapter) status = "Continuar aqui";
      else if (firstOpen && id === firstOpen[0]) status = lastChapter ? "Ainda aberto" : "Próximo passo";
      else if (visited.includes(id)) status = "Visitado";
      $$(`[data-status-for="${id}"], [data-status-pill="${id}"], [data-chapter-status="${id}"]`)
        .forEach((el) => { el.textContent = status; });
      $$(`[data-chapter-card="${id}"]`).forEach((el) => {
        const title = chapters.find(([cid]) => cid === id)[2];
        el.setAttribute("aria-label", `Capítulo ${chapters.find(([cid]) => cid === id)[1]}: ${title}. Status: ${status}.`);
        el.classList.toggle("is-done-card", done.has(id));
        el.classList.toggle("is-next-card", Boolean(continueChapter && id === continueChapter[0] && !done.has(id)));
      });
    });
  };
  $$("[data-done-toggle]").forEach((btn) => btn.addEventListener("click", () => setTimeout(renderStudyState, 0)));
  window.addEventListener("storage", renderStudyState);
  renderStudyState();

  /* Anotações por capítulo, só neste navegador */
  $$("[data-notes-for]").forEach((textarea) => {
    const id = textarea.dataset.notesFor;
    const key = `guia-django-notas-${id}`;
    const status = textarea.closest(".notes-card")?.querySelector("[data-notes-status]");
    try { textarea.value = localStorage.getItem(key) || ""; } catch (_) {}
    if (status && textarea.value.trim()) status.textContent = "Anotação salva neste navegador";
    let timer = 0;
    const saveNotes = () => {
      clearTimeout(timer);
      let saved = true;
      try { localStorage.setItem(key, textarea.value); } catch (_) { saved = false; }
      if (status) status.textContent = !saved ? "Não consegui salvar neste navegador"
        : textarea.value.trim() ? "Anotação salva neste navegador" : "Salva automaticamente neste navegador";
    };
    window.addEventListener("storage", (event) => {
      if (event.key === key && document.activeElement !== textarea) textarea.value = event.newValue || "";
    });
    textarea.addEventListener("input", () => {
      if (status) status.textContent = "Salvando…";
      clearTimeout(timer);
      timer = setTimeout(saveNotes, 350);
    });
    textarea.addEventListener("blur", saveNotes);
    document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") saveNotes(); });
    const clearBtn = $(`[data-notes-clear="${id}"]`);
    clearBtn?.addEventListener("click", () => {
      if (!textarea.value.trim()) { if (status) status.textContent = "Nada para limpar"; return; }
      if (clearBtn.dataset.confirming !== "1") {
        clearBtn.dataset.confirming = "1";
        clearBtn.textContent = "Clique de novo para apagar";
        setTimeout(() => { clearBtn.dataset.confirming = ""; clearBtn.textContent = "Limpar anotações"; }, 4000);
        return;
      }
      clearBtn.dataset.confirming = "";
      clearBtn.textContent = "Limpar anotações";
      textarea.value = "";
      try { localStorage.removeItem(key); } catch (_) {}
      if (status) status.textContent = "Anotações limpas";
      textarea.focus();
    });
  });

  /* Percentual de leitura no painel da aula */
  const readingLabels = $$("[data-reading-label]");
  if (readingLabels.length) {
    const updateReading = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.round(Math.min(100, (window.scrollY / max) * 100)) : 100;
      readingLabels.forEach((el) => { el.textContent = `${pct}%`; });
    };
    window.addEventListener("scroll", updateReading, { passive: true });
    updateReading();
  }
})();

/* v3.2 — missão prática + laboratório rápido (simulação, sem Django no navegador) */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const readJson = (key, fallback) => {
    try { const v = JSON.parse(localStorage.getItem(key) || "null"); return v ?? fallback; }
    catch (_) { return fallback; }
  };
  const writeJson = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (_) { return false; } };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

  /* Checks da missão, salvos por capítulo neste navegador */
  $$("[data-mission-check]").forEach((box) => {
    const slug = box.dataset.missionCheck;
    const key = `guia-django-missao-${slug}`;
    const boxes = $$(`[data-mission-check="${slug}"]`);
    let saved = readJson(key, []);
    if (!Array.isArray(saved)) saved = [];
    boxes.forEach((item, i) => { item.checked = saved[i] === true; });
    const render = (save = true) => {
      const state = boxes.map((item) => item.checked);
      const savedOk = save ? writeJson(key, state) : true;
      const done = state.filter(Boolean).length;
      $$(`[data-mission-count="${slug}"]`).forEach((el) => { el.textContent = `${done} de ${boxes.length}`; });
      $$(`[data-mission-bar="${slug}"]`).forEach((bar) => {
        bar.setAttribute("aria-valuenow", String(done));
        const fill = bar.querySelector("span");
        if (fill) fill.style.width = `${boxes.length ? (done / boxes.length) * 100 : 0}%`;
      });
      if (!savedOk) {
        $$(`[data-mission-status="${slug}"]`).forEach((el) => {
          el.textContent = "Não consegui salvar os checks neste navegador. O progresso pode sumir ao recarregar.";
        });
      }
      boxes.forEach((item) => item.closest("li")?.classList.toggle("is-checked", item.checked));
    };
    if (!box.dataset.missionBound) {
      boxes.forEach((item) => item.addEventListener("change", () => render()));
      boxes.forEach((item) => { item.dataset.missionBound = "1"; });
      window.addEventListener("storage", (event) => {
        if (event.key !== key) return;
        let next = [];
        try { next = JSON.parse(event.newValue || "[]"); } catch (_) { next = []; }
        boxes.forEach((item, i) => { item.checked = Array.isArray(next) && next[i] === true; });
        render(false);
      });
    }
    render(false);
  });

  /* Laboratório rápido: regras pequenas e explícitas, sem eval e sem servidor */
  const labResult = (title, body, tone = "info") =>
    `<p class="lab-result-kicker">${esc(title)}</p><div class="lab-result lab-result-${tone}">${body}</div>`;

  const runLab = (lab) => {
    const kind = lab.dataset.lab;
    const out = $("[data-lab-output]", lab);
    if (!out) return;
    const field = (name) => $(`[data-lab-field="${name}"]`, lab);
    const val = (name) => field(name)?.value ?? "";
    const checked = (name) => Boolean(field(name)?.checked);

    if (kind === "flow") {
      const order = [val("a"), val("b"), val("c"), val("d")];
      const expected = ["Vídeo do IF Goiano", "Material", "Guia", "VS Code"];
      if (order.some((item) => !item)) {
        out.innerHTML = labResult("Complete o fluxo", "<p>Escolha os quatro passos. A ideia é não pular direto para o código sem assimilar a adaptação.</p>");
      } else if (order.join("|") === expected.join("|")) {
        out.innerHTML = labResult("Fluxo fechado", "<p><strong>Vídeo → material → guia → VS Code.</strong> É esse o conceito: o guia traduz, você programa.</p>", "success");
      } else {
        out.innerHTML = labResult("Quase", `<p>Você montou: <strong>${esc(order.join(" → "))}</strong>.</p><p>O fluxo do guia é <strong>vídeo → material → guia → VS Code</strong>.</p>`, "warning");
      }
      return;
    }

    if (kind === "command") {
      const map = {
        check: ["Checagem do projeto", "<p>Esperado: <code>System check identified no issues</code>. Se aparecer erro, ele aponta arquivo e linha.</p>", "success"],
        run: ["Servidor local", "<p>Esperado: endereço <code>http://127.0.0.1:8000/</code> no terminal. O terminal fica ocupado; <code>Ctrl+C</code> para.</p>", "success"],
        migrate: ["Banco atualizado", "<p>Esperado: migrações aplicadas ou <code>No migrations to apply</code>. Isso mexe no banco local do projeto.</p>", "info"],
        pip: ["Cuidado", "<p>Instalar solto pode pegar versão errada. Prefira o <code>requirements.txt</code> do projeto/guia, dentro da <code>.venv</code>.</p>", "warning"],
      };
      const [title, body, tone] = map[val("command")] || map.check;
      out.innerHTML = labResult(title, body, tone);
      return;
    }

    if (kind === "route") {
      const raw = (val("path").trim() || "/").split(/[?#]/)[0];
      let path = raw.startsWith("/") ? raw : `/${raw}`;
      if (path.length > 1 && !path.endsWith("/")) path += "/";
      let view = null;
      if (path === "/") view = "home";
      else if (/^\/cursos\/\d+\/$/.test(path)) view = "curso_detalhe";
      else if (path === "/buscar/") view = "buscar";
      else if (path.startsWith("/admin/")) view = "admin do Django";
      else if (path === "/cadastro/") view = "cadastrar";
      else if (path === "/entrar/" || path === "/login/") view = "entrar";
      out.innerHTML = view
        ? labResult("Rota encontrada", `<p><code>${esc(path)}</code> chamaria a view <strong>${esc(view)}</strong> neste mapa simplificado.</p><p>No projeto real, quem decide é o <code>urls.py</code>.</p>`, "success")
        : labResult("404 neste mapa", `<p><code>${esc(path)}</code> não casa com nenhuma rota simulada.</p><p>Confira barra final, nome da rota e <code>include()</code> no VS Code.</p>`, "warning");
      return;
    }

    if (kind === "template") {
      const name = val("name");
      const filter = val("filter");
      let result = name;
      if (filter === "title") result = name.toLowerCase().replace(/(^|[\s-])\S/g, (m) => m.toUpperCase());
      if (filter === "upper") result = name.toUpperCase();
      if (filter === "lower") result = name.toLowerCase();
      if (filter === "length") result = String([...name].length);
      if (filter === "default") result = name.trim() ? name : "aluno";
      out.innerHTML = labResult("Saída simulada",
        `<p><code>{{ nome|${esc(filter === "default" ? 'default:"aluno"' : filter)} }}</code></p><p class="lab-big">${esc(result || "(vazio)")}</p><p>É leitura de template, não renderização do Django.</p>`,
        "success");
      return;
    }

    if (kind === "csrf") {
      const method = val("method");
      const csrf = checked("csrf");
      const password = checked("password");
      if (method === "GET" && password) {
        out.innerHTML = labResult("Não faça isso", "<p>Senha por <strong>GET</strong> vai para a URL e histórico. Login/cadastro é <strong>POST</strong>.</p>", "danger");
      } else if (method === "POST" && !csrf) {
        out.innerHTML = labResult("403 Forbidden", "<p>POST sem <code>{% csrf_token %}</code> é barrado pelo Django. É proteção, não bug.</p>", "danger");
      } else if (method === "POST") {
        out.innerHTML = labResult("Envio aceito na simulação", "<p>POST com token CSRF passa da barreira. A view ainda precisa validar os dados.</p>", "success");
      } else {
        out.innerHTML = labResult("GET de leitura", "<p>GET serve para buscar/ler, como a busca de cursos. Não use para salvar nem apagar.</p>", "info");
      }
      return;
    }

    if (kind === "enroll") {
      const logged = checked("logged");
      const active = checked("active");
      const enrolled = checked("enrolled");
      let title = "Botão da tela";
      let body = "";
      let tone = "info";
      if (!logged) { body = "<p>Mostrar <strong>Entrar para se matricular</strong>. Dashboard e matrícula pedem login.</p>"; tone = "warning"; }
      else if (enrolled) { body = "<p>Mostrar <strong>Você já está matriculado</strong> e opção de desmatricular por POST com confirmação.</p>"; tone = "success"; }
      else if (!active) { body = "<p>Curso inativo não entra na lista pública. Detalhe tende a 404 para quem não está matriculado.</p>"; tone = "warning"; }
      else { body = "<p>Mostrar <strong>Matricular-se</strong>. Ao salvar, impedir duplicidade também no banco.</p>"; tone = "success"; }
      out.innerHTML = labResult(title, body, tone);
      return;
    }

    if (kind === "decision") {
      const map = {
        ambientacao: ["Serve bem", "<p>Para ambientação em Django/VS Code, o curso com o guia cumpre o papel.</p>", "success"],
        suap: ["Ajuda a entender", "<p>Dá base de Django, Admin, auth e modelos. Não revela versão interna nem regras do SUAP.</p>", "info"],
        producao: ["Não basta sozinho", "<p>Produção pede deploy, segurança, testes, logs e processo da equipe. O curso é começo, não teto.</p>", "warning"],
        certificado: ["Confira a regra", "<p>Certificado depende da plataforma do IF Goiano, nota e pesquisa. O guia não emite certificado.</p>", "warning"],
      };
      const [title, body, tone] = map[val("goal")] || map.ambientacao;
      out.innerHTML = labResult(title, body, tone);
      return;
    }

    if (kind === "error") {
      const map = {
        "NoReverseMatch": ["Rota nomeada não encontrada", "<p>Confira <code>name=</code> no <code>urls.py</code>, namespace e parâmetros do <code>{% url %}</code>.</p>"],
        "TemplateDoesNotExist": ["Template não achado", "<p>Confira pasta, nome do arquivo e caminho passado ao <code>render()</code>.</p>"],
        "403 Forbidden": ["Provável CSRF", "<p>Formulário POST precisa de <code>{% csrf_token %}</code>. Logout e exclusão também são POST.</p>"],
        "ExecutionPolicy": ["PowerShell bloqueou script", "<p>Libere uma vez para o usuário atual e ative a <code>.venv</code> de novo.</p>"],
        "ModuleNotFoundError": ["Pacote fora da .venv", "<p>Confira <code>(.venv)</code> no terminal e instale pelo <code>requirements.txt</code>.</p>"],
      };
      const [title, body] = map[val("error")] || map.NoReverseMatch;
      out.innerHTML = labResult(title, body, "warning");
    }
  };

  $$("[data-lab]").forEach((lab) => {
    let labTimer = 0;
    $$("[data-lab-field]", lab).forEach((field) => {
      const eventName = field.type === "text" ? "input" : "change";
      field.addEventListener(eventName, () => {
        clearTimeout(labTimer);
        labTimer = setTimeout(() => runLab(lab), field.type === "text" ? 250 : 0);
      });
    });
    runLab(lab);
  });
})();

/* v3.3 — missão como pré-requisito para concluir + progresso em três escalas */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const readJson = (key, fallback) => {
    try { const v = JSON.parse(localStorage.getItem(key) || "null"); return v ?? fallback; }
    catch (_) { return fallback; }
  };
  const writeJson = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (_) { return false; } };
  const missionTotals = {
    "comecando": 4, "ambiente": 4, "modulos-1-a-3": 5,
    "modulo-4-partes-1-a-3": 5, "modulo-4-partes-4-a-7": 5,
    "modulo-4-partes-8-a-11": 5, "avaliacao-e-suap": 4, "adaptacoes-e-erros": 4,
  };

  const renderCheckpointsTotal = () => {
    let doneChecks = 0;
    let totalChecks = 0;
    Object.entries(missionTotals).forEach(([slug, total]) => {
      totalChecks += total;
      const saved = readJson(`guia-django-missao-${slug}`, []);
      if (Array.isArray(saved)) doneChecks += saved.slice(0, total).filter((item) => item === true).length;
    });
    $$("[data-checkpoints-total]").forEach((el) => {
      el.textContent = `${doneChecks} de ${totalChecks} checks de missão`;
    });
  };

  const syncGate = (slug) => {
    const boxes = $$(`[data-mission-check="${slug}"]`);
    if (!boxes.length) return;
    const checksDone = boxes.every((box) => box.checked);
    const worked = readJson(`guia-django-missao-funcionou-${slug}`, "");
    const ready = checksDone && worked === "sim";
    const doneSaved = readJson("guia-django-concluidos", []);
    const alreadyDone = Array.isArray(doneSaved) && doneSaved.includes(slug);

    $$(`[data-mission-worked="${slug}"]`).forEach((radio) => {
      radio.checked = radio.value === worked;
    });
    $$(`[data-mission-unlock="${slug}"]`).forEach((panel) => {
      panel.hidden = worked !== "nao";
    });
    $$(`[data-done-toggle="${slug}"]`).forEach((btn) => {
      const enabled = ready || alreadyDone;
      btn.disabled = false;
      btn.setAttribute("aria-disabled", String(!enabled));
      btn.setAttribute("aria-describedby", `missao-status-${slug}`);
      btn.title = enabled
        ? (alreadyDone ? "Desmarcar capítulo concluído" : "Marcar capítulo como concluído")
        : "Complete os checks da missão e marque “Funcionou” para concluir";
      btn.classList.toggle("is-gated", !enabled);
    });
    $$(`[data-mission-status="${slug}"]`).forEach((el) => {
      if (alreadyDone) el.textContent = "Capítulo concluído. Você pode desmarcar para revisar; a missão continua salva.";
      else if (ready) el.textContent = "Missão completa e código funcionando. Agora dá para concluir o capítulo.";
      else if (worked === "nao") el.textContent = "Ainda não funcionou: use o caminho de destrave. Ler e navegar continua livre; concluir espera a missão.";
      else if (checksDone) el.textContent = "Checks feitos. Falta declarar: seu código funcionou?";
      else el.textContent = "Para concluir o capítulo: checks essenciais + “Funcionou”. Ler e navegar continua livre.";
    });
    renderCheckpointsTotal();
  };

  Object.keys(missionTotals).forEach((slug) => {
    $$(`[data-mission-check="${slug}"]`).forEach((box) =>
      box.addEventListener("change", () => setTimeout(() => syncGate(slug), 0)));
    $$(`[data-mission-worked="${slug}"]`).forEach((radio) =>
      radio.addEventListener("change", () => {
        if (radio.checked) writeJson(`guia-django-missao-funcionou-${slug}`, radio.value);
        syncGate(slug);
      }));
    $$(`[data-done-toggle="${slug}"]`).forEach((btn) =>
      btn.addEventListener("click", () => setTimeout(() => syncGate(slug), 0)));

    const codeField = $(`[data-mission-code="${slug}"]`);
    if (codeField) {
      const key = `guia-django-missao-codigo-${slug}`;
      try { codeField.value = localStorage.getItem(key) || ""; } catch (_) {}
      let timer = 0;
      const note = codeField.closest(".mission-code")?.querySelector("p");
      const save = () => {
        let saved = true;
        try { localStorage.setItem(key, codeField.value); } catch (_) { saved = false; }
        if (note && !saved) note.textContent = "Não consegui salvar neste navegador. Copie seu código antes de sair da página.";
      };
      window.addEventListener("storage", (event) => {
        if (event.key === key && document.activeElement !== codeField) codeField.value = event.newValue || "";
      });
      codeField.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(save, 350); });
      codeField.addEventListener("blur", save);
      document.addEventListener("visibilitychange", () => {
        if (document.visibilityState === "hidden") save();
      });
    }
    syncGate(slug);
  });
  renderCheckpointsTotal();
  window.addEventListener("storage", () => {
    Object.keys(missionTotals).forEach(syncGate);
    renderCheckpointsTotal();
  });

  /* Busca também por Ctrl/⌘+K, além de / */
  document.addEventListener("keydown", (event) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "") || document.activeElement?.isContentEditable;
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k" && !typing) {
      event.preventDefault();
      const input = $("#busca");
      input?.focus();
      input?.select();
    }
  });
})();

/* v4 — acessibilidade, meu progresso (exportar/importar), minigames e certificado.
   Sem conta e sem e-mail: tudo fica neste navegador, em chaves guia-django-*. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const readJson = (key, fallback) => {
    try { const v = JSON.parse(localStorage.getItem(key) || "null"); return v ?? fallback; }
    catch (_) { return fallback; }
  };
  const writeJson = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (_) { return false; } };

  /* Preferências: texto maior e reduzir movimento */
  const PREF_KEY = "guia-django-preferencias-v4";
  const prefs = readJson(PREF_KEY, {});
  const applyPrefs = () => {
    if (prefs.textoGrande) document.documentElement.dataset.texto = "grande";
    else delete document.documentElement.dataset.texto;
    if (prefs.reduzirMovimento) document.documentElement.dataset.movimento = "reduzido";
    else delete document.documentElement.dataset.movimento;
    document.documentElement.dataset.paleta = prefs.paleta || "azul";
    const favCores = {azul:["#0b2e5c","#bcd6ff","#fdb022"],verde:["#0c3c26","#b8f1cc","#f2c14e"],roxo:["#2e1065","#ddd6fe","#fbbf24"],laranja:["#7c2d12","#fed7aa","#93c5fd"],rosa:["#4c0519","#fecdd3","#93c5fd"],turquesa:["#042f2e","#99f6e4","#fbbf24"],dourado:["#451a03","#fde68a","#93c5fd"],grafite:["#101828","#eaecf0","#fdb022"]};
    const fc = favCores[prefs.paleta || "azul"] || favCores.azul;
    const favSvg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 45 45'><rect x='1' y='1' width='43' height='43' rx='9' fill='" + fc[0] + "'/><g fill='" + fc[1] + "'><rect x='7' y='7' width='9.5' height='9.5' rx='2'/><rect x='18' y='7' width='9.5' height='9.5' rx='2'/><rect x='7' y='18' width='9.5' height='9.5' rx='2'/><rect x='29' y='18' width='9.5' height='9.5' rx='2'/><rect x='7' y='29' width='9.5' height='9.5' rx='2'/><rect x='18' y='29' width='9.5' height='9.5' rx='2'/><rect x='29' y='29' width='9.5' height='9.5' rx='2'/></g><circle cx='33.8' cy='11.8' r='4.8' fill='" + fc[2] + "'/></svg>";
    document.querySelectorAll('link[rel="icon"]').forEach((l) => { l.href = "data:image/svg+xml," + encodeURIComponent(favSvg); });
    $$("[data-palette-option]").forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.paletteOption === (prefs.paleta || "azul"))));
    $("[data-pref-texto]")?.setAttribute("aria-pressed", String(Boolean(prefs.textoGrande)));
    $("[data-pref-movimento]")?.setAttribute("aria-pressed", String(Boolean(prefs.reduzirMovimento)));
  };
  $("[data-pref-texto]")?.addEventListener("click", () => {
    prefs.textoGrande = !prefs.textoGrande; writeJson(PREF_KEY, prefs); applyPrefs();
  });
  $("[data-pref-movimento]")?.addEventListener("click", () => {
    prefs.reduzirMovimento = !prefs.reduzirMovimento; writeJson(PREF_KEY, prefs); applyPrefs();
  });
  const palettePanel = $("[data-palette-panel]");
  const paletteToggle = $("[data-palette-toggle]");
  const closePalette = () => { if (palettePanel) palettePanel.hidden = true;
    paletteToggle?.setAttribute("aria-expanded", "false"); };
  paletteToggle?.addEventListener("click", () => {
    const open = palettePanel.hidden;
    palettePanel.hidden = !open;
    paletteToggle.setAttribute("aria-expanded", String(open));
  });
  $$("[data-palette-option]").forEach((b) => b.addEventListener("click", () => {
    prefs.paleta = b.dataset.paletteOption; writeJson(PREF_KEY, prefs); applyPrefs(); closePalette();
  }));
  document.addEventListener("click", (e) => {
    if (palettePanel && !palettePanel.hidden && !e.target.closest(".palette-wrap")) closePalette();
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closePalette(); });
  applyPrefs();

  /* Exportar / importar progresso (formato versionado, só chaves do guia) */
  const status = $("[data-progress-tools-status]");
  const say = (msg) => { if (status) status.textContent = msg; };
  $("[data-export-progress]")?.addEventListener("click", () => {
    const dados = {};
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key && key.startsWith("guia-django-")) dados[key] = localStorage.getItem(key);
    }
    const payload = { formato: "guia-django-progresso", versao: 4, exportadoEm: new Date().toISOString(), dados };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "progresso-guia-django.json";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    say(`Progresso exportado (${Object.keys(dados).length} itens). Guarde o arquivo; ele não contém senha nem e-mail.`);
  });
  $("[data-import-progress]")?.addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    if (file.size > 512 * 1024) { say("Arquivo grande demais para ser progresso do guia. Nada foi importado."); return; }
    let payload;
    try { payload = JSON.parse(await file.text()); } catch (_) { payload = null; }
    const dados = payload && payload.formato === "guia-django-progresso" && payload.dados && typeof payload.dados === "object"
      ? payload.dados : null;
    if (!dados) { say("Arquivo de progresso inválido. Nada foi importado."); return; }
    let imported = 0;
    Object.entries(dados).forEach(([key, value]) => {
      if (!key.startsWith("guia-django-") || typeof value !== "string") return;
      try { localStorage.setItem(key, value); imported++; } catch (_) {}
    });
    if (!imported) { say("Nenhum item do guia encontrado no arquivo. Nada foi importado."); return; }
    say(`Progresso importado (${imported} itens). Recarregando para aplicar…`);
    setTimeout(() => window.location.reload(), 700);
  });

  /* Minigames de revisão + XP discreto (uma vez por jogo) */
  const XP_KEY = "guia-django-minigames-v4";
  const xpState = readJson(XP_KEY, {});
  const totalXp = () => Object.values(xpState).reduce((sum, v) => sum + (Number(v) || 0), 0);
  const renderXp = () => $$("[data-xp-total]").forEach((el) => { el.textContent = `${totalXp()} XP`; });
  const award = (card) => {
    const id = card.dataset.game;
    const xp = Number(card.dataset.gameXp) || 0;
    const label = $("[data-game-xp-label]", card);
    if (xpState[id]) { if (label) label.textContent = `✓ ${xp} XP`; return; }
    xpState[id] = xp;
    writeJson(XP_KEY, xpState);
    if (label) label.textContent = `✓ +${xp} XP`;
    renderXp();
  };
  const gameStatus = (card, msg) => { const el = $("[data-game-status]", card); if (el) el.textContent = msg; };

  $$("[data-game]").forEach((card) => {
    const type = card.dataset.gameType;
    if (xpState[card.dataset.game]) {
      const label = $("[data-game-xp-label]", card);
      if (label) label.textContent = `✓ ${Number(card.dataset.gameXp) || 0} XP`;
      gameStatus(card, "Jogo já fechado. Pode refazer para revisar; o XP não duplica.");
    }
    if (type === "flashcards") {
      const buttons = $$("[data-flashcard]", card);
      const flipped = new Set();
      buttons.forEach((btn, i) => btn.addEventListener("click", () => {
        const back = $(".flashcard-back", btn);
        const front = $(".flashcard-front", btn);
        const show = back.hidden;
        back.hidden = !show; front.hidden = show;
        btn.setAttribute("aria-expanded", String(show));
        if (show) flipped.add(i);
        if (flipped.size === buttons.length) { award(card); gameStatus(card, "Todos os cartões virados. Revisão fechada."); }
        else gameStatus(card, `${flipped.size} de ${buttons.length} cartões virados.`);
      }));
    }
    if (type === "quiz") {
      const options = $$("[data-quiz-option]", card);
      options.forEach((btn) => btn.addEventListener("click", () => {
        const correct = btn.dataset.correct === "1";
        options.forEach((o) => { o.classList.remove("is-wrong"); });
        if (correct) {
          options.forEach((o) => { o.disabled = true; if (o.dataset.correct === "1") o.classList.add("is-correct"); });
          const fb = $("[data-feedback-certo]", card); if (fb) fb.hidden = false;
          const fe = $("[data-feedback-errado]", card); if (fe) fe.hidden = true;
          award(card); gameStatus(card, "Acertou. Revisão fechada.");
        } else {
          btn.classList.add("is-wrong");
          const fe = $("[data-feedback-errado]", card); if (fe) fe.hidden = false;
          gameStatus(card, "Ainda não. Leia a dica e tente outra opção — errar aqui não pune.");
        }
      }));
    }
    if (type === "caca-erro") {
      const list = $("[data-error-lines]", card);
      const correctLine = Number(list?.dataset.correctLine);
      $$("[data-error-line]", card).forEach((btn) => btn.addEventListener("click", () => {
        if (Number(btn.dataset.errorLine) === correctLine) {
          btn.classList.add("is-correct");
          $$("[data-error-line]", card).forEach((b) => { b.disabled = true; });
          const fb = $("[data-feedback-certo]", card); if (fb) fb.hidden = false;
          const fe = $("[data-feedback-errado]", card); if (fe) fe.hidden = true;
          award(card); gameStatus(card, "Achou o erro. Revisão fechada.");
        } else {
          btn.classList.add("is-wrong");
          const fe = $("[data-feedback-errado]", card); if (fe) fe.hidden = false;
          gameStatus(card, "Essa linha está ok. Procure a que quebra a regra do capítulo.");
        }
      }));
    }
    if (type === "ordenar") {
      const list = $("[data-order-list]", card);
      const move = (item, dir) => {
        if (!list || !item) return;
        if (dir < 0 && item.previousElementSibling) list.insertBefore(item, item.previousElementSibling);
        if (dir > 0 && item.nextElementSibling) list.insertBefore(item.nextElementSibling, item);
        const btn = $(dir < 0 ? "[data-order-up]" : "[data-order-down]", item);
        btn?.focus();
      };
      $$("[data-order-item]", card).forEach((item) => {
        $("[data-order-up]", item)?.addEventListener("click", () => move(item, -1));
        $("[data-order-down]", item)?.addEventListener("click", () => move(item, 1));
      });
      $("[data-order-check]", card)?.addEventListener("click", () => {
        const order = $$("[data-order-item]", card).map((item) => Number(item.dataset.orderItem));
        const ok = order.every((v, i) => v === i);
        if (ok) { award(card); gameStatus(card, "Ordem certa. Revisão fechada."); }
        else gameStatus(card, "Ainda não é essa ordem. Pense no que precisa existir antes do próximo passo e tente de novo.");
      });
    }
  });
  renderXp();

  /* Certificado simbólico (8/8, nome opcional só neste navegador) */
  const certStatus = $("[data-cert-status]");
  if (certStatus) {
    const chapterIds = ["comecando", "ambiente", "modulos-1-a-3", "modulo-4-partes-1-a-3",
      "modulo-4-partes-4-a-7", "modulo-4-partes-8-a-11", "avaliacao-e-suap", "adaptacoes-e-erros"];
    const saved = readJson("guia-django-concluidos", []);
    const done = new Set(Array.isArray(saved) ? saved.filter((id) => chapterIds.includes(id)) : []);
    const complete = done.size === chapterIds.length;
    const title = $("[data-cert-title]");
    const count = $("[data-cert-count]");
    const date = $("[data-cert-date]");
    const person = $("[data-cert-person]");
    const nameInput = $("[data-cert-name]");
    const printBtn = $("[data-cert-print]");
    if (count) count.textContent = `${done.size} de ${chapterIds.length} capítulos concluídos`;
    if (date) date.textContent = new Date().toLocaleDateString("pt-BR", { day: "numeric", month: "long", year: "numeric" });
    try { nameInput.value = localStorage.getItem("guia-django-certificado-nome") || ""; } catch (_) {}
    const syncName = () => { if (person) person.textContent = nameInput.value.trim() || "Seu nome aqui"; };
    nameInput?.addEventListener("input", () => {
      syncName();
      try { localStorage.setItem("guia-django-certificado-nome", nameInput.value); } catch (_) {}
    });
    syncName();
    if (complete) {
      if (title) title.textContent = "Você concluiu os 8 capítulos";
      certStatus.textContent = "Trilha completa neste navegador. Escreva seu nome (opcional) e imprima ou salve em PDF a lembrança abaixo.";
      if (printBtn) printBtn.disabled = false;
    } else {
      if (title) title.textContent = `Certificado ainda bloqueado — ${done.size} de ${chapterIds.length}`;
      certStatus.textContent = "A prévia fica aqui. Ao concluir os 8 capítulos (missão + “Funcionou” em cada um), o botão de imprimir libera. A leitura continua livre.";
      $("[data-cert-card]")?.classList.add("is-preview");
    }
    printBtn?.addEventListener("click", () => window.print());
  }

  /* Leitura por passos: fatia o capítulo pelas seções (h2, ou h3 se faltar h2) */
  const stepsContent = $("[data-steps-content]");
  if (stepsContent) {
    const kids = [...stepsContent.children];
    const splitTag = "H2,H3";
    const groups = [];
    let current = null;
    kids.forEach((el) => {
      if (el.matches(splitTag) || !current) {
        current = document.createElement("section");
        current.className = "step";
        groups.push(current);
      }
      current.appendChild(el);
    });
    // Passo inicial só com intro curta funde com o seguinte se for muito pequeno
    if (groups.length > 1 && groups[0].textContent.trim().length < 120 && groups[0].querySelector("h2,h3") === null) {
      while (groups[0].firstChild) groups[1].prepend(groups[0].lastChild);
      groups.shift();
    }
    groups.forEach((g, i) => { g.dataset.stepIndex = String(i); stepsContent.appendChild(g); });
    const total = groups.length;
    const indicator = $("[data-steps-indicator]");
    const nav = $("[data-steps-nav]");
    const toggle = $("[data-steps-toggle]");
    const prevBtn = $("[data-step-prev]");
    const nextBtn = $("[data-step-next]");
    const okBtn = $("[data-step-ok]");
    const errBtn = $("[data-step-error]");
    let mode = prefs.modoLeitura === "corrida" ? "corrida" : "passos";
    let index = 0;
    const stepOfHash = () => {
      if (!location.hash) return -1;
      let id; try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return -1; }
      const el = document.getElementById(id);
      const step = el?.closest(".step");
      return step ? Number(step.dataset.stepIndex) : -1;
    };
    const render = (scroll = false) => {
      const passos = mode === "passos" && total > 1;
      groups.forEach((g, i) => { g.hidden = passos && i !== index; });
      if (nav) nav.hidden = !passos;
      if (indicator) indicator.textContent = passos ? `Passo ${index + 1} de ${total}` : "Capítulo inteiro";
      if (toggle) {
        toggle.textContent = passos ? "Ver capítulo inteiro" : "Ler por passos";
        toggle.setAttribute("aria-pressed", String(passos));
      }
      if (prevBtn) prevBtn.disabled = index === 0;
      if (nextBtn) nextBtn.disabled = index === total - 1;
      if (okBtn) okBtn.textContent = index === total - 1 ? "Deu certo — ir à missão" : "Deu certo";
      document.body.classList.toggle("steps-mode", passos);
      if (scroll) $("[data-steps-bar]")?.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
    };
    const go = (i, scroll = true) => { index = Math.min(total - 1, Math.max(0, i)); render(scroll); };
    prevBtn?.addEventListener("click", () => go(index - 1));
    nextBtn?.addEventListener("click", () => go(index + 1));
    okBtn?.addEventListener("click", () => {
      if (index < total - 1) go(index + 1);
      else document.getElementById("missao-pratica")?.scrollIntoView({ behavior: scrollBehavior() });
    });
    errBtn?.addEventListener("click", () => {
      const help = groups.findIndex((g) => /se der errado|erros/i.test(g.querySelector("h2,h3")?.textContent || ""));
      if (help >= 0 && help !== index) { go(help); return; }
      window.location.href = "adaptacoes-e-erros.html#10-apêndice-de-erros-rápidos";
    });
    toggle?.addEventListener("click", () => {
      mode = mode === "passos" ? "corrida" : "passos";
      prefs.modoLeitura = mode; writeJson(PREF_KEY, prefs);
      render(true);
    });
    document.addEventListener("keydown", (e) => {
      if (mode !== "passos" || e.altKey || e.ctrlKey || e.metaKey) return;
      if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "")) return;
      if (e.key === "ArrowRight") go(index + 1);
      if (e.key === "ArrowLeft") go(index - 1);
    });
    const fromHash = stepOfHash();
    if (fromHash >= 0) index = fromHash;
    window.addEventListener("hashchange", () => {
      const i = stepOfHash();
      if (i >= 0 && mode === "passos") { index = i; render(false); }
    });
    render(false);
    if (fromHash >= 0) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  }
})();
