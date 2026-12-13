from pathlib import Path
import shutil
import html
import re
import subprocess
import sys
from string import Template
from urllib.parse import quote


ROOT = Path(__file__).resolve().parent.parent
SOLUCIONES = ROOT / "soluciones"
SITE = ROOT / "site"
LANDING_ASSETS = Path(__file__).with_name("landing-assets")


def get_title(notebook):
    """Obtiene el primer título Markdown del notebook."""
    import json

    with open(notebook, "r", encoding="utf-8") as f:
        data = json.load(f)

    for cell in data.get("cells", []):
        if cell.get("cell_type") == "markdown":
            text = "".join(cell.get("source", []))
            match = re.search(r"^\s*#\s+(.+)$", text, re.MULTILINE)
            if match:
                return match.group(1).strip()

    return notebook.stem.replace("_", " ").title()


def convert_notebook(notebook, output):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "nbconvert",
            "--to",
            "html",
            "--output-dir",
            str(output),
            str(notebook),
        ],
        check=True,
    )


ENGLISH_TITLES = {
    "tarea1": "Assignment 1",
    "tarea2": "Assignment 2 — Dynamical systems",
    "tarea3": "Assignment 3 — Normal modes, thermal systems, and energy conservation",
    "tarea4": "Assignment 4 — Vibrations of a bar with a spring",
    "tarea5": "Assignment 5",
    "tarea6": "Assignment 6 — Bessel functions",
    "tarea7": "Assignment 7 — Dynamical systems",
    "tarea8": "Assignment 8 — Dynamical systems",
    "tarea8_estudio": "Assignment 8 — Dynamical systems and vortex formation",
}


def make_index(notebooks, pdfs):
    notebooks_by_stem = {notebook.stem: notebook for notebook in notebooks}
    pdfs_by_stem = {pdf.stem: pdf for pdf in pdfs}

    entries = []
    for number, stem in enumerate(sorted(notebooks_by_stem.keys() | pdfs_by_stem.keys()), start=1):
        notebook = notebooks_by_stem.get(stem)
        pdf = pdfs_by_stem.get(stem)
        key = stem.removeprefix("LuisARodriguezA_")
        title_es = get_title(notebook) if notebook else key.replace("tarea", "Tarea ")
        title_en = ENGLISH_TITLES.get(key, title_es)
        actions = []
        if notebook:
            filename = quote(notebook.stem + ".html")
            actions.append(
                f'<a class="project-link" href="{filename}" aria-describedby="solution-{number}" data-es="Código">Code</a>'
            )
        if pdf:
            actions.append(f'<a class="project-link" href="{quote(pdf.name)}" aria-describedby="solution-{number}">PDF</a>')
        links = "\n".join(f"                {action}" for action in actions)
        entries.append(f"""            <li class="project-resource">
                <div>
                    <h3 class="project-resource-title" id="solution-{number}" data-es="{html.escape(title_es)}">{html.escape(title_en)}</h3>
                    <p class="project-resource-meta">{html.escape(stem)}</p>
                </div>
                <div class="project-actions">
{links}
                </div>
            </li>""")
    template = Template(Path(__file__).with_name("landing.html").read_text(encoding="utf-8"))
    return template.substitute(entries="\n".join(entries))


def main():
    if SITE.exists():
        shutil.rmtree(SITE)

    SITE.mkdir(parents=True)

    notebooks = sorted(SOLUCIONES.glob("*.ipynb"))

    pdfs = sorted(SOLUCIONES.glob("*.pdf"))

    if not notebooks and not pdfs:
        print("No se encontraron soluciones en soluciones/")
        return

    print(f"Encontrados {len(notebooks)} notebooks.")

    for notebook in notebooks:
        print(f"Convirtiendo: {notebook.name}")
        convert_notebook(notebook, SITE)

    for pdf in pdfs:
        shutil.copy2(pdf, SITE / pdf.name)

    index = make_index(notebooks, pdfs)

    (SITE / "index.html").write_text(
        index,
        encoding="utf-8",
    )

    shutil.copytree(LANDING_ASSETS, SITE / "web-assets")
    print(f"Sitio generado en: {SITE}")


if __name__ == "__main__":
    main()