"use strict";

const $ = (selector) => document.querySelector(selector);
const names = {custom: "My program", hello: "Hello, world", calculator: "Calculator", "even-odd": "Even or odd"};
let selected = "custom";
let exercises = [];
let running = false;
let currentWorker = null;
let runTimer = null;
let editorEscape = false;
let previousDraft = null;
const drafts = {};
const fallbackCode = {
  custom: '# Make something that is yours.\nname = input("What is your name? ")\nprint(f"Hello, {name}! Welcome to Student Lab.")\n',
  hello: 'print("Hello from my automated workspace!")\n',
  calculator: 'a = float(input("First number: "))\nb = float(input("Second number: "))\nprint("Sum:", a + b)\n',
  "even-odd": 'number = int(input("Enter an integer: "))\nprint("Even" if number % 2 == 0 else "Odd")\n'
};
const exampleInputs = {custom: "Student", hello: "", calculator: "2\n3\n+", "even-odd": "7"};
const starterCode = id => exercises.find(item => item.id === id)?.source || fallbackCode[id];
function readDraft(id) {
  if (drafts[id]) return drafts[id];
  try {
    const saved = JSON.parse(localStorage.getItem(`studentlab.draft.${id}`));
    if (saved && typeof saved.code === "string" && typeof saved.stdin === "string") return saved;
  } catch { /* Storage can be unavailable. */ }
  return {code: starterCode(id), stdin: exampleInputs[id]};
}
function saveDraft() {
  drafts[selected] = {code: $("#code-editor").value, stdin: $("#program-input").value};
  try {
    localStorage.setItem(`studentlab.draft.${selected}`, JSON.stringify(drafts[selected]));
    $("#draft-status").textContent = "Saved on this device";
  } catch { $("#draft-status").textContent = "Saved for this session only · Download to keep"; }
}
function updateLines() {
  $("#line-numbers").textContent = Array.from({length: $("#code-editor").value.split("\n").length}, (_, i) => i + 1).join("\n");
  $("#line-numbers").scrollTop = $("#code-editor").scrollTop;
}

let activity = [];
try { activity = JSON.parse(localStorage.getItem("studentlab.activity") || "[]"); } catch { /* Browser storage is optional. */ }
if (!Array.isArray(activity)) activity = [];
activity = activity.filter(item => item && names[item.exercise] && Number.isFinite(item.exit_code) && Number.isFinite(item.duration_ms) && !Number.isNaN(Date.parse(item.timestamp))).slice(0, 12);

async function api(path, options) {
  const response = await fetch(path, {...options, signal: AbortSignal.timeout(10000)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "The lab could not complete this request.");
  return result;
}

function toast(message) {
  $("#toast").textContent = message;
  $("#toast").hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { $("#toast").hidden = true; }, 3200);
}

async function refreshStatus() {
  const button = $("#refresh-status");
  button.disabled = true;
  try {
    const status = await api("/api/status");
    $("#connection-error").hidden = true;
    $("#python-status").textContent = `Python ${status.python}`;
    $("#git-status").textContent = status.git ? status.git.replace("git version ", "Git ").split(" (")[0] : "Not installed";
    $("#exercise-status").textContent = `${Object.values(status.exercises).filter(Boolean).length} available`;
    const local = status.environment === "local";
    $("#mode-status").textContent = local ? "Local demo" : "AWS server";
    $("#mode-detail").textContent = local ? "Cloud deployment is separate" : `${status.platform} · EC2 configuration`;
    $("#environment-badge").textContent = status.ready ? (local ? "Local demo · Ready" : "AWS lab · Ready") : "Workspace needs setup";
  } catch {
    $("#connection-error").hidden = false;
    $("#environment-badge").textContent = "Server unavailable";
    ["#python-status", "#git-status", "#exercise-status", "#mode-status"].forEach(selector => { $(selector).textContent = "Unavailable"; });
    $("#mode-detail").textContent = "Retry the connection";
  } finally { button.disabled = false; }
}

function renderActivity() {
  if (!activity.length) return;
  const list = $("#activity-list");
  list.replaceChildren();
  activity.slice(0, 5).forEach(item => {
    const row = document.createElement("div");
    row.className = "activity-item";
    const icon = document.createElement("span");
    icon.className = `activity-indicator${item.exit_code ? " failed" : ""}`;
    icon.textContent = item.exit_code ? "!" : "✓";
    const body = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = names[item.exercise];
    const detail = document.createElement("small");
    detail.textContent = `${item.exit_code ? "Handled a program error" : "Program completed"} · ${item.duration_ms} ms`;
    const time = document.createElement("span");
    time.className = "activity-time";
    time.textContent = new Date(item.timestamp).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
    body.append(title, detail);
    row.append(icon, body, time);
    list.append(row);
  });
}

