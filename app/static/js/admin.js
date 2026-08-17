document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".admin-flash p").forEach((flash) => {
    window.setTimeout(() => {
      flash.style.transition = "opacity 0.5s ease";
      flash.style.opacity = "0";
      window.setTimeout(() => flash.remove(), 600);
    }, 6000);
  });
});
