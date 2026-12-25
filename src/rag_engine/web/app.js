const form = document.getElementById("question-form");
const queryInput = document.getElementById("query");
const submitButton = document.getElementById("submit-button");
const newChatButton = document.getElementById("new-chat-button");

const conversation = document.getElementById("conversation");
const chatHistory = document.getElementById("chat-history");
const resultsPanel = document.getElementById("results-panel");

const statusMessage = document.getElementById("status-message");
const answerCard = document.getElementById("answer-card");
const answerText = document.getElementById("answer-text");
const citationsPanel = document.getElementById("citations-panel");
const citationList = document.getElementById("citation-list");

const suggestions = document.querySelectorAll(".suggestion");

let isProcessing = false;


// Scroll management

function isNearBottom() {
    const distance = conversation.scrollHeight
        - conversation.scrollTop
        - conversation.clientHeight;

    return distance < 100;
}

function scrollToLatest() {
    conversation.scrollTop = conversation.scrollHeight;
}


// Input resizing

function resizeQuery() {
    queryInput.style.height = "auto";
    queryInput.style.height =
        `${Math.min(queryInput.scrollHeight, 120)}px`;
}

queryInput.addEventListener("input", resizeQuery);


// Processing state

function setBusy(busy) {
    isProcessing = busy;

    submitButton.disabled = busy;
    submitButton.textContent = busy ? "Processing..." : "Ask ActLens";

    queryInput.readOnly = busy;

    newChatButton.disabled =
        busy || chatHistory.children.length === 0;

    suggestions.forEach(button => {
        button.disabled = busy;
    });
}


// Connect to the FastAPI backend

async function askActLens(query) {
    const response = await fetch("/ask", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ query })
    });

    if (!response.ok) {
        if (response.status === 503) {
            throw new Error(
                "A backend service is currently unavailable. Please try again."
            );
        }

        throw new Error("Unable to process your question.");
    }

    return await response.json();
}


// Create a conversation entry

function createChatTurn(query) {
    const turn = document.createElement("article");
    turn.className = "chat-turn";

    const question = document.createElement("p");
    question.className = "chat-question";
    question.textContent = query;

    turn.appendChild(question);
    chatHistory.appendChild(turn);

    return turn;
}


// Reset the active response

function resetResponse() {
    resultsPanel.hidden = true;
    answerCard.hidden = true;
    citationsPanel.hidden = true;

    answerText.textContent = "";
    statusMessage.textContent = "";
    statusMessage.classList.remove("is-loading");

    citationList.replaceChildren();
}


// Archive completed responses

function archiveChatResponse(turn) {
    const followLatest = isNearBottom();
    const response = resultsPanel.cloneNode(true);

    const elements = [
        response,
        ...response.querySelectorAll("[id]")
    ];

    elements.forEach(element => {
        if (element.id) {
            element.classList.add(element.id);
            element.removeAttribute("id");
        }
    });

    const archivedStatus = response.querySelector(".status-message");

    archivedStatus.removeAttribute("role");
    archivedStatus.removeAttribute("aria-live");

    resultsPanel.hidden = true;
    turn.appendChild(response);

    if (followLatest) {
        scrollToLatest();
    }
}


// Progressive answer animation

async function animateAnswer(text) {
    const followLatest = isNearBottom();

    answerText.textContent = "";
    answerCard.hidden = false;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion) {
        answerText.textContent = text;

        if (followLatest) {
            scrollToLatest();
        }

        return;
    }

    if (followLatest) {
        scrollToLatest();
    }

    const words = text.split(/(\s+)/);
    const batchSize = Math.max(2, Math.ceil(words.length / 100));

    for (let i = 0; i < words.length; i += batchSize) {
        const shouldScroll = isNearBottom();

        answerText.textContent +=
            words.slice(i, i + batchSize).join("");

        if (shouldScroll) {
            scrollToLatest();
        }

        await new Promise(resolve => setTimeout(resolve, 25));
    }
}


// Render expandable supporting sources

function renderCitations(citations) {
    const followLatest = isNearBottom();

    citationList.replaceChildren();
    citationsPanel.hidden = citations.length === 0;

    citations.forEach((citation, index) => {
        const card = document.createElement("details");
        card.className = "citation-card";

        const heading = document.createElement("summary");
        heading.textContent =
            `Source ${index + 1} — ${citation.chunk_id}`;

        const excerpt = document.createElement("p");
        excerpt.textContent = citation.excerpt;

        card.append(heading, excerpt);

        try {
            const url = new URL(citation.source_url);

            if (
                url.protocol === "https:" &&
                url.hostname === "eur-lex.europa.eu" &&
                !url.username &&
                !url.password &&
                !url.port
            ) {
                const link = document.createElement("a");

                link.href = url.href;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
                link.textContent = "View official source ↗";

                card.appendChild(link);
            }
        } catch {
            // Keep the evidence visible if its URL is invalid.
        }

        citationList.appendChild(card);
    });

    if (followLatest) {
        scrollToLatest();
    }
}


// Main conversation workflow

form.addEventListener("submit", async event => {
    event.preventDefault();

    const query = queryInput.value.trim();

    if (!query || query.length > 500 || isProcessing) {
        return;
    }

    const turn = createChatTurn(query);

    setBusy(true);
    resetResponse();

    queryInput.value = "";
    resizeQuery();

    resultsPanel.hidden = false;
    statusMessage.textContent = "Searching legal evidence";
    statusMessage.classList.add("is-loading");

    scrollToLatest();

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
        answerCard.hidden = true;
        citationsPanel.hidden = true;

        statusMessage.textContent =
            error.message || "An unexpected error occurred.";

    } finally {
        statusMessage.classList.remove("is-loading");

        archiveChatResponse(turn);
        resetResponse();
        setBusy(false);
    }
});


// Keyboard shortcuts

queryInput.addEventListener("keydown", event => {
    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {
        event.preventDefault();

        if (!isProcessing) {
            form.requestSubmit();
        }
    }
});


// Suggested research questions

suggestions.forEach(button => {
    button.addEventListener("click", () => {
        if (isProcessing) {
            return;
        }

        queryInput.value = button.dataset.query;
        resizeQuery();
        form.requestSubmit();
    });
});


// Start a new conversation

newChatButton.addEventListener("click", () => {
    if (isProcessing) {
        return;
    }

    chatHistory.replaceChildren();

    resetResponse();

    queryInput.value = "";
    resizeQuery();

    setBusy(false);

    conversation.scrollTop = 0;
    queryInput.focus();
});