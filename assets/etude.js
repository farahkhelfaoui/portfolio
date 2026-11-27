// Langue des études de cas : même réglage que la page principale.
(() => {
  function appliquer(code) {
    const langue = code === "en" ? "en" : "fr";
    document.documentElement.lang = langue;
    document.querySelectorAll("[data-en]").forEach(e => {
      if (e.dataset.fr === undefined) e.dataset.fr = e.textContent;
      e.textContent = e.dataset[langue];
    });
    document.querySelectorAll("[data-lang]").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === langue));
    return langue;
  }
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => {
    const langue = appliquer(b.dataset.lang);
    try { localStorage.setItem("langue", langue); } catch (e) {}
    const url = new URL(location.href);
    url.searchParams.set("lang", langue);
    history.replaceState(null, "", url);
  }));
  let choix = new URLSearchParams(location.search).get("lang");
  if (choix) { try { localStorage.setItem("langue", choix); } catch (e) {} }
  else { try { choix = localStorage.getItem("langue"); } catch (e) {} }
  appliquer(choix);

  // En ligne sur GitHub Pages, le code s'ouvre dans la vue lisible de GitHub.
  if (location.hostname.endsWith("github.io")) {
    document.querySelectorAll("a[data-code]").forEach(a => {
      a.href = "https://github.com/farahkhelfaoui/portfolio/blob/main/" + a.getAttribute("href").replace("../", "");
    });
  }
})();
