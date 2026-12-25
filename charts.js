(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const el = document.getElementById("chart-data");
    const container = document.getElementById("income-expense-chart");
    if (!el || !container) return;

    const data = JSON.parse(el.textContent || "{}");
    const maxVal = Math.max(data.income || 0, data.expenses || 0, 1);
    const incPct = Math.round(((data.income || 0) / maxVal) * 100);
    const expPct = Math.round(((data.expenses || 0) / maxVal) * 100);

    container.innerHTML =
      '<div class="bar-row"><span>Income (' + (data.income || 0).toFixed(2) + ')</span>' +
      '<div class="progress-track"><div class="progress-fill" style="width:' + incPct + '%"></div></div></div>' +
      '<div class="bar-row"><span>Expenses (' + (data.expenses || 0).toFixed(2) + ')</span>' +
      '<div class="progress-track"><div class="progress-fill danger" style="width:' + expPct + '%"></div></div></div>';
  });
})();
