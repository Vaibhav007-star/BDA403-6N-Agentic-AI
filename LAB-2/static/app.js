const state = {
  sessionId: null,
  mode: "multi",
};

const el = {
  modelPill: document.getElementById("modelPill"),
  sourcePill: document.getElementById("sourcePill"),
  modeMultiBtn: document.getElementById("modeMultiBtn"),
  modeSingleBtn: document.getElementById("modeSingleBtn"),
  chatStream: document.getElementById("chatStream"),
  welcomeCard: document.getElementById("welcomeCard"),
  chatForm: document.getElementById("chatForm"),
  promptInput: document.getElementById("promptInput"),
  sendBtn: document.getElementById("sendBtn"),
  tempInput: document.getElementById("tempInput"),
  tempVal: document.getElementById("tempVal"),
  turnsInput: document.getElementById("turnsInput"),
  turnsVal: document.getElementById("turnsVal"),
  memoryCount: document.getElementById("memoryCount"),
  memoryMeter: document.getElementById("memoryMeter"),
  memoryList: document.getElementById("memoryList"),
  clearMemoryBtn: document.getElementById("clearMemoryBtn"),
  testErrBtn: document.getElementById("testErrBtn"),
  errResult: document.getElementById("errResult"),
  toast: document.getElementById("toast"),
};

function showToast(text) {
  el.toast.textContent = text;
  el.toast.classList.remove("hidden");
  setTimeout(() => el.toast.classList.add("hidden"), 2400);
}

function escapeHtml(text) {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function renderLite(text) {
  let html = escapeHtml(text);
  html = html.replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>");
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/\n/g, "<br />");
  return html;
}

function appendMessage(role, content, tagLabel) {
  el.welcomeCard.classList.add("hidden");
  const node = document.createElement("div");
  node.className = `msg ${role}`;
  node.innerHTML = `
    <div class="msg-tag">${escapeHtml(tagLabel)}</div>
    <div>${renderLite(content)}</div>
  `;
  el.chatStream.appendChild(node);
  el.chatStream.scrollTop = el.chatStream.scrollHeight;
}

function renderMemory(memory) {
  const count = memory ? memory.length : 0;
  const maxMsgs = Math.max(1, parseInt(el.turnsInput.value, 10)) * 2;
  const pct = Math.min(100, Math.round((count / maxMsgs) * 100));
  if (el.memoryMeter) el.memoryMeter.style.width = `${pct}%`;

  el.memoryCount.textContent = `${count} / ${maxMsgs} stored messages`;
  el.memoryList.innerHTML = "";

  if (!count) {
    el.memoryList.innerHTML = '<div class="memory-empty">No messages in memory yet.</div>';
    return;
  }

  for (const item of memory) {
    const div = document.createElement("div");
    div.className = `mem-item role-${item.role}`;
    const preview = item.content.length > 110 ? `${item.content.slice(0, 110)}...` : item.content;
    div.innerHTML = `
      <div class="mem-role">${escapeHtml(item.role)}</div>
      <div>${escapeHtml(preview)}</div>
    `;
    el.memoryList.appendChild(div);
  }
}

async function syncSession() {
  const res = await fetch("/api/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: state.sessionId,
      temperature: parseFloat(el.tempInput.value),
      max_history_turns: parseInt(el.turnsInput.value, 10),
    }),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.detail || "Configuration error");
    return;
  }
  state.sessionId = data.session_id;
  el.modelPill.textContent = data.model;
  el.sourcePill.textContent = data.source;
  renderMemory(data.memory);
}

function setMode(mode) {
  state.mode = mode;
  el.modeMultiBtn.classList.toggle("active", mode === "multi");
  el.modeSingleBtn.classList.toggle("active", mode === "single");
  showToast(mode === "multi" ? "Multi-Turn Memory enabled" : "Single-Turn Stateless mode");
}

async function sendPrompt(text) {
  const cleaned = text.trim();
  if (!cleaned) return;

  el.sendBtn.disabled = true;
  el.promptInput.value = "";
  const modeTag = state.mode === "single" ? "You · Single-Turn" : "You · Multi-Turn";
  appendMessage("user", cleaned, modeTag);

  const typingNode = document.createElement("div");
  typingNode.className = "msg assistant";
  typingNode.innerHTML = `<div class="msg-tag">Thinking</div><div class="typing-dots"><span></span><span></span><span></span></div>`;
  el.chatStream.appendChild(typingNode);
  el.chatStream.scrollTop = el.chatStream.scrollHeight;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: state.sessionId,
        message: cleaned,
        mode: state.mode,
      }),
    });
    typingNode.remove();
    const data = await res.json();
    if (!res.ok) {
      appendMessage("assistant", `Error: ${data.detail || "Request failed."}`, "Handled Error");
      return;
    }
    const replyTag =
      data.mode === "single" ? "Assistant · Stateless" : "Assistant · With Memory";
    appendMessage("assistant", data.reply, replyTag);
    renderMemory(data.memory);
  } finally {
    if (typingNode.parentNode) typingNode.remove();
    el.sendBtn.disabled = false;
    el.promptInput.focus();
  }
}

el.modeMultiBtn.addEventListener("click", () => setMode("multi"));
el.modeSingleBtn.addEventListener("click", () => setMode("single"));

el.chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendPrompt(el.promptInput.value);
});

el.promptInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendPrompt(el.promptInput.value);
  }
});

document.querySelectorAll(".chip-btn").forEach((btn) => {
  btn.addEventListener("click", () => sendPrompt(btn.dataset.prompt || ""));
});

el.tempInput.addEventListener("input", () => {
  el.tempVal.textContent = el.tempInput.value;
});
el.tempInput.addEventListener("change", syncSession);

el.turnsInput.addEventListener("input", () => {
  el.turnsVal.textContent = el.turnsInput.value;
});
el.turnsInput.addEventListener("change", syncSession);

el.clearMemoryBtn.addEventListener("click", async () => {
  if (!state.sessionId) return;
  await fetch("/api/clear", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: state.sessionId }),
  });
  renderMemory([]);
  showToast("Conversational memory cleared.");
});

el.testErrBtn.addEventListener("click", async () => {
  if (!state.sessionId) return;
  el.testErrBtn.disabled = true;
  try {
    const res = await fetch("/api/test-exception", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: state.sessionId }),
    });
    const data = await res.json();
    el.errResult.classList.remove("hidden");
    el.errResult.innerHTML = `<strong>${escapeHtml(data.caught_exception || "Result")}:</strong> ${escapeHtml(data.message)}<br />Memory after rollback: <strong>${data.rolled_back_memory_count}</strong>`;
  } finally {
    el.testErrBtn.disabled = false;
  }
});

syncSession();
