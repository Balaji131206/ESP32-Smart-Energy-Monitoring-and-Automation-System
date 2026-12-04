document.addEventListener("keydown", function (event) {
  if (event.key === "Escape") {
    const closeDrawerBtn = document.getElementById("close-detail-drawer-btn");
    const drawer = document.getElementById("detail-drawer");
    if (drawer && drawer.classList.contains("open") && closeDrawerBtn) {
      closeDrawerBtn.click();
    }
    const mobileBackdrop = document.getElementById("mobile-backdrop");
    if (mobileBackdrop && mobileBackdrop.classList.contains("open")) {
      mobileBackdrop.click();
    }
  }
});
