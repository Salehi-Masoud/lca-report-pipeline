/* Runs the Python package of this project in the browser, with Pyodide. app.js starts this
   file as a blob, so that the security policy of the page also applies here. */
"use strict";
let py = null;
let api = null;
let pdf = null;        // what the PDF needs more: loaded when the first PDF is written

async function unpack(names, base) {
  for (const name of names) {
    const answer = await fetch(new URL(name, base));
    if (!answer.ok) throw new Error(name + ": " + answer.status);
    py.unpackArchive(await answer.arrayBuffer(), "zip");
  }
}

async function start({ base, pyodide, archives, forPdf }) {
  importScripts(pyodide + "pyodide.js");
  py = await loadPyodide({ indexURL: pyodide });
  await py.loadPackage(["numpy", "pandas"], { messageCallback: () => {} });
  await unpack(archives, base);
  pdf = { ...forPdf, base };
  api = py.pyimport("lcareport.webapi");
}

const calls = {
  start,
  /* Every file gets its own folder, so two files can have the same name. */
  addFile({ folder, name, data }) {
    py.FS.mkdirTree(folder);
    py.FS.writeFile(folder + "/" + name, new Uint8Array(data));
  },
  describe: ({ paths }) => JSON.parse(api.describe(JSON.stringify(paths))),
  processes: ({ options }) => JSON.parse(api.processes(JSON.stringify(options))),
  settings: ({ text }) => JSON.parse(api.settings(text)),
  create({ options }) {
    py.runPython("import shutil; shutil.rmtree('report', ignore_errors=True)");
    return JSON.parse(api.create(JSON.stringify(options), "report"));
  },
  check: ({ text }) => JSON.parse(api.check(text, "report")),
  async pdf() {
    if (pdf) {
      await py.loadPackage(pdf.packages, { messageCallback: () => {} });
      await unpack(pdf.archives, pdf.base);
      pdf = null;
    }
    return JSON.parse(api.pdf("report"));
  },
  readFile: ({ name }) => py.FS.readFile("report/" + name),
  zip() {
    const bytes = api.tables_zip("report");
    const copy = bytes.toJs();
    bytes.destroy();
    return copy;
  },
};

let queue = Promise.resolve();
onmessage = ({ data: { id, call, input } }) => {
  queue = queue.then(async () => {
    try {
      postMessage({ id, result: await calls[call](input || {}) });
    } catch (error) {
      postMessage({ id, failed: String((error && error.message) || error) });
    }
  });
};
