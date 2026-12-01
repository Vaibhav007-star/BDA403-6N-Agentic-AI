const state = {
  sessionId: null,
  presets: [],
  activePersonaId: "socratic_tutor",
  activePersona: null,
  customPayload: null,
};

const el = {
  presetList: document.getElementById("presetList"),
  providerSelect: document.getElementById("providerSelect"),
  tempRange: document.getElementById("tempRange"),
  tempValue: document.getElementById("tempValue"),
  systemPromptPreview: document.getElementById("systemPromptPreview"),
  copyPromptBtn: document.getElementById("copyPromptBtn"),
  activeName: document.getElementById("activeName"),
  activeRole: document.getElementById("activeRole"),
  providerBadge: document.getElementById("providerBadge"),
  objectivesBar: document.getElementById("objectivesBar"),
  chatFeed: document.getElementById("chatFeed"),
  emptyState: document.getElementById("emptyState"),
  emptyAudience: document.getElementById("emptyAudience"),
  startersGrid: document.getElementById("startersGrid"),
  chatForm: document.getElementById("chatForm"),
  messageInput: document.getElementById("messageInput"),
  sendBtn: document.getElementById("sendBtn"),
  resetBtn: document.getElementById("resetBtn"),
  exportBtn: document.getElementById("exportBtn"),
  customModal: document.getElementById("customModal"),
  openCustomModalBtn: document.getElementById("openCustomModalBtn"),
  closeCustomModalBtn: document.getElementById("closeCustomModalBtn"),
  cancelCustomBtn: document.getElementById("cancelCustomBtn"),
  customPersonaForm: document.getElementById("customPersonaForm"),
  toast: document.getElementById("toast"),
};

function showToast(msg) {
  el.toast.textContent = msg;
  el.toast.classList.remove("hidden");
  setTimeout(() => el.toast.classList.add("hidden"), 2200);
}

function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderMarkdownLite(text) {
  let html = escapeHtml(text);
  html = html.replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>");
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
  html = html.replace(/\n/g, "<br />");
  return html;
}

function renderPresets() {
  el.presetList.innerHTML = "";
  for (const p of state.presets) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `preset-card ${state.activePersonaId === p.id ? "active" : ""}`;
    btn.innerHTML = `
      <div class="preset-card-title">${escapeHtml(p.name)}</div>
      <div class="preset-card-role">${escapeHtml(p.role)}</div>
    `;
    btn.addEventListener("click", () => selectPreset(p.id));
    el.presetList.appendChild(btn);
  }
}

function renderWorkspaceHeader(data) {
  const persona = data.persona;
  state.activePersona = persona;
  el.activeName.textContent = persona.name;
  el.activeRole.textContent = `Acting as a ${persona.role}`;
  el.providerBadge.textContent = data.provider.toUpperCase();
  el.systemPromptPreview.textContent = data.system_prompt;
  el.emptyAudience.textContent = `Target audience: ${persona.target_audience}`;

  el.objectivesBar.innerHTML = "";
  const objs = persona.objectives || [];
  for (const obj of objs) {
    const chip = document.createElement("span");
    chip.className = "obj-chip";
    chip.textContent = obj;
    el.objectivesBar.appendChild(chip);
  }
  el.objectivesBar.classList.toggle("hidden", objs.length === 0);
}

function renderChat(history) {
  const existingMsgs = el.chatFeed.querySelectorAll(".message");
  existingMsgs.forEach((node) => node.remove());

  if (!history || history.length === 0) {
    el.emptyState.classList.remove("hidden");
    el.startersGrid.innerHTML = "";
    const starters = (state.activePersona && state.activePersona.conversation_starters) || [];
    for (const s of starters) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "starter-btn";
      btn.textContent = s;
      btn.addEventListener("click", () => sendMessage(s));
      el.startersGrid.appendChild(btn);
    }
    return;
  }

  el.emptyState.classList.add("hidden");
  for (const turn of history) {
    const card = document.createElement("div");
    card.className = `message ${turn.role}`;
    const label = turn.role === "user" ? "You" : state.activePersona?.name || "Assistant";
    card.innerHTML = `
      <div class="msg-meta">${escapeHtml(label)}</div>
      <div>${renderMarkdownLite(turn.content)}</div>
    `;
    el.chatFeed.appendChild(card);
  }
  el.chatFeed.scrollTop = el.chatFeed.scrollHeight;
}

async function syncSession() {
  const payload = {
    session_id: state.sessionId,
    persona_id: state.activePersonaId,
    custom_persona: state.activePersonaId === "custom" ? state.customPayload : null,
    provider: el.providerSelect.value,
    temperature: parseFloat(el.tempRange.value),
  };

  const res = await fetch("/api/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    showToast(err.detail || "Failed to update session.");
    return;
  }
  const data = await res.json();
  state.sessionId = data.session_id;
  renderPresets();
  renderWorkspaceHeader(data);
  renderChat(data.history);
}

async function selectPreset(id) {
  state.activePersonaId = id;
  await syncSession();
}

async function sendMessage(text) {
  const cleaned = text.trim();
  if (!cleaned) return;

  el.sendBtn.disabled = true;
  el.messageInput.value = "";
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: state.sessionId, message: cleaned }),
    });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.detail || "Chat request failed.");
      return;
    }
    el.providerBadge.textContent = data.provider.toUpperCase();
    renderChat(data.history);
  } finally {
    el.sendBtn.disabled = false;
    el.messageInput.focus();
  }
}

el.chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(el.messageInput.value);
});

el.messageInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage(el.messageInput.value);
  }
});

el.providerSelect.addEventListener("change", syncSession);
el.tempRange.addEventListener("input", () => {
  el.tempValue.textContent = el.tempRange.value;
});
el.tempRange.addEventListener("change", syncSession);

el.resetBtn.addEventListener("click", async () => {
  if (!state.sessionId) return;
  await fetch("/api/reset", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: state.sessionId }),
  });
  renderChat([]);
  showToast("Conversation cleared.");
});

el.exportBtn.addEventListener("click", () => {
  if (!state.sessionId) return;
  window.location.href = `/api/export/${state.sessionId}`;
});

el.copyPromptBtn.addEventListener("click", async () => {
  await navigator.clipboard.writeText(el.systemPromptPreview.textContent);
  showToast("System instructions copied!");
});

function toggleModal(open) {
  el.customModal.classList.toggle("hidden", !open);
}

el.openCustomModalBtn.addEventListener("click", () => toggleModal(true));
el.closeCustomModalBtn.addEventListener("click", () => toggleModal(false));
el.cancelCustomBtn.addEventListener("click", () => toggleModal(false));

el.customPersonaForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const lines = (id) =>
    document
      .getElementById(id)
      .value.split("\n")
      .map((s) => s.trim())
      .filter(Boolean);

  state.customPayload = {
    name: document.getElementById("cName").value,
    role: document.getElementById("cRole").value,
    tone: document.getElementById("cTone").value,
    target_audience: document.getElementById("cAudience").value,
    objectives: lines("cObjectives"),
    instructions: lines("cInstructions"),
    constraints: lines("cConstraints"),
    output_format: document.getElementById("cOutput").value,
    conversation_starters: ["Give me a quick overview of how you can help."],
  };
  state.activePersonaId = "custom";
  toggleModal(false);
  await syncSession();
  showToast("Custom persona applied!");
});

async function bootstrap() {
  const res = await fetch("/api/personas");
  const data = await res.json();
  state.presets = data.personas || [];
  await syncSession();
}

bootstrap();
