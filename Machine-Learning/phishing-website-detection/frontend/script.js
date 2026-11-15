
const form = document.getElementById("url-form");
const urlInput = document.getElementById("url-input");
const analyzeButton = document.getElementById("analyze-button");

const loading = document.getElementById("loading");
const errorCard = document.getElementById("error-card");
const errorMessage = document.getElementById("error-message");
const resultSection = document.getElementById("result-section");

const resultStatus = document.getElementById("result-status");
const resultIcon = document.getElementById("result-icon");
const predictionText = document.getElementById("prediction-text");
const analyzedUrlText = document.getElementById("analyzed-url-text");
const resultMessage = document.getElementById("result-message");

const phishingValue = document.getElementById("phishing-value");
const legitimateValue = document.getElementById("legitimate-value");
const phishingBar = document.getElementById("phishing-bar");
const legitimateBar = document.getElementById("legitimate-bar");

function hideMessages() {
    loading.classList.add("hidden");
    errorCard.classList.add("hidden");
    resultSection.classList.add("hidden");
}

function showError(message) {
    hideMessages();
    errorMessage.textContent = message;
    errorCard.classList.remove("hidden");
}

function showResult(data) {
    hideMessages();

    const isPhishing = data.prediction === "Phishing";

    const phishing = Number(data.phishing_probability) * 100;
    const legitimate = Number(data.legitimate_probability) * 100;

    // Prediction status
    resultStatus.classList.toggle("phishing", isPhishing);

    resultIcon.textContent = isPhishing ? "!" : "✓";

    predictionText.textContent = isPhishing
        ? "Potentially Phishing"
        : "Likely Legitimate";

    // URL
    analyzedUrlText.textContent = data.url;

    // Probability percentages
    phishingValue.textContent = `${phishing.toFixed(1)}%`;
    legitimateValue.textContent = `${legitimate.toFixed(1)}%`;

    // Probability bars
    phishingBar.style.width = `${Math.min(100, Math.max(0, phishing))}%`;
    legitimateBar.style.width = `${Math.min(100, Math.max(0, legitimate))}%`;

    // Short explanation
    resultMessage.textContent = isPhishing
        ? "Warning: This URL has patterns associated with phishing. Avoid sharing sensitive information unless you independently verify the website."
        : "The model classifies this URL as legitimate. However, this result does not guarantee that the website is safe.";

    resultSection.classList.remove("hidden");
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const url = urlInput.value.trim();

    if (!url) {
        showError("Please enter a website URL.");
        return;
    }

    hideMessages();

    analyzeButton.disabled = true;
    loading.classList.remove("hidden");

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Unable to analyze this URL."
            );
        }

        showResult(data);

    } catch (error) {
        const message = error instanceof TypeError
            ? "Cannot connect to the server. Please try again."
            : error.message;

        showError(message);

    } finally {
        analyzeButton.disabled = false;
        loading.classList.add("hidden");
    }
});

document.getElementById("check-another").addEventListener("click", () => {
    hideMessages();

    urlInput.value = "";
    phishingBar.style.width = "0%";
    legitimateBar.style.width = "0%";

    urlInput.focus();
});
