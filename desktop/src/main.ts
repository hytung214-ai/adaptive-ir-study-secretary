import { invoke } from "@tauri-apps/api/core";
import "./styles.css";

type Json = Record<string, any>;

const state = {
  bridgeUrl: "http://127.0.0.1:8765",
  lastSources: [] as Json[],
  lastContext: "",
  skills: [] as Json[],
  language: (localStorage.getItem("uiLanguage") || "en") as "en" | "zh",
};

const copy = {
  en: {
    brandTitle: "Study Secretary",
    brandSub: "Skill-native IR agent",
    skills: "Skills",
    quickActions: "Quick Actions",
    dailyPlan: "Daily Plan",
    pending: "Pending Updates",
    reviews: "Reviews",
    concept: "Concept: RAG",
    eyebrow: "Adaptive IR Study Secretary",
    heading: "Ask, retrieve, or run a skill",
    settings: "Settings",
    runtime: "Runtime",
    sources: "Sources",
    context: "Retrieved Context",
    input: "Ask a question or run a command, for example: run: ls notes",
    ask: "Send",
    ready: "Ready",
    starting: "Starting bridge...",
    unavailable: "Bridge unavailable",
    noSources: "No sources yet.",
    noActionSources: "No sources returned for this action.",
    contextIdle: "Ask a question to inspect retrieved context.",
    noContext: "No context returned for this action.",
    bridgeReady: "Desktop bridge is ready. Ask a question or choose a skill.",
    bridgeFail: "Could not reach the Python bridge. Start it manually with `python desktop_bridge.py` and try again.",
    thinking: "Thinking...",
    thinkingMsg: "Working through the agent...",
    running: "Running skill...",
    settingsTitle: "Settings",
    language: "Language",
    english: "English",
    chinese: "中文",
    close: "Close",
    modelNote: "Natural questions use retrieval. Commands such as `run: ls notes`, `!pwd`, `daily plan`, and `show reviews` are routed through skills.",
  },
  zh: {
    brandTitle: "学习秘书",
    brandSub: "Skill-native IR 智能体",
    skills: "技能",
    quickActions: "快捷操作",
    dailyPlan: "每日计划",
    pending: "待处理更新",
    reviews: "复习",
    concept: "概念：RAG",
    eyebrow: "自适应 IR 学习秘书",
    heading: "提问、检索或运行技能",
    settings: "设置",
    runtime: "运行状态",
    sources: "来源",
    context: "检索上下文",
    input: "输入问题或命令，例如：run: ls notes",
    ask: "发送",
    ready: "就绪",
    starting: "正在启动 bridge...",
    unavailable: "Bridge 不可用",
    noSources: "还没有来源。",
    noActionSources: "这个操作没有返回来源。",
    contextIdle: "提问后可查看检索上下文。",
    noContext: "这个操作没有返回上下文。",
    bridgeReady: "桌面 bridge 已就绪。可以提问或选择一个技能。",
    bridgeFail: "无法连接 Python bridge。请手动运行 `python desktop_bridge.py` 后重试。",
    thinking: "思考中...",
    thinkingMsg: "正在通过 agent 处理...",
    running: "正在运行技能...",
    settingsTitle: "设置",
    language: "语言",
    english: "English",
    chinese: "中文",
    close: "关闭",
    modelNote: "自然语言问题会使用检索回答。`run: ls notes`、`!pwd`、`daily plan`、`show reviews` 等命令会交给技能处理。",
  },
};