function setExercise(id) {
  if (running) stopRun("Stopped because you changed programs.");
  selected = names[id] ? id : "custom";
  document.querySelectorAll("[data-exercise]").forEach(item => {
    item.classList.toggle("active", item.dataset.exercise === selected);
    item.setAttribute("aria-pressed", String(item.dataset.exercise === selected));
  });
  const exercise = exercises.find(item => item.id === selected);
  $("#exercise-title").textContent = names[selected];
  $("#exercise-filename").textContent = "main.py";
  $("#exercise-description").textContent = selected === "custom" ? "A blank canvas for your ideas. Write, run, and make it yours." : `${exercise?.description || "Start with this example."} Edit the code below to experiment.`;
  const draft = readDraft(selected);
  $("#code-editor").value = draft.code;
  $("#program-input").value = draft.stdin;
  previousDraft = null;
  $("#undo-reset").hidden = true;
  updateLines();
  saveDraft();
  clearOutput();
}

function clearOutput() {
  $("#terminal-output").textContent = "Write some Python and press “Run code”.";
  $("#run-state").textContent = "Ready when you are";
  $("#execution-meta").textContent = "No program has run yet.";
}

function route() {
  const [page, exercise] = location.hash.slice(1).split("/");
  const view = ["overview", "playground", "deployment"].includes(page) ? page : "overview";
  document.querySelectorAll(".view").forEach(item => { item.hidden = item.id !== `view-${view}`; });
  document.querySelectorAll("[data-nav]").forEach(item => {
    const active = item.dataset.nav === view;
    item.classList.toggle("active", active);
    if (active) item.setAttribute("aria-current", "page"); else item.removeAttribute("aria-current");
  });
  $("#breadcrumb-page").textContent = {overview: "Overview", playground: "Python playground", deployment: "Deployment guide"}[view];
  document.title = `${$("#breadcrumb-page").textContent} · Student Lab`;
  if (view !== "deployment") { document.body.classList.remove("presentation"); $("#presentation-toggle").textContent = "Enter presentation mode"; }
  if (view === "playground") setExercise(exercise || selected);
  window.scrollTo({top: 0});
}

