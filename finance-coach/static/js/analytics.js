(function () {
  const MEASUREMENT_ID = "G-F8DYQ3PRBH";
  const CONSENT_KEY = "fc_analytics_consent";
  const APPROVED_PAGES = {
    "/": "Finance Coach",
    "/privacy": "Privacy notice"
  };

  function isApprovedPath() {
    return Object.prototype.hasOwnProperty.call(APPROVED_PAGES, window.location.pathname);
  }

  function hasExistingTag() {
    return Boolean(
      document.querySelector('script[src*="googletagmanager.com/gtag/js?id=' + MEASUREMENT_ID + '"]')
    );
  }

  function startFinanceCoachAnalytics() {
    if (!isApprovedPath()) return;
    if (localStorage.getItem(CONSENT_KEY) !== "granted") return;
    if (window.financeCoachAnalyticsStarted) return;

    window["ga-disable-" + MEASUREMENT_ID] = false;
    window.financeCoachAnalyticsStarted = true;
    window.dataLayer = window.dataLayer || [];

    function gtag() {
      window.dataLayer.push(arguments);
    }
    window.gtag = window.gtag || gtag;

    const path = window.location.pathname;
    const cleanUrl = window.location.origin + path;

    window.gtag("js", new Date());
    window.gtag("config", MEASUREMENT_ID, {
      send_page_view: false,
      page_location: cleanUrl,
      page_title: APPROVED_PAGES[path],
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });

    if (!hasExistingTag()) {
      const script = document.createElement("script");
      script.async = true;
      script.src = "https://www.googletagmanager.com/gtag/js?id=" + MEASUREMENT_ID;
      document.head.appendChild(script);
    }

    window.gtag("event", "page_view", {
      page_location: cleanUrl,
      page_title: APPROVED_PAGES[path]
    });
  }

  function clearGaCookies() {
    document.cookie.split(";").forEach(function (c) {
      const name = c.split("=")[0].trim();
      if (name === "_ga" || name.indexOf("_ga_") === 0) {
        document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;";
      }
    });
  }

  function setConsent(choice) {
    localStorage.setItem(CONSENT_KEY, choice);
    const banner = document.getElementById("consent-banner");
    if (banner) banner.hidden = true;

    if (choice === "granted") {
      startFinanceCoachAnalytics();
    } else {
      window["ga-disable-" + MEASUREMENT_ID] = true;
      clearGaCookies();
    }
  }

  window.FinanceCoachAnalytics = {
    start: startFinanceCoachAnalytics,
    setConsent: setConsent,
    getConsent: function () { return localStorage.getItem(CONSENT_KEY); }
  };

  document.addEventListener("DOMContentLoaded", function () {
    const saved = localStorage.getItem(CONSENT_KEY);
    const banner = document.getElementById("consent-banner");
    if (!saved && banner) {
      banner.hidden = false;
    } else if (saved === "granted") {
      startFinanceCoachAnalytics();
    }
  });
})();