document.querySelector<HTMLDivElement>("#app")!.innerHTML = `
  <main class="shell">
    <aside class="sidebar">
      <div class="brand">
        <span class="brandMark">IR</span>
        <div>
          <h1 data-i18n="brandTitle">Study Secretary</h1>
          <p data-i18n="brandSub">Skill-native IR agent</p>
        </div>
      </div>
      <section class="panel">
        <div class="panelTitle" data-i18n="skills">Skills</div>
        <div id="skillsList" class="skillList"></div>
      </section>
      <section class="panel">
        <div class="panelTitle" data-i18n="quickActions">Quick Actions</div>
        <button id="dailyPlanBtn" class="actionBtn" data-i18n="dailyPlan">Daily Plan</button>
        <button id="pendingBtn" class="actionBtn" data-i18n="pending">Pending Updates</button>
        <button id="reviewsBtn" class="actionBtn" data-i18n="reviews">Reviews</button>
        <button id="conceptBtn" class="actionBtn" data-i18n="concept">Concept: RAG</button>
      </section>
    </aside>

    <section class="workspace">
      <header class="topbar">
        <div>
          <div class="eyebrow" data-i18n="eyebrow">Adaptive IR Study Secretary</div>
          <h2 data-i18n="heading">Ask, retrieve, or run a skill</h2>
        </div>
        <div class="topbarActions">
          <button id="settingsBtn" class="settingsBtn" type="button" data-i18n="settings">Settings</button>
          <div id="statusBadge" class="statusBadge">Starting bridge...</div>
        </div>
      </header>

      <section id="conversation" class="conversation"></section>

      <form id="askForm" class="composer">
        <input id="askInput" autocomplete="off" placeholder="Ask a question or run a command, for example: run: ls notes" />
        <button id="askBtn" type="submit" data-i18n="ask">Send</button>
      </form>
    </section>

    <aside class="rightbar">
      <section class="panel statusPanel">
        <div class="panelTitle" data-i18n="runtime">Runtime</div>
        <pre id="runtimeStatus">Loading...</pre>
      </section>
      <section class="panel">
        <div class="panelTitle" data-i18n="sources">Sources</div>
        <div id="sourcesList" class="sourcesList empty">No sources yet.</div>
      </section>
      <section class="panel contextPanel">
        <div class="panelTitle" data-i18n="context">Retrieved Context</div>
        <pre id="contextBox">Ask a question to inspect retrieved context.</pre>
      </section>
    </aside>
  </main>

  <div id="settingsModal" class="modal hidden" role="dialog" aria-modal="true">
    <div class="modalScrim"></div>
    <section class="modalPanel">
      <header class="modalHeader">
        <h3 data-i18n="settingsTitle">Settings</h3>
        <button id="settingsCloseBtn" class="iconBtn" type="button">x</button>
      </header>
      <div class="settingRow">
        <label for="languageSelect" data-i18n="language">Language</label>
        <select id="languageSelect">
          <option value="en">English</option>
          <option value="zh">中文</option>
        </select>
      </div>
      <p class="settingsNote" data-i18n="modelNote">Model and retrieval setup still live in the Python CLI for now. The desktop app uses the current project config and local bridge.</p>
      <button id="settingsDoneBtn" class="actionBtn primaryAction" type="button" data-i18n="close">Close</button>
    </section>
  </div>
`;

const conversation = byId("conversation");
const askForm = byId<HTMLFormElement>("askForm");
const askInput = byId<HTMLInputElement>("askInput");
const statusBadge = byId("statusBadge");
const runtimeStatus = byId("runtimeStatus");
const skillsList = byId("skillsList");
const sourcesList = byId("sourcesList");
const contextBox = byId("contextBox");
const settingsModal = byId("settingsModal");
const languageSelect = byId<HTMLSelectElement>("languageSelect");

askForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = askInput.value.trim();
  if (!query) return;
  askInput.value = "";
  appendMessage("user", query);
  await runAgentTurn(query);
});

byId("dailyPlanBtn").addEventListener("click", () => runTaskButton("daily_plan", {}));
byId("pendingBtn").addEventListener("click", () => runTaskButton("pending", {}));
byId("reviewsBtn").addEventListener("click", () => runTaskButton("reviews", {}));
byId("conceptBtn").addEventListener("click", () => runTaskButton("concept", { concept: "RAG" }));
byId("settingsBtn").addEventListener("click", openSettings);
byId("settingsCloseBtn").addEventListener("click", closeSettings);
byId("settingsDoneBtn").addEventListener("click", closeSettings);
settingsModal.addEventListener("click", (event) => {
  if ((event.target as HTMLElement).classList.contains("modalScrim")) {
    closeSettings();
  }
});
languageSelect.addEventListener("change", () => {
  state.language = languageSelect.value as "en" | "zh";
  localStorage.setItem("uiLanguage", state.language);
  applyLanguage();
});

boot();

async function boot() {
  try {
    state.bridgeUrl = await invoke<string>("bridge_url");
  } catch {
    state.bridgeUrl = "http://127.0.0.1:8765";
  }
  await waitForBridge();
  await refreshStatus();
  await loadSkills();
  applyLanguage();
  appendMessage("agent", t("bridgeReady"));
}

async function waitForBridge() {
  setStatus(t("starting"));
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch(`${state.bridgeUrl}/health`);
      if (response.ok) {
        setStatus(t("ready"));
        return;
      }
    } catch {
      // Bridge is still starting.
    }
    await sleep(250);
  }
  setStatus(t("unavailable"));
  appendMessage("agent", t("bridgeFail"));
}

