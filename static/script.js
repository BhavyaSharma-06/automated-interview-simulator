const userForm = document.getElementById("user-form");
const messageForm = document.getElementById("message-form");
const chatBox = document.getElementById("chat-box");
const chat = document.getElementById("chat");

let userName = "";
let jobRole = "";

// Create download button (initially hidden)
const downloadBtn = document.createElement("button");
downloadBtn.id = "download-btn";
downloadBtn.textContent = "📥 Download Interview Summary";
downloadBtn.classList.add("hidden");
downloadBtn.onclick = () => {
  window.open("/download", "_blank");
};
chatBox.appendChild(downloadBtn);

// Append new messages to chat
function addMessage(text, sender) {
  const msg = document.createElement("div");
  msg.classList.add("message", sender);
  msg.innerHTML = text; // Changed to innerHTML to support clean HTML if needed
  chat.appendChild(msg);
  chat.scrollTop = chat.scrollHeight;

  // Show download button if interview ended
  if (text.toLowerCase().includes("interview ended") || text.includes("Download Interview Summary")) {
    downloadBtn.classList.remove("hidden");
  }
}

// Handle form to start interview
userForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  userName = document.getElementById("name").value;
  jobRole = document.getElementById("role").value;

  userForm.classList.add("hidden");
  chatBox.classList.remove("hidden");

  addMessage(`Hi ${userName}! Let's start your interview for "${jobRole}".`, "bot");

  const response = await fetch("/start", {
    method: "POST",
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ name: userName, role: jobRole })
  });

  const data = await response.json();
  addMessage(data.reply, "bot");
});

// Handle message replies
messageForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const userMessage = document.getElementById("message").value;
  addMessage(userMessage, "user");
  document.getElementById("message").value = "";

  // Typing...
  const typingIndicator = document.createElement("div");
  typingIndicator.classList.add("message", "bot");
  typingIndicator.textContent = "Typing...";
  chat.appendChild(typingIndicator);
  chat.scrollTop = chat.scrollHeight;

  // Fetch bot response
  const response = await fetch("/reply", {
    method: "POST",
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ message: userMessage })
  });

  const data = await response.json();

  // Replace typing... with bot reply
  chat.removeChild(typingIndicator);
  addMessage(data.reply, "bot");
});
