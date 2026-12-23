const API_URL = "http://127.0.0.1:8000";

const chat = document.getElementById("chat");
const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("question");
const sendBtn = document.getElementById("sendBtn");
const pdfFile = document.getElementById("pdfFile");
const uploadStatus = document.getElementById("uploadStatus");

let topicId = null;

// Add a message to the chat
function addMessage(text, sender, imageUrl = null) {
    const welcome = document.querySelector(".welcome");
    if (welcome) welcome.remove();

    const message = document.createElement("div");
    message.className = `message ${sender}`;

    const paragraph = document.createElement("p");
    paragraph.textContent = text;
    message.appendChild(paragraph);

    if (imageUrl) {
        const image = document.createElement("img");
        image.src = `${API_URL}${imageUrl}`;
        image.alt = "Relevant study diagram";
        image.onerror = () => image.remove();
        message.appendChild(image);
    }

    chat.appendChild(message);
    chat.scrollTop = chat.scrollHeight;

    return message;
}

// Send a question to the backend
chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = questionInput.value.trim();
    if (!question) return;
    if (!topicId) {
        addMessage("Upload a PDF first.", "bot");
        return;
    }

    addMessage(question, "user");

    questionInput.value = "";
    sendBtn.disabled = true;
    sendBtn.textContent = "...";

    const loadingMessage = addMessage("Thinking...", "bot");

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ topicId, question })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(typeof data.detail === "string"
                ? data.detail
                : "Questions must be 2 to 500 characters.");
        }

        loadingMessage.remove();

        const imageUrl = data.image ? data.image.image_url : null;
        addMessage(data.answer, "bot", imageUrl);

    } catch (error) {
        loadingMessage.textContent = error.message;
        console.error(error);
    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "➤";
        questionInput.focus();
    }
});

// Upload a PDF
pdfFile.addEventListener("change", async () => {
    const file = pdfFile.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    uploadStatus.textContent = "Uploading PDF...";

    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "PDF upload failed.");
        }

        topicId = data.topicId;
        uploadStatus.textContent = `✓ ${file.name} ready`;
        addMessage(`Your PDF "${file.name}" has been uploaded successfully. Ask me a question about it!`, "bot");

    } catch (error) {
        uploadStatus.textContent = "Upload failed";
        addMessage(error.message, "bot");
        console.error(error);
    }
});