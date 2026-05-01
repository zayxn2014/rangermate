const form = document.getElementById("form");
const input = document.getElementById("input");
const messagesDiv = document.getElementById("messages");
const clearBtn = document.getElementById("clearChat");

const API_KEY = "sk-REDACTED_OPENAI_API_KEY"; // 🔑 ADD YOUR KEY

// Load chat
let chatHistory = JSON.parse(localStorage.getItem("chatHistory")) || [];

// Render old messages
chatHistory.forEach(msg => {
  addMessage(msg.content, msg.role === "user" ? "user" : "ai");
});

/* Add message */
function addMessage(text, type) {
  const div = document.createElement("div");
  div.className = "msg " + type;
  div.innerText = text;
  messagesDiv.appendChild(div);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
  return div;
}

/* Save chat */
function saveChat() {
  localStorage.setItem("chatHistory", JSON.stringify(chatHistory));
}

/* Clear chat button */
clearBtn.addEventListener("click", () => {
  const confirmClear = confirm("Are you sure you want to clear the chat?");

  if (confirmClear) {
    messagesDiv.innerHTML = "";
    chatHistory = [];
    localStorage.removeItem("chatHistory");
  }
});

/* Send message */
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  chatHistory.push({ role: "user", content: text });
  saveChat();

  input.value = "";

  // Typing indicator
  const loading = document.createElement("div");
  loading.className = "msg ai";
  loading.innerText = "Typing...";
  messagesDiv.appendChild(loading);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;

  try {
    const reply = await getAI(chatHistory);

    loading.remove();
    addMessage(reply, "ai");

    chatHistory.push({ role: "assistant", content: reply });
    saveChat();

  } catch (err) {
    console.error(err);
    loading.remove();
    addMessage("⚠️ Error getting response.", "ai");
  }
});

/* AI with memory */
async function getAI(messages) {
  try {
    const res = await fetch("https://api.openai.com/v1/responses", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + API_KEY
      },
      body: JSON.stringify({
        model: "gpt-4.1-mini",
        input: messages.map(m => ({
          role: m.role,
          content: m.content
        }))
      })
    });

    const data = await res.json();
    console.log("API:", data);

    if (!res.ok) {
      return "❌ " + (data.error?.message || "API error");
    }

    const reply = data.output?.[0]?.content?.[0]?.text;

    if (!reply) return "⚠️ No response.";

    return reply;

  } catch (err) {
    console.error(err);
    return "⚠️ Network error.";
  }
}