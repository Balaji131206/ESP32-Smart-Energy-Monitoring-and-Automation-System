(function () {
  const prevMetricValues = new Map();

  // Escape key closes detail drawer or mobile navigation drawer
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    const closeDrawerBtn = document.getElementById("close-detail-drawer-btn");
    const drawer = document.getElementById("detail-drawer");
    if (drawer && drawer.classList.contains("open") && closeDrawerBtn) {
      closeDrawerBtn.click();
    }
    const mobileBackdrop = document.getElementById("mobile-backdrop");
    if (mobileBackdrop && mobileBackdrop.classList.contains("open")) {
      mobileBackdrop.click();
    }
  });

  function checkMetricUpdates() {
    document.querySelectorAll("[data-metric-key]").forEach(function (el) {
      const key = el.getAttribute("data-metric-key");
      const fresh = el.getAttribute("data-fresh") === "true";
      const val = (el.textContent || "").trim();
      const prev = prevMetricValues.get(key);
      if (prev !== undefined && prev !== val && fresh && val !== "Unavailable" && val !== "No data") {
        el.classList.remove("metric-updated");
        void el.offsetWidth;
        el.classList.add("metric-updated");
      }
      prevMetricValues.set(key, val);
    });
  }

  function scheduleToastAutoDismiss() {
    document.querySelectorAll(".toast-item:not([data-auto-dismiss])").forEach(function (toast) {
      toast.setAttribute("data-auto-dismiss", "1");
      setTimeout(function () {
        toast.classList.add("closing");
        setTimeout(function () {
          if (toast.parentNode) toast.parentNode.removeChild(toast);
        }, 260);
      }, 4200);
    });
  }

  const observer = new MutationObserver(function () {
    checkMetricUpdates();
    scheduleToastAutoDismiss();
  });

  window.addEventListener("DOMContentLoaded", function () {
    checkMetricUpdates();
    scheduleToastAutoDismiss();
    const root = document.getElementById("app-shell") || document.body;
    observer.observe(root, { childList: true, subtree: true, characterData: true });
  });
})();
