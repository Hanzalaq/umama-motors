document.addEventListener("DOMContentLoaded", () => {
  const mainImage = document.getElementById("detail-main-image");
  const thumbs = document.querySelectorAll(".gallery-thumb");

  if (mainImage && thumbs.length) {
    thumbs.forEach((thumb) => {
      thumb.addEventListener("click", () => {
        mainImage.src = thumb.dataset.src;
        thumbs.forEach((t) => t.classList.remove("active"));
        thumb.classList.add("active");
      });
    });
    thumbs[0].classList.add("active");
  }
});
