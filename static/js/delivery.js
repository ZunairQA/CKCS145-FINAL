document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("delivery-form");
  const resultBox = document.getElementById("delivery-result");
  const contactButton = document.getElementById("contact-button");

  if (form && resultBox) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      const distance = form.distance.value;
      const weight = form.weight.value;

      if (!distance || !weight) {
        renderResult({
          error: "Select a distance and add the weight.",
        });
        return;
      }

      try {
        const response = await fetch("/calculate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ distance, weight }),
        });

        const payload = await response.json();

        if (!response.ok) {
          renderResult(payload);
          return;
        }

        renderResult(payload);
      } catch (error) {
        renderResult({
          error: "Delivery calculator is offline. Try again shortly.",
        });
        console.error("Delivery calculator error", error);
      }
    });

    function renderResult(payload) {
      resultBox.classList.remove("visually-hidden", "alert-success", "alert-danger");

      if (payload.error) {
        resultBox.classList.add("alert-danger");
        resultBox.textContent = payload.error;
        return;
      }

      resultBox.classList.add("alert-success");
      resultBox.textContent = `Delivery cost: $${payload.price.toFixed(2)}`;
    }
  }

  if (contactButton) {
    contactButton.addEventListener("click", () => {
      alert("Feature coming soon");
    });
  }
});
