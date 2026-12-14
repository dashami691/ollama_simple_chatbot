
const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

// Store conversation history
let messages = [];

// Display a message in the chat
function addMessage(content, sender) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", sender);

    if (sender === "bot") {
        // Convert Markdown into HTML and sanitize it
        const html = marked.parse(content);
        messageDiv.innerHTML = DOMPurify.sanitize(html);
    } else {
        // Display user messages as plain text
        messageDiv.textContent = content;
    }

    chatBox.appendChild(messageDiv);

    // Scroll to latest message
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Show loading message
function showLoading() {
    const loadingDiv = document.createElement("div");
    loadingDiv.classList.add("message", "bot");
    loadingDiv.id = "loading";
    loadingDiv.textContent = "Thinking...";

    chatBox.appendChild(loadingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Remove loading message
function removeLoading() {
    const loadingDiv = document.getElementById("loading");

    if (loadingDiv) {
        loadingDiv.remove();
    }
}

// Send message to FastAPI
async function sendMessage() {
    const question = userInput.value.trim();

    if (!question) {
        return;
    }

    // Display user message
    addMessage(question, "user");

    // Add question to conversation history
    messages.push({
        role: "user",
        content: question
    });

    userInput.value = "";
    sendBtn.disabled = true;

    showLoading();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                messages: messages
            })
        });

        if (!response.ok) {
            throw new Error("Failed to get response from server");
        }

        const data = await response.json();

        removeLoading();

        // Display AI response
        addMessage(data.response, "bot");

        // Save AI response in conversation history
        messages.push({
            role: "assistant",
            content: data.response
        });

    } catch (error) {
        removeLoading();
        addMessage(
            "Sorry, something went wrong. Please check whether Ollama is running.",
            "bot"
        );

        console.error(error);

    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

// Send button click
sendBtn.addEventListener("click", sendMessage);

// Send message using Enter key
userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

// Start a new chat
function newChat() {
    messages = [];
    chatBox.innerHTML = "";
    userInput.value = "";
    userInput.focus();
}
