/**
 * MODULO LAB: accessibility helpers.
 * - Links every visible <label> to its control (also for fields built dynamically).
 * - Marks result containers as polite live regions so screen readers announce answers.
 * - Keeps the mobile menu button's aria-expanded state in sync.
 */
(function () {
  let counter = 0;

  function linkLabels(root) {
    root.querySelectorAll(".field").forEach((field) => {
      const label = field.querySelector("label");
      const control = field.querySelector("input, select, textarea");
      if (!label || !control) return;
      if (!control.id) control.id = "field-control-" + (++counter);
      if (!label.htmlFor) label.htmlFor = control.id;
    });
  }

  function markLiveRegions(root) {
    root.querySelectorAll('[id$="-result"], [id$="-result-box"], #quiz-feedback, [id^="feedback-"]').forEach((el) => {
      if (!el.hasAttribute("aria-live")) el.setAttribute("aria-live", "polite");
    });
  }

  function enhance(root) {
    linkLabels(root);
    markLiveRegions(root);
  }

  document.addEventListener("DOMContentLoaded", () => {
    enhance(document);

    let scheduled = false;
    new MutationObserver(() => {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(() => { scheduled = false; enhance(document); });
    }).observe(document.body, { childList: true, subtree: true });

    const toggle = document.getElementById("menu-toggle");
    const sidebar = document.getElementById("sidebar");
    if (toggle && sidebar) {
      const sync = () => toggle.setAttribute("aria-expanded", String(sidebar.classList.contains("open")));
      new MutationObserver(sync).observe(sidebar, { attributes: true, attributeFilter: ["class"] });
      sync();
    }
  });
})();
