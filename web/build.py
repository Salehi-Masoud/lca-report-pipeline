"""Build the web page into site/.

    python web/build.py            build
    python web/build.py --serve    build, then open http://localhost:8000 on this computer

The page runs the same Python package in the browser (with Pyodide), so it gives the same
report as the command line. openpyxl, et_xmlfile and reportlab are copied from PyPI, because
Pyodide does not include them. reportlab is loaded only when a PDF is written.
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(ROOT, "site")
PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/"
WHEELS = ["openpyxl==3.1.5", "et_xmlfile==2.0.0", "reportlab==5.1.3"]


def version() -> str:
    scope = {}
    with open(os.path.join(ROOT, "lcareport", "__init__.py"), encoding="utf-8") as f:
        exec(f.read(), scope)
    return scope["__version__"]


def package() -> str:
    """Zip the package; the name holds a hash, so a browser never uses an old copy."""
    folder = os.path.join(ROOT, "lcareport")
    names = sorted(n for n in os.listdir(folder) if n.endswith(".py"))
    names += sorted("fonts/" + n for n in os.listdir(os.path.join(folder, "fonts")))
    content = {n: open(os.path.join(folder, n), "rb").read() for n in names}
    digest = hashlib.sha256(b"".join(content[n] for n in names)).hexdigest()[:10]
    name = f"lcareport-{digest}.zip"
    with zipfile.ZipFile(os.path.join(SITE, name), "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(f"lcareport/{n}", content[n])
    return name


def build() -> None:
    os.makedirs(SITE, exist_ok=True)
    for name in os.listdir(SITE):                 # the folder itself can be in use by --serve
        os.remove(os.path.join(SITE, name))
    for name in ("index.html", "app.js", "worker.js", "style.css", "icon.svg"):
        shutil.copy(os.path.join(HERE, name), SITE)
    shutil.copy(os.path.join(ROOT, "examples", "chair.xlsx"), SITE)
    subprocess.run([sys.executable, "-m", "pip", "download", "--quiet", "--no-deps", "--only-binary=:all:",
                    "--dest", SITE, *WHEELS], check=True)
    wheels = sorted(n for n in os.listdir(SITE) if n.endswith(".whl"))
    for_pdf = [n for n in wheels if n.startswith("reportlab")]
    config = {"version": version(), "pyodide": PYODIDE, "example": "chair.xlsx",
              "archives": [*(n for n in wheels if n not in for_pdf), package()],
              "pdf": {"packages": ["pillow"], "archives": for_pdf}}
    with open(os.path.join(SITE, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    print("Wrote", SITE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--serve", action="store_true", help="serve the page on this computer")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    build()
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
        print(f"Open http://localhost:{args.port} (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()
