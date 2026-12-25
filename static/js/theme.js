(function () {
  const STORAGE_KEY = "fc_theme";
  const VALID = ["light", "dark", "bright", "dim", "system"];

  function resolveTheme(pref) {
    if (pref === "system") {
      return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light";
    }
    return VALID.includes(pref) ? pref : "light";
  }

  function applyTheme(pref) {
    const resolved = resolveTheme(pref);
    document.documentElement.setAttribute("data-theme", resolved);
    localStorage.setItem(STORAGE_KEY, pref);
  }

  const serverPref = document.documentElement.getAttribute("data-theme-pref");
  const savedPref = localStorage.getItem(STORAGE_KEY);
  const initial = VALID.includes(serverPref) ? serverPref : (VALID.includes(savedPref) ? savedPref : "system");
  applyTheme(initial);

  if (window.matchMedia) {
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
      if (localStorage.getItem(STORAGE_KEY) === "system") {
        applyTheme("system");
      }
    });
  }

  window.FinanceCoachTheme = { apply: applyTheme };
})();
