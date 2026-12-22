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
let listed = "";         // the files whose processes are in the lists

const withRole = (role) => files.filter((f) => f.role === role).map((f) => f.path);
const results = () => withRole("results");
const mode = () => document.querySelector("input[name=mode]:checked")?.value || "add";
const isComparison = () => files.some((f) => f.kind === "products" && f.role === "results") ||
  (results().length > 1 && mode() === "products");

function inTurn(job) {
  turn = turn.then(job).catch((error) => showError(error.message, $("engine")));
  return turn;
}

function addFiles(all) {
  const settings = all.find((f) => /\.json$/i.test(f.name));           // dropped together with the export
  const added = addExports(all.filter((f) => f !== settings));
  return settings ? openSettings(settings) : added;                    // one after the other: see inTurn
}

function addExports(chosen) {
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

const ROLES = {
  results: "Results", weighting: "Weighted results of the same model", method: "Same model, other method",
  variant: "Same model, other modelling choice",
};

async function refresh() {
  showFiles();
  $("setup").hidden = !files.length;
  $("mode").hidden = results().length < 2;
  $("create").disabled = !results().length;
  $("force-box").hidden = true;
  $("force").checked = false;
  const simple = isComparison() || !results().length;
  if (!simple && listed !== listKey()) await listProcesses();
  $("groups-box").hidden = $("scenarios-box").hidden = simple;
  $("stages-box").hidden = $("quality-box").hidden = simple || Boolean(noPef);
  $("no-pef").hidden = simple || !noPef;
  $("no-pef").textContent = `Life cycle stages and data quality scores are not possible here: ${noPef}.`;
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

/* ---------------------------------------------------------------- groups, stages, scores and scenarios */

const SCORES = { TeR: "Technology", GeR: "Geography", TiR: "Time", P: "Precision" };
let processes = [];      // of the results, largest first
let stageNames = [];     // in the list of every process
let noPef = "";          // why there are no PEF hotspots
let otherScores = {};    // of processes that are not among the most relevant ones now

const listKey = () => JSON.stringify([results(), withRole("weighting")]);
const percent = (x) => x.toFixed(1).replace("-", "−") + "%";

/* Fill the lists for the chosen files. `settings` is what they get: by default, what they have now. */
async function listProcesses(settings = current()) {
  const found = await ask("processes", { options: { results: results(), weighting: withRole("weighting")[0], settings } });
  if (!found.ok) {
    listed = "";
    showError(found.error);
    return;
  }
  showError("");
  processes = found.processes;
  noPef = found.no_pef;
  listed = listKey();
  const { groups, stages, quality, scenarios } = found.settings;
  $("share-head").textContent = $("stage-share-head").textContent = "Share of " + found.category.toLowerCase();

  $("groups").replaceChildren(...processes.map((p) => {
    const input = make("input", { type: "text", value: groups[p.name] || "" });
    input.setAttribute("list", "group-names");
    input.setAttribute("aria-label", "Group of " + p.label);
    input.dataset.name = p.name;
    input.onchange = groupNames;
    return processRow(p, p.share, input);
  }));
  groupNames();

  stageNames = [...found.stages];
  $("stages").replaceChildren(...processes.map((p) => processRow(p, p.share, stageSelect(p))));
  for (const select of $("stages").querySelectorAll("select")) {
    if (stages[select.dataset.name]) select.value = addStage(stages[select.dataset.name]);
  }

  $("quality").replaceChildren(...found.relevant.map((p) => processRow(p, p.weight,
    ...Object.keys(SCORES).map((key) => scoreSelect(p, key, quality[p.name]?.[key])))));
  const shown = new Set(found.relevant.map((p) => p.name));
  otherScores = Object.fromEntries(Object.entries(quality).filter(([name]) => !shown.has(name)));

  $("scenarios").replaceChildren(...Object.entries(scenarios).map(([name, changes]) => scenarioBox(name, Object.entries(changes))));
  showChanges(found.changes);
  showCounts();
}

function processRow(p, share, ...fields) {
  return make("tr", {}, make("td", { textContent: p.label, title: p.name }), make("td", { className: "n", textContent: percent(share) }),
    ...fields.map((field) => make("td", {}, field)));
}

function showChanges(messages, good = "") {
  $("changes").hidden = !messages.length && !good;
  $("changes").classList.toggle("good", !messages.length);
  $("changes").replaceChildren(...[good, ...messages].filter(Boolean).map((textContent) => make("p", { textContent })));
}

const groups = () => Object.fromEntries([...$("groups").querySelectorAll("input")]
  .filter((i) => i.value.trim()).map((i) => [i.dataset.name, i.value.trim()]));

function groupNames() {
  const names = [...new Set(Object.values(groups()))];
  $("group-names").replaceChildren(...names.map((value) => make("option", { value })));
}

function stageSelect(p) {
  const select = make("select", {}, new Option("–", ""), ...stageNames.map((name) => new Option(name, name)), new Option("Another name…", ""));
  select.setAttribute("aria-label", "Life cycle stage of " + p.label);
  select.dataset.name = p.name;
  select.onchange = () => {
    if (select.selectedIndex < select.options.length - 1) return;
    const input = make("input", { type: "text", placeholder: "Name of the stage" });
    input.setAttribute("aria-label", "Name of the life cycle stage of " + p.label);
    input.onblur = () => {
      select.value = input.value.trim() && addStage(input.value.trim());
      select.hidden = false;
      input.remove();
      showCounts();
    };
    input.onkeydown = (event) => {
      if (event.key === "Escape") input.value = "";
      if (event.key === "Escape" || event.key === "Enter") input.blur();
    };
    select.selectedIndex = 0;
    select.hidden = true;
    select.after(input);
    input.focus();
  };
  return select;
}

/* Put a name in the list of every process. Returns the name in the list: "use" is "Use". */
function addStage(name) {
  const same = stageNames.find((n) => n.toLowerCase() === name.toLowerCase());
  if (same) return same;
  stageNames.push(name);
  for (const select of $("stages").querySelectorAll("select")) select.add(new Option(name, name), select.options.length - 1);
  return name;
}

const stages = () => Object.fromEntries([...$("stages").querySelectorAll("select")]
  .filter((s) => s.value).map((s) => [s.dataset.name, s.value]));

function scoreSelect(p, key, value) {
  const select = make("select", {}, new Option("–", ""), ...[1, 2, 3, 4, 5].map((n) => new Option(n, n)));
  if (value && !Number.isInteger(value)) select.add(new Option(value, value));      // written in the file by hand
  select.value = value || "";
  select.setAttribute("aria-label", `${SCORES[key]} of ${p.label}`);
  select.dataset.name = p.name;
  select.dataset.score = key;
  return select;
}

function quality() {
  const out = {};
  for (const select of $("quality").querySelectorAll("select")) {
    if (select.value) (out[select.dataset.name] ??= {})[select.dataset.score] = Number(select.value);
  }
  return out;
}

function labels(names) {
  const all = processes.filter((p) => names.includes(p.name)).map((p) => p.label);
  return all.slice(0, 5).join(", ") + (all.length > 5 ? ` and ${all.length - 5} more` : "");
}

/* The stages and scores for the report. A part that is only half filled in is an error. */
function pefDetails() {
  if (noPef) return {};
  const chosen = stages(), rated = quality();
  const without = processes.map((p) => p.name).filter((name) => !(name in chosen));
  if (without.length && without.length < processes.length) {
    $("stages-box").open = true;
    throw new Error(`Choose a life cycle stage for every process, or for none. Without a stage: ${labels(without)}.`);
  }
  const half = Object.keys(rated).filter((name) => Object.keys(rated[name]).length < Object.keys(SCORES).length);
  if (half.length) {
    $("quality-box").open = true;
    throw new Error(`Give all four data quality scores of a process, or none. Not complete: ${labels(half)}.`);
  }
  return { stages: chosen, quality: rated };
}

function changeRow(process, change = -10) {
  const select = make("select", {}, ...processes.map((p) => make("option", { value: p.name, textContent: p.label })));
  select.setAttribute("aria-label", "Process");
  if (process) select.value = process;
  const input = make("input", { type: "number", step: "any", min: "-100", value: String(change) });
  input.setAttribute("aria-label", "Change in percent");
  const remove = make("button", { type: "button", className: "link", textContent: "Remove" });
  const row = make("div", { className: "row" }, select, input, make("span", { textContent: "%" }), remove);
  remove.onclick = () => {
    const box = row.closest(".scenario");
    row.remove();
    if (!box.querySelector(".row")) box.remove();
    showCounts();
  };
  return row;
}

function scenarioBox(name, changes) {
  const more = make("button", { type: "button", className: "link", textContent: "Add a change" });
  more.onclick = () => more.before(changeRow());
  return make("div", { className: "scenario" }, make("label", {}, "Name", make("input", { type: "text", value: name })),
    ...changes.map(([process, change]) => changeRow(process, change)), more);
}

function addScenario() {
  const box = scenarioBox("Scenario " + ($("scenarios").children.length + 1), [[]]);
  $("scenarios").append(box);
  box.querySelector("input").select();
  showCounts();
}

/* With `complete`, something that the report cannot use is an error. Without it, it is left out. */
function scenarios(complete) {
  const out = {};
  const wrong = (text) => { if (complete) throw new Error(text); };
  for (const box of $("scenarios").children) {
    const name = box.querySelector("input[type=text]").value.trim();
    if (!name) { wrong("Give every scenario a name."); continue; }
    if (name in out) { wrong(`Two scenarios have the name “${name}”.`); continue; }
    out[name] = {};
    for (const row of box.querySelectorAll(".row")) {
      const process = row.querySelector("select").value;
      const change = row.querySelector("input").valueAsNumber;
      if (Number.isNaN(change)) { wrong(`Scenario “${name}”: give the change as a number, for example -30.`); continue; }
      if (process in out[name]) { wrong(`Scenario “${name}” changes the same process twice.`); continue; }
      out[name][process] = change;
    }
  }
  return out;
}

function showCounts() {
  const of = (n, all) => (n ? `${n} of ${all}` : "");
  $("groups-count").textContent = of(Object.keys(groups()).length, processes.length);
  $("stages-count").textContent = of(Object.keys(stages()).length, processes.length);
  $("quality-count").textContent = of(Object.keys(quality()).length, $("quality").children.length);
  $("scenarios-count").textContent = $("scenarios").children.length || "";
}

/* ---------------------------------------------------------------- settings */

const scope = () => Object.fromEntries([...$("scope").querySelectorAll("textarea")]
  .map((t) => [t.dataset.label, t.value.trim()]));

const byName = (table) => Object.fromEntries(Object.keys(table).sort().map((name) => [name, table[name]]));

/* Everything that is filled in: the content of a settings file (see lcareport/settings.py). The
   processes are in the order of their names, because the order on the page shows their size. */
const current = () => ({
  lcareport_settings: 1, title: $("title").value.trim(), author: $("author").value.trim(), scope: scope(),
  groups: byName(groups()), stages: byName(stages()), quality: byName({ ...otherScores, ...quality() }),
  scenarios: scenarios(false), processes: processes.map((p) => p.name).sort(),
  analysed: processes.filter((p) => p.analysed).map((p) => p.name).sort(), answers: answers(),
});

function saveSettings() {
  scenarios(true);                                 // a mistake is a message, and nothing is lost
  save(JSON.stringify(current(), null, 2), fileName() + " settings.json", "application/json");
}

function openSettings(file) {
  return inTurn(async () => {
    if (!await ready) return;
    if (!results().length) throw new Error("Choose the Excel export first. Then open the settings.");
    const found = await ask("settings", { text: await file.text() });
    if (!found.ok) {
      showError(`${file.name}: ${found.error}`, $("open-box"));
      return;
    }
    showError("");
    const { title, author, scope: texts } = found.settings;
    $("title").value = title;
    $("author").value = author;
    for (const field of $("scope").querySelectorAll("textarea")) field.value = texts[field.dataset.label] || "";
    const good = `The settings of “${file.name}” are filled in.`;
    const moved = fillAnswers(found.settings.answers || {});
    if (isComparison()) {
      showChanges(["Only the texts and answers are used, because this is a comparison of products.", ...moved], good);
      return;
    }
    await listProcesses(found.settings);
    await refresh();
    showChanges([...[...$("changes").children].map((p) => p.textContent), ...moved], good);
  });
}

/* ---------------------------------------------------------------- the author's interpretation */

let pendingAnswers = {};     // from a settings file, until a report shows its questions

/* The answers in the boxes, {number: {question, answer}}; before the first report, those of the settings. */
function answers() {
  const fields = [...$("questions").querySelectorAll("textarea")];
  if (!fields.length) return pendingAnswers;
  return Object.fromEntries(fields.filter((t) => t.value.trim())
    .map((t) => [t.dataset.number, { question: t.dataset.question, answer: t.value.trim() }]));
}

/* The questions of the report, with the answers that it has. */
function showQuestions(questions) {
  $("questions").replaceChildren(...questions.map((q) => {
    const field = make("textarea", { rows: 4, value: q.answer || "" });
    field.dataset.number = q.number;
    field.dataset.question = q.question;
    return make("label", {}, `${q.number}. ${q.question}`, field);
  }));
  pendingAnswers = {};
  $("answers-box").hidden = !questions.length;
}

/* Put saved answers in the boxes. Returns a message for each answer whose question is not the same now.
   The source in brackets at the end of a question does not count. */
const bare = (question) => question.replace(/\s*\[[^\]]*\]\s*$/, "");
function fillAnswers(saved) {
  const fields = [...$("questions").querySelectorAll("textarea")];
  if (!fields.length) {
    pendingAnswers = saved;
    return Object.keys(saved).length ? ["Your answers to the questions of the interpretation appear under the report when you create it."] : [];
  }
  const messages = [];
  for (const field of fields) {
    const item = saved[field.dataset.number];
    if (!item?.answer) continue;
    field.value = item.answer;
    if (item.question && bare(item.question) !== bare(field.dataset.question)) {
      messages.push(`The question “${item.question}” is now “${field.dataset.question}”. Check your answer.`);
    }
  }
  return messages;
}

/* ---------------------------------------------------------------- the report */

let page = "";

function today() {
  const d = new Date();
  return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-");
}

async function createReport() {
  showError("");
  if (withRole("weighting").length > 1 || withRole("method").length > 1) {
    showError("Only one file can be the weighted results, and only one can be the other method.");
    return;
  }
  const simple = isComparison();
  if (withRole("variant").length && (simple || results().length > 1)) {
    showError("A model variant is compared with one model: give one file with the use “Results” and the variants " +
      "with the use “Same model, other modelling choice”.");
    return;
  }
  const options = {
    results: results(), mode: simple ? "products" : "add",
    weighting: simple ? null : withRole("weighting")[0], method: simple ? null : withRole("method")[0],
    title: $("title").value.trim(), author: $("author").value.trim(), scope: scope(),
    created: today(), force: $("force").checked, answers: answers(),
    ...(simple ? {} : { groups: groups(), scenarios: scenarios(true), variants: withRole("variant"), ...pefDetails() }),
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
  showQuestions(made.questions || []);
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
$("setup").addEventListener("change", () => {
  showCounts();
  if ($("force-box").hidden) showError("");            // it is about what was filled in before
});
$("open").onchange = (event) => {
  openSettings(event.target.files[0]);
  event.target.value = "";
};
$("save").onclick = guarded(saveSettings);
$("create").onclick = guarded(() => working($("create"), "Writing the report…", createReport));
$("add-answers").onclick = guarded(() => working($("add-answers"), "Writing the report…", createReport));
$("save-answers").onclick = guarded(saveSettings);
$("pdf").onclick = guarded(() => working($("pdf"), "Writing the PDF…", savePdf));
$("word").onclick = guarded(async () => save(await ask("readFile", { name: "report.docx" }), fileName() + ".docx",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
$("html").onclick = () => save(page, fileName() + ".html", "text/html");
$("zip").onclick = guarded(async () => save(await ask("zip"), fileName() + " data.zip", "application/zip"));
$("check").onclick = guarded(() => working($("check"), "Checking…", checkText));
