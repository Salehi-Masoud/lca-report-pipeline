"use strict";
const $ = (id) => document.getElementById(id);
const make = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};

/* ---------------------------------------------------------------- the Python worker */

let worker = null;
let next = 0;
const waiting = new Map();

function ask(call, input) {
  return new Promise((resolve, reject) => {
    waiting.set(++next, { resolve, reject });
    worker.postMessage({ id: next, call, input });
  });
}

async function startEngine() {
  const base = new URL(".", location.href).href;
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
  $("version").textContent = config.version;
  const code = await (await fetch("worker.js?" + config.version)).text();
  worker = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));
  worker.onmessage = ({ data }) => {
    const { resolve, reject } = waiting.get(data.id);
    waiting.delete(data.id);
    if ("failed" in data) reject(new Error(data.failed));
    else resolve(data.result);
  };
  await ask("start", { base, pyodide: config.pyodide, archives: config.archives, forPdf: config.pdf });
  return config;
}

function status(text, busy) {
  $("engine").textContent = text;
  $("engine").classList.toggle("busy", Boolean(busy));
}

status("Preparing the program. The first visit downloads about 15 MB; after that it is faster.", true);
const engine = startEngine().then(
  (config) => { status("Ready."); return config; },
  (error) => {
    status("");
    showError("The program could not be loaded. Check the internet connection, or ask whether your network " +
      "blocks cdn.jsdelivr.net. Then reload the page.\n(" + error.message + ")", $("engine"));
    throw error;
  });
const ready = engine.then(() => true, () => false);

/* ---------------------------------------------------------------- messages */

function showError(text, after) {
  const box = $("error");
  if (after) after.after(box);
  else $("force-box").before(box);
  box.textContent = text;
  box.hidden = !text;
}

async function working(button, text, job) {
  const label = button.textContent;
  button.disabled = true;
  button.textContent = text;
  try {
    return await job();
  } finally {
    button.disabled = false;
    button.textContent = label;
  }
}

/* ---------------------------------------------------------------- files */

let files = [];          // {path, name, kind, role, ...} from describe()
let reading = [];        // chosen, but not read yet: shown in the box at once
let turn = Promise.resolve();       // one change of the list after the other
let folder = 0;
let listed = "";         // the results files whose processes are in the lists

const results = () => files.filter((f) => f.role === "results").map((f) => f.path);
const mode = () => document.querySelector("input[name=mode]:checked")?.value || "add";
const isComparison = () => files.some((f) => f.kind === "products" && f.role === "results") ||
  (results().length > 1 && mode() === "products");

function inTurn(job) {
  turn = turn.then(job).catch((error) => showError(error.message, $("engine")));
  return turn;
}

function addFiles(chosen) {
  if (!chosen.length) return;
  showError("");
  reading.push(...chosen);
  showFiles();
  return inTurn(async () => {
    try {
      if (!await ready) return;                    // the message of the engine stays
      const paths = files.map((f) => f.path);
      for (const file of chosen) {
        const where = "input/" + ++folder;
        await ask("addFile", { folder: where, name: file.name, data: await file.arrayBuffer() });
        paths.push(where + "/" + file.name);
      }
      await describe(paths);
      status("");                                  // the list shows more than "Ready."
    } catch (error) {
      throw new Error("The files could not be read: " + error.message);
    } finally {
      reading = reading.filter((f) => !chosen.includes(f));
      showFiles();
    }
  });
}

function showFiles() {
  $("files").replaceChildren(...files.map(fileRow), ...reading.map((file) => make("li", { className: "reading" },
    make("span", { className: "mark" }), make("div", { className: "what" }, make("b", { textContent: file.name }),
      make("span", { textContent: "Reading the file…" })))));
  const filled = files.length + reading.length > 0;
  $("drop").classList.toggle("filled", filled);
  $("choose").textContent = filled ? "Add more files" : "Choose Excel files";
  $("choose").classList.toggle("primary", !filled);
  $("drop-hint").textContent = filled ? "or drop them here (optional)" : "or drop them here";
  $("example").hidden = filled;
}

async function describe(paths) {
  const found = await ask("describe", { paths });
  if (!found.ok) throw new Error(found.error);
  files = found.files;
  document.querySelector(`input[name=mode][value=${found.mode}]`).checked = true;
  await refresh();
}

const ROLES = { results: "Results", weighting: "Weighted results of the same model", method: "Same model, other method" };

async function refresh() {
  showFiles();
  $("setup").hidden = !files.length;
  $("mode").hidden = results().length < 2;
  $("create").disabled = !results().length;
  $("force-box").hidden = true;
  $("force").checked = false;
  const simple = isComparison() || !results().length;
  $("groups-box").hidden = $("scenarios-box").hidden = simple;
  if (!simple && listed !== results().join("\n")) await listProcesses();
}

