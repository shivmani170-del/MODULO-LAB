/**
 * MODULO LAB — Chart.js helper for mathematical & statistical plots.
 */

window.ModuloCharts = (function () {
  const instances = new Map();

  function renderOptionalChart(canvasEl, data) {
    if (!window.Chart || !canvasEl || !data || !data.simulation) return false;
    const sim = data.simulation;

    if (instances.has(canvasEl.id)) {
      instances.get(canvasEl.id).destroy();
      instances.delete(canvasEl.id);
    }

    if (sim.mode === "diophantine_plot" && sim.has_solution && sim.points && sim.points.length) {
      const chart = new Chart(canvasEl.getContext("2d"), {
        type: "scatter",
        data: {
          datasets: [{
            label: `Integer solutions (x, y) on ${sim.a}x + ${sim.b}y = ${sim.c}`,
            data: sim.points.map(p => ({ x: p.x, y: p.y })),
            backgroundColor: "#22d3ee",
            borderColor: "#3b82f6",
            showLine: true,
            pointRadius: 5,
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { labels: { color: "#e2e8f0" } } },
          scales: {
            x: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" } },
            y: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" } },
          }
        }
      });
      instances.set(canvasEl.id, chart);
      return true;
    }

    if (sim.mode === "polynomial_plot" && sim.x_values && sim.y_values) {
      const chart = new Chart(canvasEl.getContext("2d"), {
        type: "line",
        data: {
          labels: sim.x_values,
          datasets: [{
            label: `P(x) evaluation curve`,
            data: sim.y_values,
            borderColor: "#a855f7",
            backgroundColor: "rgba(168,85,247,0.18)",
            tension: 0.25,
            fill: true,
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { labels: { color: "#e2e8f0" } } },
          scales: {
            x: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" } },
            y: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" } },
          }
        }
      });
      instances.set(canvasEl.id, chart);
      return true;
    }

    return false;
  }

  return { renderOptionalChart };
})();
