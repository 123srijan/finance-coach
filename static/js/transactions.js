(function () {
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("form[data-prevent-duplicate]").forEach(function (form) {
      form.addEventListener("submit", function () {
        const btn = form.querySelector('button[type="submit"]');
        if (btn) {
          btn.disabled = true;
          btn.dataset.originalText = btn.textContent;
          btn.textContent = "Saving...";
        }
      });
    });
  });
})();
