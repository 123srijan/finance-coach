(() => {
  "use strict";

  const id = "G-F8DYQ3PRBH";
  const pages = {
    "/": "Finance Coach | Personal budgeting",
    "/privacy": "Privacy notice | Finance Coach"
  };
  const path = window.location.pathname;
  if (!Object.prototype.hasOwnProperty.call(pages, path)) return;

  // Remove campaign parameters and fragments before loading any analytics code.
  if (window.location.search || window.location.hash) {
    window.history.replaceState(null, "", path);
  }

  const key = "financeCoachAnalyticsConsent";
  let choice = null;
  let started = false;
  try { choice = localStorage.getItem(key); } catch (_) {}

  function start() {
    if (started) return;
    started = true;
    const location = "https://finance-coach-seven.vercel.app" + path;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    const gtag = window.gtag;
    gtag("consent", "default", {
      analytics_storage: "granted",
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
    gtag("js", new Date());
    gtag("config", id, {
      send_page_view: false,
      page_location: location,
      page_referrer: "",
      page_title: pages[path],
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    gtag("event", "page_view", {
      page_location: location,
      page_referrer: "",
      page_title: pages[path]
    });
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.appendChild(script);
  }

  const banner = document.getElementById("analytics-consent");
  const status = document.getElementById("analytics-choice");
  function render() {
    if (banner && !status) banner.hidden = choice === "granted" || choice === "denied";
    if (status) status.textContent = choice === "granted"
      ? "Analytics is allowed. You can decline it at any time."
      : choice === "denied" ? "Analytics is declined." : "Analytics is off until you allow it.";
  }
  function setChoice(value) {
    choice = value;
    try { localStorage.setItem(key, value); } catch (_) {}
    if (value === "denied" && started) {
      window["ga-disable-" + id] = true;
      window.location.replace(path);
      return;
    }
    render();
    if (value === "granted") start();
  }
  document.getElementById("analytics-accept")?.addEventListener("click", () => setChoice("granted"));
  document.getElementById("analytics-decline")?.addEventListener("click", () => setChoice("denied"));
  render();
  if (choice === "granted") start();
})();
