const API_BASE = "https://ai-email-writer-9qlf.onrender.com";
const STORAGE_KEY = "ai_email_writer_state_v1";

const state = {
  formInput: { context: "", tone: "Neutral", details: "" },
  versions: [],
  currentIndex: -1,
  loading: false,
};

const el = {
  statusDot: document.getElementById("status-dot"),
  statusText: document.getElementById("status-text"),
  errorBanner: document.getElementById("error-banner"),
  generateForm: document.getElementById("generate-form"),
  regenerateForm: document.getElementById("regenerate-form"),
  context: document.getElementById("context"),
  tone: document.getElementById("tone"),
  details: document.getElementById("details"),
  generateBtn: document.getElementById("generate-btn"),
  resetBtn: document.getElementById("reset-btn"),
  prevBtn: document.getElementById("prev-btn"),
  nextBtn: document.getElementById("next-btn"),
  copyBtn: document.getElementById("copy-btn"),
  versionLabel: document.getElementById("version-label"),
  outSubject: document.getElementById("out-subject"),
  outBody: document.getElementById("out-body"),
  outClosure: document.getElementById("out-closure"),
  addons: document.getElementById("addons"),
  regenBtn: document.getElementById("regen-btn"),
};

function saveState() {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({
      formInput: state.formInput,
      versions: state.versions,
      currentIndex: state.currentIndex,
    })
  );
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw);
    if (parsed.formInput) state.formInput = parsed.formInput;
    if (Array.isArray(parsed.versions)) state.versions = parsed.versions;
    if (typeof parsed.currentIndex === "number") {
      state.currentIndex = parsed.currentIndex;
    }
  } catch {
    // Ignore corrupted local storage
  }
}

function showError(message) {
  if (!message) {
    el.errorBanner.textContent = "";
    el.errorBanner.classList.add("hidden");
    return;
  }
  el.errorBanner.textContent = message;
  el.errorBanner.classList.remove("hidden");
}

function render() {
  el.context.value = state.formInput.context;
  el.tone.value = state.formInput.tone;
  el.details.value = state.formInput.details;

  const hasDraft =
    state.currentIndex >= 0 && state.currentIndex < state.versions.length;
  const current = hasDraft ? state.versions[state.currentIndex] : null;

  el.outSubject.value = current ? current.subject : "";
  el.outBody.value = current ? current.body : "";
  el.outClosure.value = current ? current.closure : "";

  el.outSubject.disabled = !hasDraft || state.loading;
  el.outBody.disabled = !hasDraft || state.loading;
  el.outClosure.disabled = !hasDraft || state.loading;
  el.addons.disabled = !hasDraft || state.loading;
  el.regenBtn.disabled = !hasDraft || state.loading;
  el.copyBtn.disabled = !hasDraft;

  el.generateBtn.disabled = state.loading;
  el.generateBtn.textContent = state.loading ? "Working..." : "Generate Email";
  el.regenBtn.textContent = state.loading ? "Working..." : "Regenerate";

  el.prevBtn.disabled = state.loading || state.currentIndex <= 0;
  el.nextBtn.disabled =
    state.loading || state.currentIndex >= state.versions.length - 1;
  el.versionLabel.textContent = hasDraft
    ? `Draft ${state.currentIndex + 1} of ${state.versions.length}`
    : "No drafts yet";
}

async function checkApiHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error("Unhealthy");
    el.statusDot.className = "dot ok";
    el.statusText.textContent = "API Connected";
  } catch {
    el.statusDot.className = "dot err";
    el.statusText.textContent = "API Offline";
  }
}

async function postJson(path, payload) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

el.generateForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  const context = el.context.value.trim();
  const tone = el.tone.value;
  const details = el.details.value.trim();
  if (!context) {
    showError("Please enter a context or topic.");
    return;
  }

  state.formInput = { context, tone, details };
  state.loading = true;
  render();

  try {
    const email = await postJson("/email/generate", {
      context,
      tone,
      details: details || null,
    });
    state.versions = [email];
    state.currentIndex = 0;
    saveState();
  } catch (err) {
    showError(err.message || "Failed to generate email.");
  } finally {
    state.loading = false;
    render();
  }
});

el.regenerateForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  const addons = el.addons.value.trim();
  if (!addons) {
    showError("Enter what you want changed before regenerating.");
    return;
  }
  if (state.currentIndex < 0) return;

  const current = state.versions[state.currentIndex];
  state.loading = true;
  render();

  try {
    const email = await postJson("/email/regenerate", {
      context: state.formInput.context,
      tone: state.formInput.tone,
      details: state.formInput.details || null,
      previous_email: current,
      addons,
    });
    const nextVersions = [
      ...state.versions.slice(0, state.currentIndex + 1),
      email,
    ];
    state.versions = nextVersions;
    state.currentIndex = nextVersions.length - 1;
    el.addons.value = "";
    saveState();
  } catch (err) {
    showError(err.message || "Failed to regenerate email.");
  } finally {
    state.loading = false;
    render();
  }
});

function syncCurrentEdits() {
  if (state.currentIndex < 0) return;
  state.versions[state.currentIndex] = {
    subject: el.outSubject.value,
    body: el.outBody.value,
    closure: el.outClosure.value,
  };
  saveState();
}

el.outSubject.addEventListener("input", syncCurrentEdits);
el.outBody.addEventListener("input", syncCurrentEdits);
el.outClosure.addEventListener("input", syncCurrentEdits);

el.prevBtn.addEventListener("click", () => {
  if (state.currentIndex > 0) {
    state.currentIndex -= 1;
    saveState();
    render();
  }
});

el.nextBtn.addEventListener("click", () => {
  if (state.currentIndex < state.versions.length - 1) {
    state.currentIndex += 1;
    saveState();
    render();
  }
});

el.copyBtn.addEventListener("click", async () => {
  if (state.currentIndex < 0) return;
  const { subject, body, closure } = state.versions[state.currentIndex];
  const formatted = `Subject: ${subject}\n\n${body}\n\n${closure}`;
  try {
    await navigator.clipboard.writeText(formatted);
    el.copyBtn.textContent = "Copied!";
    setTimeout(() => {
      el.copyBtn.textContent = "Copy";
    }, 1500);
  } catch {
    showError("Could not copy to clipboard.");
  }
});

el.resetBtn.addEventListener("click", () => {
  state.formInput = { context: "", tone: "Neutral", details: "" };
  state.versions = [];
  state.currentIndex = -1;
  el.addons.value = "";
  localStorage.removeItem(STORAGE_KEY);
  showError("");
  render();
});

loadState();
render();
checkApiHealth();
