const form = document.getElementById("question-form");
const queryInput = document.getElementById("query");
const submitButton = document.getElementById("submit-button");

const resultsPanel = document.getElementById("results-panel");
const statusMessage = document.getElementById("status-message");
const answerCard = document.getElementById("answer-card");
const answerText = document.getElementById("answer-text");
const citationsPanel = document.getElementById("citations-panel");
const citationList = document.getElementById("citation-list");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const query = queryInput.value.trim();

    if (!query || submitButton.disabled) return;

    submitButton.disabled = true;
    queryInput.readOnly = true;
    suggestions.forEach(button => button.disabled = true);
    submitButton.textContent = "Processing...";

    resultsPanel.hidden = false;
    answerCard.hidden = true;
    citationsPanel.hidden = true;

    statusMessage.textContent = "Searching legal evidence";
    statusMessage.classList.add("is-loading");

    try {
        const result = await askActLens(query);
        statusMessage.classList.remove("is-loading");

        if (result.refused) {
            statusMessage.textContent =
                "ActLens could not find sufficient evidence to answer this question.";
        } else {
            statusMessage.textContent = "";

            await animateAnswer(result.answer);

            renderCitations(result.citations);
        }
    } catch (error) {
        statusMessage.textContent = error.message;
    } finally {
        statusMessage.classList.remove("is-loading");

        submitButton.disabled = false;
        submitButton.textContent = "Ask ActLens";

        queryInput.readOnly = false;
        suggestions.forEach(button => button.disabled = false);
    }
});

async function askActLens(query) {
    const response = await fetch("/ask", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ query: query })
    });

    if (!response.ok) {
        if (response.status === 503) {
            throw new Error("A backend service is currently unavailable.");
        }

        throw new Error("Unable to process your question.");
    }

    return await response.json();
}

function renderCitations(citations) {
    citationList.replaceChildren();
    citationsPanel.hidden = citations.length === 0;

    citations.forEach((citation, index) => {
        const card = document.createElement("details");
        card.className = "citation-card";

        const heading = document.createElement("summary");
        heading.textContent = `Source ${index + 1} — ${citation.chunk_id}`;

        const excerpt = document.createElement("p");
        excerpt.textContent = citation.excerpt;

        card.append(heading, excerpt);

        const url = new URL(citation.source_url);

        if (url.protocol === "https:" && url.hostname === "eur-lex.europa.eu") {
            const link = document.createElement("a");
            link.href = url.href;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "View official source ↗";

            card.appendChild(link);
        }

        citationList.appendChild(card);
    });
}

async function animateAnswer(text) {
    answerText.textContent = "";
    answerCard.hidden = false;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion) {
        answerText.textContent = text;
        return;
    }

    const words = text.split(/(\s+)/);
    const batchSize = Math.max(2, Math.ceil(words.length / 100));

    for (let i = 0; i < words.length; i += batchSize) {
        answerText.textContent += words.slice(i, i + batchSize).join("");

        await new Promise(resolve => setTimeout(resolve, 25));
    }
}

const suggestions = document.querySelectorAll(".suggestion");

suggestions.forEach(button => {
    button.addEventListener("click", () => {
        if (submitButton.disabled) return;

        queryInput.value = button.dataset.query;
        form.requestSubmit();
    });
});