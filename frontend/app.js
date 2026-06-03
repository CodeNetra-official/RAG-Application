const statusBox = document.querySelector("#status");
const form = document.querySelector("#questionForm");
const questionInput = document.querySelector("#question");
const answerBox = document.querySelector("#answer");
const sourcesBox = document.querySelector("#sources");

async function loadHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    statusBox.textContent = `${data.documents} documents | ${data.chunks} chunks`;
  } catch (error) {
    statusBox.textContent = "Backend not ready";
  }
}

function showSources(sources) {
  sourcesBox.innerHTML = "";

  if (!sources.length) {
    sourcesBox.textContent = "No source chunks returned.";
    return;
  }

  for (const source of sources) {
    const card = document.createElement("article");
    card.className = "source-card";

    const title = document.createElement("div");
    title.className = "source-title";
    title.textContent = source.source;

    const content = document.createElement("p");
    content.className = "source-content";
    content.textContent = source.content;

    card.append(title, content);
    sourcesBox.appendChild(card);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const question = questionInput.value.trim();
  if (!question) return;

  const button = form.querySelector("button");
  button.disabled = true;
  button.textContent = "Asking...";
  answerBox.textContent = "Searching documents and generating an answer...";
  sourcesBox.innerHTML = "";

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    });

    if (!response.ok) {
      throw new Error("Request failed");
    }

    const data = await response.json();
    answerBox.textContent = data.answer;
    showSources(data.sources);
  } catch (error) {
    answerBox.textContent = "Something went wrong. Check the backend terminal and your OpenAI API key.";
  } finally {
    button.disabled = false;
    button.textContent = "Ask";
  }
});

loadHealth();
