(function () {
  var root = document.documentElement;
  root.classList.remove("no-js");
  root.classList.add("js");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* roda trabalho não essencial depois do carregamento, quando o navegador estiver livre */
  function later(fn) {
    var go = function () { ("requestIdleCallback" in window) ? requestIdleCallback(fn, { timeout: 2500 }) : setTimeout(fn, 600); };
    if (document.readyState === "complete") go(); else window.addEventListener("load", go, { once: true });
  }
  var hasIO = "IntersectionObserver" in window;

  /* Cabeçalho e menu */
  var header = document.querySelector(".header");
  var btn = document.querySelector(".menu-btn");
  var nav = document.querySelector(".mobile-nav");
  var sticky = document.querySelector(".sticky-cta");
  var formInView = false;

  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 12);
    if (sticky) {
      var menuOpen = nav && nav.classList.contains("is-open");
      sticky.classList.toggle("is-on", window.scrollY > 520 && !formInView && !menuOpen);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });

  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
      document.body.style.overflow = open ? "hidden" : "";
      onScroll();
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        nav.classList.remove("is-open");
        btn.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
        onScroll();
      }
    });
  }

  /* Título: divide em palavras para a entrada */
  document.querySelectorAll("[data-split]").forEach(function (el) {
    el.setAttribute("aria-label", el.textContent.replace(/\s+/g, " ").trim());
    var i = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
            var w = document.createElement("span");
            w.className = "w";
            w.setAttribute("aria-hidden", "true");
            var s = document.createElement("span");
            s.textContent = part;
            s.style.setProperty("--i", i++);
            w.appendChild(s);
            frag.appendChild(w);
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1) { walk(n); }
      });
    })(el);
    el.classList.add("is-split");
    setTimeout(function () { el.classList.add("is-in"); }, 40);
  });

  /* Contadores */
  function countUp(el) {
    var target = parseInt(el.getAttribute("data-count"), 10);
    if (reduce || !target || document.hidden) { el.textContent = target; return; }
    var start = null, dur = 1400;
    el.textContent = "0";
    function step(t) {
      if (start === null) start = t;
      var p = Math.min((t - start) / dur, 1);
      el.textContent = Math.round(target * (1 - Math.pow(1 - p, 4)));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
    setTimeout(function () { el.textContent = target; }, dur + 400);
  }

  /* Entradas */
  var items = document.querySelectorAll(".reveal");
  var counts = document.querySelectorAll("[data-count]");
  if (hasIO) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });

    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { countUp(en.target); cio.unobserve(en.target); }
      });
    }, { threshold: 0.6 });
    counts.forEach(function (el) { cio.observe(el); });

    /* Animações em laço só rodam com o bloco na tela */
    var lio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        en.target.classList.toggle("is-live", en.isIntersecting);
        /* vídeos de fundo só tocam na tela e nunca com movimento reduzido */
        var v = en.target.querySelector("video");
        if (v && !reduce) { if (en.isIntersecting) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); }
      });
    }, { rootMargin: "80px 0px" });
    document.querySelectorAll("[data-live]").forEach(function (el) { lio.observe(el); });

    /* SVGs animados (funil vazando): param fora da tela e com movimento reduzido */
    document.querySelectorAll(".leak svg, .sol__art svg").forEach(function (svg) {
      if (!svg.pauseAnimations) return;
      if (reduce) { svg.setCurrentTime(2.4); svg.pauseAnimations(); return; }
      svg.pauseAnimations();
      new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) svg.unpauseAnimations(); else svg.pauseAnimations();
      }, { rootMargin: "80px 0px" }).observe(svg);
    });

    var form = document.getElementById("aplicacao");
    if (form && sticky) {
      new IntersectionObserver(function (entries) {
        formInView = entries[0].isIntersecting;
        onScroll();
      }, { threshold: 0.15 }).observe(form);
    }
  } else {
    items.forEach(function (el) { el.classList.add("is-in"); });
  }
  onScroll();

  /* libera as animações do hero só depois do carregamento */
  later(function () { root.classList.add("is-ready"); });

  /* Faixa de clientes: montada depois do carregamento, fora do caminho crítico */
  if (!reduce) later(function () {
    document.querySelectorAll("[data-marquee]").forEach(function (m) {
      var track = m.querySelector(".marquee__track");
      if (!track) return;
      var set = Array.prototype.slice.call(track.children);
      m.classList.add("is-loop");
      var setW = track.scrollWidth;
      if (!setW) { m.classList.remove("is-loop"); return; }
      /* repete o conjunto até cobrir a tela mais uma volta inteira */
      var copies = Math.ceil(Math.max(window.innerWidth, 1600) / setW) + 1;
      for (var k = 0; k < copies; k++) {
        set.forEach(function (c) {
          var copy = c.cloneNode(true);
          copy.setAttribute("aria-hidden", "true");
          track.appendChild(copy);
        });
      }
      track.style.setProperty("--shift", "-" + setW + "px");
      track.style.animationDuration = Math.round(setW / 34) + "s";
    });
  });

  /* Telas da Central: desenhadas em 1040 px e reduzidas para caber, como um print */
  var shots = document.querySelectorAll("[data-shot]");
  function fitShot(shot) {
    var w = shot.clientWidth;
    if (w) shot.style.setProperty("--s", (w / 1040).toFixed(4));
  }
  if ("ResizeObserver" in window) {
    var ro = new ResizeObserver(function (entries) { entries.forEach(function (en) { fitShot(en.target); }); });
    shots.forEach(function (s) { ro.observe(s); });
  } else {
    later(function () { shots.forEach(fitShot); });
    window.addEventListener("resize", function () { shots.forEach(fitShot); });
  }

  /* Painéis vivos das ferramentas: só rodam com a aba aberta e a seção na tela */
  function panelOn(el) {
    var panel = el.closest(".tools__panel"), box = el.closest(".tools");
    return panel && panel.classList.contains("is-active") && box && box.classList.contains("is-live") && !document.hidden;
  }

  /* Equipe de agentes: cada um troca de tarefa no próprio ritmo e o registro cresce */
  document.querySelectorAll("[data-crew]").forEach(function (crew) {
    var cards = Array.prototype.slice.call(crew.querySelectorAll(".crew__card"));
    var log = crew.parentNode.querySelector("[data-crew-log]");
    var clock = 14 * 60 + 2;
    cards.forEach(function (card, i) {
      var taskEl = card.querySelector(".crew__task");
      var nEl = card.querySelector(".crew__n");
      var name = card.querySelector("b").textContent;
      var tasks = taskEl.getAttribute("data-tasks").split("|");
      var k = 0, n = parseInt(nEl.getAttribute("data-n"), 10);
      var period = 3200 + i * 650;
      card.style.setProperty("--period", period + "ms");
      if (reduce) return;
      setInterval(function () {
        if (!panelOn(crew)) return;
        k = (k + 1) % tasks.length;
        card.classList.remove("is-tick"); void card.offsetWidth; card.classList.add("is-tick");
        taskEl.textContent = tasks[k];
        nEl.textContent = ++n;
        if (log && i % 2 === 0) {
          clock++;
          var li = document.createElement("li");
          var t = document.createElement("time");
          t.textContent = Math.floor(clock / 60) + ":" + ("0" + (clock % 60)).slice(-2);
          li.appendChild(t);
          li.appendChild(document.createTextNode(name + ": " + tasks[(k + tasks.length - 1) % tasks.length].toLowerCase()));
          log.insertBefore(li, log.firstChild);
          while (log.children.length > 3) log.removeChild(log.lastChild);
        }
      }, period);
    });
  });

  /* Clone de IA: legenda aparece em sequência e o vídeo da fila vai sendo gerado */
  document.querySelectorAll("[data-captions]").forEach(function (cap) {
    var lines = cap.getAttribute("data-captions").split("|"), k = 0;
    var st = cap.closest(".clone").querySelector("[data-progress]");
    var bar = st && st.parentNode.querySelector(".clone__bar i");
    var pct = 64;
    if (bar) bar.style.width = pct + "%";
    if (reduce) return;
    setInterval(function () {
      if (!panelOn(cap)) return;
      k = (k + 1) % lines.length;
      cap.classList.remove("is-in"); void cap.offsetWidth; cap.classList.add("is-in");
      cap.textContent = lines[k];
    }, 2200);
    setInterval(function () {
      if (!panelOn(cap) || !st) return;
      pct = pct >= 100 ? 12 : Math.min(100, pct + 3);
      st.textContent = pct >= 100 ? "Pronto" : "Gerando " + pct + "%";
      bar.style.width = pct + "%";
    }, 500);
  });

  /* Abas de ferramentas */
  document.querySelectorAll("[data-tabs]").forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute("aria-controls")); });
    var auto = !reduce;

    function select(i, focus) {
      tabs.forEach(function (t, k) {
        var on = k === i;
        t.classList.toggle("is-active", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[k].classList.toggle("is-active", on);
      });
      if (focus) tabs[i].focus();
      var nav = tabs[i].parentNode;
      if (nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: tabs[i].offsetLeft - 16, behavior: reduce ? "auto" : "smooth" });
    }
    function current() { return tabs.findIndex(function (t) { return t.classList.contains("is-active"); }); }
    function stopAuto() { auto = false; box.classList.remove("is-auto"); }

    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { stopAuto(); select(i); });
      t.addEventListener("keydown", function (e) {
        var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (e.key === "Home") { e.preventDefault(); stopAuto(); select(0, true); }
        else if (e.key === "End") { e.preventDefault(); stopAuto(); select(tabs.length - 1, true); }
        else if (d) { e.preventDefault(); stopAuto(); select((i + d + tabs.length) % tabs.length, true); }
      });
      /* a barra de progresso da aba ativa termina e passa para a próxima */
      t.addEventListener("animationend", function (e) {
        if (auto && e.animationName.indexOf("kwf-tab") === 0 && t.classList.contains("is-active")) select((current() + 1) % tabs.length);
      });
    });
    if (auto) box.classList.add("is-auto");
  });

  /* Logo do hero: a luz da grade nasce no centro dela e roda junto com as ondas */
  var visual = document.querySelector(".hero__visual");
  var hero = document.querySelector(".hero");
  if (visual && hero && !reduce) {
    var placeLight = function () {
      var h = hero.getBoundingClientRect(), v = visual.getBoundingClientRect();
      hero.style.setProperty("--cx", (v.left - h.left + v.width / 2).toFixed(1) + "px");
      hero.style.setProperty("--cy", (v.top - h.top + v.height / 2).toFixed(1) + "px");
    };
    later(placeLight);
    window.addEventListener("resize", placeLight);
    if (hasIO) {
      new IntersectionObserver(function (entries) {
        hero.classList.toggle("is-pulsing", entries[0].isIntersecting);
      }, { rootMargin: "80px 0px" }).observe(visual);
    }
  }

  /* e ela inclina seguindo o ponteiro */
  if (visual && hero && !reduce && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var tilt = visual.querySelector(".hero__tilt");
    hero.addEventListener("pointermove", function (e) {
      var r = hero.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      tilt.style.setProperty("--ry", (x * 12).toFixed(2) + "deg");
      tilt.style.setProperty("--rx", (-y * 8).toFixed(2) + "deg");
    });
    hero.addEventListener("pointerleave", function () {
      tilt.style.setProperty("--ry", "0deg");
      tilt.style.setProperty("--rx", "0deg");
    });
  }
})();