function fileRow(file) {
  const what = make("div", { className: "what" }, make("b", { textContent: file.name }));
  const remove = make("button", { type: "button", className: "link", textContent: "Remove" });
  remove.setAttribute("aria-label", "Remove " + file.name);
  remove.onclick = () => inTurn(() => {
    showError("");
    files = files.filter((f) => f.path !== file.path);
    return files.length ? describe(files.map((f) => f.path)) : refresh();
  });
  if (file.error) {
    what.append(make("span", { textContent: file.error }));
    return make("li", { className: "bad" }, make("span", { className: "mark", textContent: "!" }), what, remove);
  }
  const kind = file.kind === "products" ? `comparison of ${file.columns} products`
    : `${file.amount ? file.amount + " · " : ""}${file.columns} processes`;
  const about = [file.product, kind, file.kind === "weighting" && "weighted results",
    (file.method || "method not given").split(" / ")[0]];
  what.append(make("span", { textContent: about.filter(Boolean).join(" · ") }));
  const row = make("li", {}, make("span", { className: "mark", textContent: "✓" }), what);
  if (files.filter((f) => !f.error).length > 1) {
    const select = make("select", {}, ...Object.entries(ROLES).map(([value, text]) =>
      make("option", { value, textContent: text, selected: value === file.role })));
    select.setAttribute("aria-label", "Use of " + file.name);
    select.onchange = () => { file.role = select.value; refresh(); };
    row.append(select);
  }
  row.append(remove);
  return row;
}

/* ---------------------------------------------------------------- groups and scenarios */

let processes = [];

async function listProcesses() {
  const before = new Map([...$("groups").querySelectorAll("input")].map((i) => [i.dataset.name, i.value]));
  const found = await ask("processes", { paths: results() });
  if (!found.ok) {
    processes = [];
    listed = "";
    showError(found.error);
    return;
  }
  showError("");
  processes = found.processes;
  listed = results().join("\n");
  $("share-head").textContent = "Share of " + found.category.toLowerCase();
  $("groups").replaceChildren(...processes.map((p) => {
    const input = make("input", { type: "text", value: before.get(p.name) || "" });
    input.setAttribute("list", "group-names");
    input.setAttribute("aria-label", "Group of " + p.label);
    input.dataset.name = p.name;
    input.onchange = groupNames;
    return make("tr", {}, make("td", { textContent: p.label, title: p.name }),
      make("td", { className: "n", textContent: p.share.toFixed(1).replace("-", "−") + "%" }), make("td", {}, input));
  }));
  $("scenarios").replaceChildren();
}

const groups = () => Object.fromEntries([...$("groups").querySelectorAll("input")]
  .filter((i) => i.value.trim()).map((i) => [i.dataset.name, i.value.trim()]));

function groupNames() {
  const names = [...new Set(Object.values(groups()))];
  $("group-names").replaceChildren(...names.map((value) => make("option", { value })));
}

function changeRow() {
  const select = make("select", {}, ...processes.map((p) => make("option", { value: p.name, textContent: p.label })));
  select.setAttribute("aria-label", "Process");
  const input = make("input", { type: "number", step: "any", min: "-100", value: "-10" });
  input.setAttribute("aria-label", "Change in percent");
  const remove = make("button", { type: "button", className: "link", textContent: "Remove" });
  const row = make("div", { className: "row" }, select, input, make("span", { textContent: "%" }), remove);
  remove.onclick = () => {
    const box = row.closest(".scenario");
    row.remove();
    if (!box.querySelector(".row")) box.remove();
  };
  return row;
}

function addScenario() {
  const name = make("input", { type: "text", value: "Scenario " + ($("scenarios").children.length + 1) });
  const more = make("button", { type: "button", className: "link", textContent: "Add a change" });
  const box = make("div", { className: "scenario" }, make("label", {}, "Name", name), changeRow(), more);
  more.onclick = () => more.before(changeRow());
  $("scenarios").append(box);
  name.select();
}

function scenarios() {
  const out = {};
  for (const box of $("scenarios").children) {
    const name = box.querySelector("input[type=text]").value.trim();
    if (!name) throw new Error("Give every scenario a name.");
    if (name in out) throw new Error(`Two scenarios have the name “${name}”.`);
    out[name] = {};
    for (const row of box.querySelectorAll(".row")) {
      const process = row.querySelector("select").value;
      const change = row.querySelector("input").valueAsNumber;
      if (Number.isNaN(change)) throw new Error(`Scenario “${name}”: give the change as a number, for example -30.`);
      if (process in out[name]) throw new Error(`Scenario “${name}” changes the same process twice.`);
      out[name][process] = change;
    }
  }
  return out;
}