async function refreshStatus() {
  try {
    const response = await fetch(`${state.bridgeUrl}/status`);
    const data = await response.json();
    runtimeStatus.textContent = `Answer: ${data.answer_model}\nRetrieval: ${data.retrieval}`;
  } catch (error) {
    runtimeStatus.textContent = `Status unavailable: ${String(error)}`;
  }
}

async function loadSkills() {
  const result = await postTask({ task: "skills" });
  state.skills = result.skills || [];
  skillsList.innerHTML = "";
  for (const skill of state.skills) {
    const item = document.createElement("button");
    item.className = "skillItem";
    item.type = "button";
    item.innerHTML = `<span>${escapeHtml(skill.name)}</span><small>${escapeHtml(skill.source)}</small>`;
    item.title = skill.description;
    item.addEventListener("click", () => describeSkill(skill));
    skillsList.appendChild(item);
  }
}

async function runAgentTurn(query: string) {
  setStatus(t("thinking"));
  appendMessage("agent pending", t("thinkingMsg"));
  try {
    const result = await postTask({ task: "agent", text: query });
    replacePending(result.answer || result.text || result.message || result.error || JSON.stringify(result, null, 2));
    updateEvidence(result);
  } catch (error) {
    replacePending(`Request failed: ${String(error)}`);
  } finally {
    setStatus(t("ready"));
    await refreshStatus();
  }
}

async function runTaskButton(task: string, payload: Json) {
  setStatus(t("running"));
  try {
    const result = await postTask({ task, ...payload });
    const text = result.plan || result.text || result.reviews || result.summary || result.message || result.error || JSON.stringify(result, null, 2);
    appendMessage("agent", text);
    updateEvidence(result);
  } catch (error) {
    appendMessage("agent", `Request failed: ${String(error)}`);
  } finally {
    setStatus(t("ready"));
  }
}

function describeSkill(skill: Json) {
  appendMessage(
    "agent",
    `${skill.name}\n${skill.description}\nInputs: ${(skill.input_fields || []).join(", ") || "none"}\nOutput: ${skill.output}`
  );
}

async function postTask(payload: Json): Promise<Json> {
  const response = await fetch(`${state.bridgeUrl}/task`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  return response.json();
}

function updateEvidence(result: Json) {
  state.lastSources = result.sources || [];
  state.lastContext = result.context || "";
  if (state.lastSources.length === 0) {
    sourcesList.className = "sourcesList empty";
    sourcesList.textContent = t("noActionSources");
  } else {
    sourcesList.className = "sourcesList";
    sourcesList.innerHTML = state.lastSources
      .map((source) => `<div class="sourceCard">
        <strong>${escapeHtml(source.file_path)}#${escapeHtml(source.chunk_id)}</strong>
        <span>${escapeHtml(source.source_type)} · score=${Number(source.score).toFixed(2)}</span>
      </div>`)
      .join("");
  }
  contextBox.textContent = state.lastContext || t("noContext");
}

function appendMessage(role: string, text: string) {
  const message = document.createElement("article");
  message.className = `message ${role}`;
  message.textContent = text;
  conversation.appendChild(message);
  conversation.scrollTop = conversation.scrollHeight;
}

function replacePending(text: string) {
  const pending = conversation.querySelector<HTMLElement>(".message.pending");
  if (pending) {
    pending.className = "message agent";
    pending.textContent = text;
    conversation.scrollTop = conversation.scrollHeight;
    return;
  }
  appendMessage("agent", text);
}

function setStatus(text: string) {
  statusBadge.textContent = text;
}

function openSettings() {
  languageSelect.value = state.language;
  settingsModal.classList.remove("hidden");
}

function closeSettings() {
  settingsModal.classList.add("hidden");
}

function applyLanguage() {
  document.querySelectorAll<HTMLElement>("[data-i18n]").forEach((element) => {
    const key = element.dataset.i18n || "";
    element.textContent = t(key);
  });
  askInput.placeholder = t("input");
  if (sourcesList.classList.contains("empty")) {
    sourcesList.textContent = t("noSources");
  }
  if (!state.lastContext) {
    contextBox.textContent = t("contextIdle");
  }
  if (statusBadge.textContent === copy.en.ready || statusBadge.textContent === copy.zh.ready) {
    setStatus(t("ready"));
  }
}

function t(key: string): string {
  return (copy[state.language] as Record<string, string>)[key] || key;
}

function byId<T extends HTMLElement = HTMLElement>(id: string): T {
  return document.getElementById(id) as T;
}

function sleep(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function escapeHtml(value: any): string {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
