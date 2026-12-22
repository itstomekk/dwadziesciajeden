(() => {
  const base = document.body.dataset.base || "";
  const EN = document.documentElement.lang === "en";   // English pages live under /en/
  const tr = (pl, en) => (EN ? en : pl);

  // live block height (mempool.space); silent on failure
  const tips = document.querySelectorAll("[data-tip]");
  if (tips.length && window.fetch) {
    fetch("https://mempool.space/api/blocks/tip/height").then((r) => r.ok ? r.text() : Promise.reject())
      .then((h) => { const n = Number(h); if (n > 0) tips.forEach((t) => { t.textContent = t.textContent.startsWith("#") ? "#" + n.toLocaleString(EN ? "en-US" : "pl-PL") : String(n); }); })
      .catch(() => tips.forEach((t) => { t.textContent = t.textContent.startsWith("#") ? tr("po bloku", "after the block") : "tick tock, next block"; }));
  }

  // background Bitcoin mark: drifts, turns and grows a little with scroll progress (--sp, 0..1)
  const bg = document.querySelector(".btc-bg");
  if (bg && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const root = document.documentElement;
    let queued = false;
    const upd = () => {
      queued = false;
      const max = root.scrollHeight - innerHeight;
      root.style.setProperty("--sp", max > 0 ? Math.min(1, Math.max(0, scrollY / max)).toFixed(4) : "0");
    };
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(upd); } }, { passive: true });
    addEventListener("resize", upd);
    upd();
  }

  // mobile menu
  const menuBtn = document.querySelector(".menu-btn");
  const nav = document.getElementById("nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  // privacy-friendly YouTube: load the iframe only on click
  document.querySelectorAll(".video__frame[data-yt]").forEach((box) => {
    const a = box.querySelector("a");
    a.addEventListener("click", (ev) => {
      ev.preventDefault();
      const f = document.createElement("iframe");
      f.src = `https://www.youtube-nocookie.com/embed/${box.dataset.yt}?autoplay=1`;
      f.allow = "autoplay; encrypted-media; picture-in-picture";
      f.allowFullscreen = true;
      f.title = (a.getAttribute("aria-label") || a.textContent).trim() || "YouTube";
      box.replaceChildren(f);
    });
  });

  // copy buttons (npub)
  document.querySelectorAll("[data-copy]").forEach((btn) => btn.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(btn.dataset.copy); btn.textContent = tr("Skopiowano", "Copied"); }
    catch { btn.textContent = tr("Zaznacz i skopiuj", "Select and copy"); }
    setTimeout(() => { btn.textContent = tr("Kopiuj", "Copy"); }, 2000);
  }));

  // invitation request (e-mail or npub): popup on every page, inline form on /dolacz-do-nas/
  const NPUB_RE = /^npub1[023456789acdefghjklmnpqrstuvwxyz]{58}$/;
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  const inviteKind = (value) => {
    const v = value.trim().toLowerCase();
    return NPUB_RE.test(v) ? "npub" : EMAIL_RE.test(v) ? "email" : null;
  };
  const DONE = {
    npub: tr("Dziękujemy. Napisaliśmy do Ciebie w prywatnej wiadomości (DM) na Nostrze. Odpisz kilka słów, a wyślemy link do Telegrama.",
      "Thank you. We sent you a private message (DM) on Nostr. Reply with a few words and we will send you the Telegram link."),
    email: tr("Dziękujemy. Odezwiemy się na podany adres. Sprawdź też folder ze spamem.",
      "Thank you. We will write to the address you gave. Check your spam folder too."),
  };
  document.querySelectorAll("[data-invite-form]").forEach((inviteForm) => {
    const status = inviteForm.querySelector("[data-invite-status]");
    const hint = inviteForm.querySelector("[data-invite-hint]");
    const field = inviteForm.querySelector("[data-invite-contact]");
    const submit = inviteForm.querySelector('button[type="submit"]');
    field.addEventListener("input", () => {
      const kind = inviteKind(field.value);
      hint.textContent = kind === "npub" ? tr("Wykryto npub: odezwiemy się na Nostrze.", "npub detected: we will write to you on Nostr.") : kind === "email" ? tr("Wykryto e-mail: odezwiemy się na ten adres.", "Email detected: we will write to that address.") : "";
    });
    inviteForm.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      submit.disabled = true;
      status.textContent = tr("Wysyłamy prośbę…", "Sending your request…");
      try {
        const response = await fetch(inviteForm.action, { method: "POST", body: new FormData(inviteForm) });
        const result = await response.json();
        if (!response.ok || !result.ok) throw new Error(EN ? "Could not send the request. Please try again later." : (result.error || "Nie udało się wysłać prośby."));
        inviteForm.reset();
        hint.textContent = "";
        status.textContent = DONE[result.kind] || tr("Dziękujemy. Prośba dotarła; skontaktujemy się w sprawie zaproszenia.", "Thank you. Your request arrived; we will be in touch about the invitation.");
      } catch (error) {
        status.textContent = error.message || tr("Nie udało się wysłać prośby. Spróbuj ponownie później.", "Could not send the request. Please try again later.");
      } finally {
        submit.disabled = false;
      }
    });
  });

  const inviteDialog = document.getElementById("invite-dialog");
  if (inviteDialog && typeof inviteDialog.showModal === "function" && !document.getElementById("invite")) {
    document.querySelectorAll("a[data-invite-open]").forEach((link) => link.addEventListener("click", (ev) => {
      ev.preventDefault();
      inviteDialog.showModal();
      inviteDialog.querySelector("[data-invite-contact]").focus();
    }));
    inviteDialog.querySelector("[data-invite-close]").addEventListener("click", () => inviteDialog.close());
    inviteDialog.addEventListener("click", (ev) => { if (ev.target === inviteDialog) inviteDialog.close(); });
  }

  // chronicle filters
  const filters = document.querySelectorAll(".filters button");
  filters.forEach((btn) => btn.addEventListener("click", () => {
    filters.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    const cls = btn.dataset.filter;
    document.querySelectorAll(".tl-wrap .tl__item").forEach((li) => {
      li.classList.toggle("is-hidden", !!cls && !li.classList.contains(cls));
    });
    document.querySelectorAll(".tl-wrap .tl-year").forEach((h) => {
      const list = h.nextElementSibling;
      const any = list && list.querySelector(".tl__item:not(.is-hidden)");
      h.style.display = any ? "" : "none";
    });
  }));

  // search
  const dlg = document.getElementById("search");
  const q = document.getElementById("search-q");
  const res = document.getElementById("search-res");
  let index = null;
  const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ł/g, "l");
  async function load() {
    if (index) return index;
    const r = await fetch(`${base}/${EN ? "search-en" : "search"}.json`);
    index = (await r.json()).map((d) => ({ ...d, n: norm(`${d.t} ${d.g.join(" ")} ${d.x}`), nt: norm(d.t) }));
    return index;
  }
  function open() { dlg.hidden = false; q.focus(); load(); }
  function close() { dlg.hidden = true; }
  document.querySelectorAll("[data-search-open]").forEach((b) => b.addEventListener("click", open));
  document.querySelectorAll("[data-search-close]").forEach((b) => b.addEventListener("click", close));
  dlg.addEventListener("click", (ev) => { if (ev.target === dlg) close(); });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !dlg.hidden) close();
    if ((ev.key === "/" || (ev.key === "k" && (ev.ctrlKey || ev.metaKey))) && dlg.hidden && !/input|textarea/i.test(document.activeElement.tagName)) {
      ev.preventDefault(); open();
    }
  });
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  q.addEventListener("input", async () => {
    const data = await load();
    const terms = norm(q.value.trim()).split(/\s+/).filter(Boolean);
    if (!terms.length) { res.innerHTML = ""; return; }
    const hits = data
      .map((d) => ({ d, s: terms.every((t) => d.n.includes(t)) ? terms.reduce((a, t) => a + (d.nt.includes(t) ? 5 : 1), 0) : 0 }))
      .filter((h) => h.s > 0).sort((a, b) => b.s - a.s).slice(0, 12);
    res.innerHTML = hits.length ? hits.map(({ d }) => {
      const i = d.n.indexOf(terms[0]);
      const snip = d.x ? d.x.slice(Math.max(0, i - 60), i + 110) : "";
      return `<li><a href="${base}${d.u}"><small>${esc(d.k)}</small><strong>${esc(d.t)}</strong><span>${esc(snip)}</span></a></li>`;
    }).join("") : `<li><a href="${base}${EN ? "/en/articles/" : "/artykuly/"}"><small>${tr("brak wyników", "no results")}</small><strong>${tr("Nic nie znaleziono", "Nothing found")}</strong><span>${tr("Zobacz wszystkie artykuły", "See all articles")}</span></a></li>`;
  });
})();