function finishRun() {
  clearTimeout(runTimer);
  currentWorker?.terminate();
  currentWorker = null;
  running = false;
  $("#run-button").disabled = false;
  $("#stop-code").disabled = true;
}
function stopRun(message = "Stopped. Your code and input are still saved.") {
  if (!running) return;
  finishRun();
  $("#run-state").textContent = "Stopped";
  $("#terminal-output").textContent = message;
  $("#execution-meta").textContent = "Runtime terminated. Edit your code and run again.";
  $("#runtime-status").textContent = "Ready for a fresh run";
}
function runCode() {
  if (running) return;
  const code = $("#code-editor").value;
  if (!code.trim()) { toast("Write some Python first."); return; }
  saveDraft();
  running = true;
  $("#run-button").disabled = true;
  $("#stop-code").disabled = false;
  $("#run-state").textContent = "Loading Python…";
  $("#terminal-output").textContent = "Preparing your browser Python runtime. The first run may take a moment…";
  $("#execution-meta").textContent = "Your code runs in this browser, not on the host server.";
  $("#runtime-status").textContent = "Loading Python…";
  const id = selected;
  let worker;
  try { worker = new Worker("/python-worker.js", {type: "module"}); }
  catch (error) {
    finishRun();
    $("#run-state").textContent = "Could not start";
    $("#terminal-output").textContent = error.message;
    return;
  }
  currentWorker = worker;
  runTimer = setTimeout(() => stopRun("Python did not load within 60 seconds. Check the connection and try again."), 60000);
  worker.onmessage = ({data}) => {
    if (worker !== currentWorker) return;
    if (data.type === "ready") {
      clearTimeout(runTimer);
      $("#runtime-status").textContent = `Python ${data.version} · Browser runtime`;
      $("#run-state").textContent = "Running…";
      $("#terminal-output").textContent = "Running main.py…";
      runTimer = setTimeout(() => stopRun("Execution stopped after 10 seconds. Check for an infinite loop or reduce the amount of work."), 10000);
    } else if (data.type === "result") {
      finishRun();
      $("#terminal-output").textContent = (data.stdout + (data.stderr ? `\n${data.stderr}` : "")).trim() || "Program completed with no output.";
      $("#run-state").textContent = data.exit_code === 0 ? "Completed" : "Python error";
      $("#execution-meta").textContent = `Exit code ${data.exit_code} · ${data.duration_ms} ms · main.py`;
      activity.unshift({exercise: id, exit_code: data.exit_code, duration_ms: data.duration_ms, timestamp: new Date().toISOString()});
      activity = activity.slice(0, 12);
      try { localStorage.setItem("studentlab.activity", JSON.stringify(activity)); } catch { /* Optional. */ }
      renderActivity();
    } else if (data.type === "error") {
      finishRun();
      $("#run-state").textContent = "Runtime error";
      $("#terminal-output").textContent = data.message;
      $("#runtime-status").textContent = "Try running again";
    }
  };
  worker.onerror = () => {
    finishRun();
    $("#run-state").textContent = "Runtime unavailable";
    $("#terminal-output").textContent = "Python could not start. Reload the page and try again. If the runtime files are missing, run python3 scripts/vendor_pyodide.py on the server.";
    $("#runtime-status").textContent = "Runtime unavailable";
  };
  worker.postMessage({code, stdin: $("#program-input").value});
}
$("#run-button").addEventListener("click", runCode);
$("#stop-code").addEventListener("click", () => stopRun());
$("#code-editor").addEventListener("input", () => { updateLines(); saveDraft(); });
$("#program-input").addEventListener("input", saveDraft);
$("#code-editor").addEventListener("scroll", updateLines);
$("#code-editor").addEventListener("keydown", event => {
  const editor = event.target;
  if (event.key === "Escape") { editorEscape = true; return; }
  if (event.key === "Tab" && !event.shiftKey && !editorEscape) {
    event.preventDefault();
    editor.setRangeText("    ", editor.selectionStart, editor.selectionEnd, "end");
    updateLines(); saveDraft();
  } else if (event.key === "Enter" && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    const line = editor.value.slice(0, editor.selectionStart).split("\n").pop();
    const indent = line.match(/^\s*/)[0] + (line.trimEnd().endsWith(":") ? "    " : "");
    editor.setRangeText(`\n${indent}`, editor.selectionStart, editor.selectionEnd, "end");
    updateLines(); saveDraft();
  }
  editorEscape = false;
});
document.addEventListener("keydown", event => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter" && !$("#view-playground").hidden) { event.preventDefault(); runCode(); }
});
$("#reset-code").addEventListener("click", () => {
  previousDraft = {code: $("#code-editor").value, stdin: $("#program-input").value};
  $("#code-editor").value = starterCode(selected);
  $("#program-input").value = exampleInputs[selected];
  $("#undo-reset").hidden = false;
  updateLines(); saveDraft();
});
$("#undo-reset").addEventListener("click", () => {
  if (!previousDraft) return;
  $("#code-editor").value = previousDraft.code;
  $("#program-input").value = previousDraft.stdin;
  $("#undo-reset").hidden = true;
  updateLines(); saveDraft();
});
$("#download-code").addEventListener("click", () => {
  const link = document.createElement("a");
  const url = URL.createObjectURL(new Blob([$("#code-editor").value], {type: "text/x-python"}));
  link.href = url; link.download = "main.py";
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$("#import-code").addEventListener("click", () => $("#import-file").click());
$("#import-file").addEventListener("change", async event => {
  const file = event.target.files[0];
  if (!file) return;
  if (file.size > 100000) { toast("Choose a Python file smaller than 100 KB."); return; }
  $("#code-editor").value = await file.text();
  updateLines(); saveDraft();
  event.target.value = "";
  toast("File opened. Your draft is saved on this device.");
});
document.querySelectorAll("[data-exercise]").forEach(button => button.addEventListener("click", () => { location.hash = `playground/${button.dataset.exercise}`; }));
$("#clear-output").addEventListener("click", clearOutput);
$("#refresh-status").addEventListener("click", refreshStatus);
$("#retry-connection").addEventListener("click", refreshStatus);
$("#presentation-toggle").addEventListener("click", () => {
  const active = document.body.classList.toggle("presentation");
  $("#presentation-toggle").textContent = active ? "Exit presentation mode" : "Enter presentation mode";
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape") { document.body.classList.remove("presentation"); $("#presentation-toggle").textContent = "Enter presentation mode"; }
});
document.querySelectorAll("[data-copy]").forEach(button => button.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(button.dataset.copy); toast("Command copied."); }
  catch { toast("Clipboard unavailable. Select and copy the command manually."); }
}));
window.addEventListener("hashchange", route);
renderActivity();
route();
refreshStatus();
api("/api/exercises").then(data => { exercises = data; }).catch(error => toast(error.message));
