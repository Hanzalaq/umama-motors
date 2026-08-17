document.addEventListener("DOMContentLoaded", () => {
  const sections = document.querySelectorAll(".card");
  const statusBox = document.querySelector(".form-status");

  const revealSections = () => {
    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver((entries, observerInstance) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observerInstance.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15 });

      sections.forEach((section) => observer.observe(section));
      return;
    }

    sections.forEach((section) => section.classList.add("visible"));
  };

  const setStatus = (message, isError = false) => {
    if (!statusBox) {
      return;
    }

    statusBox.textContent = message;
    statusBox.classList.toggle("error", isError);
  };

  revealSections();

  const filterButton = document.getElementById("filter-button");
  if (filterButton) {
    filterButton.addEventListener("click", () => {
      const brand = document.getElementById("brand").value;
      const fuel = document.getElementById("fuel").value;
      const owner = document.getElementById("owner").value;

      filterButton.textContent = "Applying Filters...";
      filterButton.disabled = true;

      window.setTimeout(() => {
        setStatus(`Searching inventory for ${brand} cars with ${fuel} fuel and ${owner} ownership.`);
        filterButton.textContent = "Apply Filters";
        filterButton.disabled = false;
      }, 800);
    });
  }

  const inquiryForm = document.getElementById("inquiry-form");
  if (inquiryForm) {
    inquiryForm.addEventListener("submit", async (event) => {
      event.preventDefault();

      const name = document.getElementById("name").value.trim();
      const email = document.getElementById("email").value.trim();
      const phone = document.getElementById("phone").value.trim();
      const car = document.getElementById("car").value;
      const message = document.getElementById("message").value.trim();
      const submitButton = inquiryForm.querySelector("button[type='submit']");

      if (!name || !email) {
        setStatus("Please provide your name and email before submitting.", true);
        return;
      }

      const originalText = submitButton.textContent;
      submitButton.textContent = "Sending Inquiry...";
      submitButton.disabled = true;

      try {
        const response = await fetch("/api/inquiries", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name, email, phone, car, message }),
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Submission failed.");
        }

        setStatus(`Thank you, ${name}! Your inquiry for the ${car} has been received.`);
        inquiryForm.reset();
      } catch (error) {
        setStatus(error.message || "Submission failed. Please try again.", true);
      } finally {
        submitButton.textContent = originalText;
        submitButton.disabled = false;
      }
    });
  }
});