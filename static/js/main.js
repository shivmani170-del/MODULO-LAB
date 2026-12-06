/**
 * MODULO LAB — Universal Calculation Result Component & API Orchestration
 */

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderUniversalResult(targetId, data) {
  const container = document.getElementById(targetId);
  if (!container) return;

  if (!data || !data.ok) {
    const errMsg = (data && data.error) ? data.error : "Calculation failed due to invalid input.";
    container.innerHTML = `<div class="ucr-error" role="alert"><strong>Validation Error:</strong> ${escapeHtml(errMsg)}</div>`;
    return;
  }

  const r = data.result || {};
  const rl = data.real_life || {};
  const simId = `sim-canvas-${targetId}`;
  const ctrlId = `sim-ctrl-${targetId}`;
  const chartId = `chart-canvas-${targetId}`;

  const stepsHtml = (data.steps || []).map(s => `<li>${escapeHtml(s)}</li>`).join("");
  const relatedHtml = (data.related_concepts || []).map(c => `<span class="chip">${escapeHtml(c)}</span>`).join("");

  container.innerHTML = `
    <div class="ucr-container" data-ucr="true">
      <!-- A. Calculation Result -->
      <div class="ucr-header">
        <div>
          <div class="ucr-badge">A. Python Calculation Result • ${escapeHtml(data.topic || "")}</div>
          <div class="ucr-primary-value">${escapeHtml(r.primary ?? "")}</div>
        </div>
        <div class="ucr-summary">${escapeHtml(r.summary ?? "")}</div>
      </div>

      <!-- B. Formula & Step-by-Step Working -->
      <div class="ucr-section">
        <h4>B. Formula &amp; Step-by-Step Working</h4>
        <div class="ucr-formula">${escapeHtml(data.formula || "")}</div>
        <ol class="ucr-steps">${stepsHtml}</ol>
        <p style="margin:10px 0 0; font-size:0.88rem; color:var(--text-muted);">${escapeHtml(data.explanation || "")}</p>
      </div>

      <!-- C, D, E. Automatic Real-Life Application Section -->
      <div class="real-life-box" data-real-life="true">
        <div class="real-life-kicker">C. WHERE IS THIS USED IN REAL LIFE?</div>
        <h3 class="real-life-title">${escapeHtml(rl.title || "")}</h3>
        <div style="font-size:0.9rem; color:#d1fae5;">${escapeHtml(rl.application || "")}</div>
        <div class="real-life-grid">
          <div class="real-life-item">
            <strong>D. Practical Example (Using Your Values)</strong>
            <span>${escapeHtml(rl.example || "")}</span>
          </div>
          <div class="real-life-item">
            <strong>E. Why This Is Useful &amp; CS/Engineering Link</strong>
            <span>${escapeHtml(rl.why_useful || "")} ${escapeHtml(rl.cs_engineering_connection || "")}</span>
          </div>
        </div>
      </div>

      <!-- F. Interactive Visual Simulation -->
      <div class="ucr-section">
        <h4>F. Interactive Visual Simulation</h4>
        <div class="sim-box">
          <div class="sim-controls" id="${ctrlId}"></div>
          <canvas id="${simId}" class="sim-canvas" width="760" height="250"></canvas>
          <div id="${chartId}-wrap" style="display:none; margin-top:14px;">
            <canvas id="${chartId}" height="120"></canvas>
          </div>
        </div>
      </div>

      <!-- G. Related Mathematical Concepts -->
      <div class="ucr-section">
        <h4>G. Related Mathematical Concepts</h4>
        <div class="chip-list">${relatedHtml}</div>
      </div>
    </div>
  `;

  if (data.simulation && window.ModuloSimulations) {
    const canvasEl = document.getElementById(simId);
    const ctrlEl = document.getElementById(ctrlId);
    if (canvasEl && ctrlEl) {
      window.ModuloSimulations.mount(canvasEl, ctrlEl, data.simulation);
    }
  }

  if (window.ModuloCharts) {
    const chartEl = document.getElementById(chartId);
    const wrapEl = document.getElementById(`${chartId}-wrap`);
    if (chartEl && wrapEl && window.ModuloCharts.renderOptionalChart(chartEl, data)) {
      wrapEl.style.display = "block";
    }
  }
}

async function submitApiCalculation(endpoint, payload, targetId) {
  const target = document.getElementById(targetId);
  if (target) {
    target.innerHTML = `<div class="ucr-section" style="color:var(--cyan);">Computing exact solution in Python...</div>`;
  }
  try {
    const resp = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    renderUniversalResult(targetId, data);
    return data;
  } catch (err) {
    renderUniversalResult(targetId, { ok: false, error: `Network or server error: ${err.message}` });
    return null;
  }
}

function fillPreset(formId, values) {
  const form = document.getElementById(formId);
  if (!form) return;
  Object.entries(values).forEach(([k, v]) => {
    const el = form.querySelector(`[name="${k}"]`);
    if (el) {
      el.value = v;
      el.dispatchEvent(new Event("change"));
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const menuBtn = document.getElementById("menu-toggle");
  const sidebar = document.getElementById("sidebar");
  if (menuBtn && sidebar) {
    menuBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
  }

  // Toggle second operand field for modular arithmetic forms
  document.querySelectorAll("select[data-toggle-b]").forEach(sel => {
    const wrap = document.getElementById(sel.dataset.toggleB);
    const sync = () => {
      if (!wrap) return;
      wrap.style.display = sel.value === "mod" ? "none" : "flex";
    };
    sel.addEventListener("change", sync);
    sync();
  });

  // Bind standard API calculation forms
  document.querySelectorAll("form.api-calc-form").forEach(form => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {};
      new FormData(form).forEach((val, key) => { payload[key] = val; });
      const res = await submitApiCalculation(form.dataset.endpoint, payload, form.dataset.resultTarget);
      if (res && res.ok) {
        form.dispatchEvent(new CustomEvent("api:success", { detail: res }));
      }
    });
  });
});