/* ---------------------------------------------------------------- the report */

let page = "";

function today() {
  const d = new Date();
  return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-");
}

const scope = () => Object.fromEntries([...$("scope").querySelectorAll("textarea")]
  .map((t) => [t.dataset.label, t.value.trim()]));

async function createReport() {
  showError("");
  const other = (role) => files.filter((f) => f.role === role).map((f) => f.path);
  if (other("weighting").length > 1 || other("method").length > 1) {
    showError("Only one file can be the weighted results, and only one can be the other method.");
    return;
  }
  const simple = isComparison();
  const options = {
    results: results(), mode: simple ? "products" : "add",
    weighting: simple ? null : other("weighting")[0], method: simple ? null : other("method")[0],
    title: $("title").value.trim(), author: $("author").value.trim(), scope: scope(),
    created: today(), force: $("force").checked, groups: simple ? {} : groups(), scenarios: simple ? {} : scenarios(),
  };
  const made = await ask("create", { options });
  if (!made.ok) {
    $("force-box").hidden = !made.can_force;
    showError(made.error);
    return;
  }
  page = made.html;
  $("report").srcdoc = page;
  $("saved").textContent = "";
  $("notes").replaceChildren(...[...made.warnings, ...made.notes].map((textContent) => make("li", { textContent })));
  $("checked").replaceChildren();
  $("result").hidden = false;
  $("result").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  $("h-result").focus({ preventScroll: true });
}

const fileName = () => ($("title").value.trim() || "LCA results report").replace(/[^\p{L}\p{N} _-]+/gu, "").trim().slice(0, 80) || "report";

function save(data, name, type) {
  const link = make("a", { href: URL.createObjectURL(new Blob([data], { type })), download: name });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 60000);
}

async function savePdf() {
  const { ok, error, unknown } = await ask("pdf");
  if (!ok) throw new Error(error);
  save(await ask("readFile", { name: "report.pdf" }), fileName() + ".pdf", "application/pdf");
  $("saved").textContent = unknown
    ? `The PDF shows □ in place of these characters: ${unknown}. The Word file has them.` : "";
}

async function checkText() {
  const text = $("text").value.trim();
  if (!text) return;
  const { ok, error, found } = await ask("check", { text });
  if (!ok) {
    $("checked").replaceChildren(make("p", { className: "error", textContent: error }));
  } else if (!found.length) {
    $("checked").replaceChildren(make("p", { className: "checked-ok", textContent: "Every number belongs to what its sentence names, and the checked words match the results." }));
  } else {
    $("checked").replaceChildren(
      make("p", { textContent: `${found.length} ${found.length === 1 ? "sentence needs" : "sentences need"} your attention:` }),
      ...found.map((f) => make("div", { className: "sentence" }, make("p", { textContent: f.sentence }),
        ...f.reasons.map((textContent) => make("p", { className: "why", textContent })))));
  }
}

/* ---------------------------------------------------------------- events */

const guarded = (job) => () => Promise.resolve().then(job).catch((error) => showError(error.message));

$("file").onchange = (event) => {
  addFiles([...event.target.files]);
  event.target.value = "";
};
const drop = $("drop");
document.addEventListener("dragover", (event) => { event.preventDefault(); drop.classList.add("over"); });
document.addEventListener("dragleave", (event) => { if (!event.relatedTarget) drop.classList.remove("over"); });
document.addEventListener("drop", (event) => {
  event.preventDefault();
  drop.classList.remove("over");
  addFiles([...event.dataTransfer.files]);
});
$("example").onclick = guarded(async () => {
  const config = await engine;
  const answer = await fetch(config.example);
  if (!answer.ok) throw new Error("The example could not be loaded.");
  await addFiles([new File([await answer.blob()], config.example.split("/").pop())]);
});
for (const radio of document.querySelectorAll("input[name=mode]")) radio.onchange = guarded(refresh);
$("add-scenario").onclick = addScenario;
$("create").onclick = guarded(() => working($("create"), "Writing the report…", createReport));
$("pdf").onclick = guarded(() => working($("pdf"), "Writing the PDF…", savePdf));
$("word").onclick = guarded(async () => save(await ask("readFile", { name: "report.docx" }), fileName() + ".docx",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
$("html").onclick = () => save(page, fileName() + ".html", "text/html");
$("zip").onclick = guarded(async () => save(await ask("zip"), fileName() + " data.zip", "application/zip"));
$("check").onclick = guarded(() => working($("check"), "Checking…", checkText));
