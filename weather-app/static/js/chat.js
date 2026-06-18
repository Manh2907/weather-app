/* static/js/chat.js
 * Xử lý giao diện chat: gửi câu hỏi tới /api/chat, hiển thị câu trả lời từ AI.
 */

const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");

let history = [];

function appendMessage(text, role) {
  const div = document.createElement("div");
  div.className = `msg ${role === "user" ? "msg-user" : "msg-bot"}`;
  div.textContent = text;
  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return div;
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;

  appendMessage(message, "user");
  chatInput.value = "";
  chatInput.disabled = true;

  const loadingEl = appendMessage("Đang trả lời…", "bot");
  loadingEl.classList.add("msg-loading");

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history }),
    });
    const data = await res.json();

    loadingEl.classList.remove("msg-loading");
    loadingEl.textContent = data.answer || data.error || "Không có phản hồi.";

    history.push({ role: "user", content: message });
    history.push({ role: "assistant", content: data.answer || "" });
    // Giữ lịch sử ở mức vừa phải để tránh payload quá lớn
    if (history.length > 20) history = history.slice(-20);
  } catch (err) {
    loadingEl.classList.remove("msg-loading");
    loadingEl.textContent = "Đã có lỗi xảy ra, vui lòng thử lại.";
    console.error(err);
  } finally {
    chatInput.disabled = false;
    chatInput.focus();
  }
});
