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


def make_index(notebooks):
    entries = []
    for notebook in notebooks:
        filename = quote(notebook.stem + ".html")
        title = html.escape(get_title(notebook))
        entries.append(f"""      <a class="item-entry" href="{filename}">
        <span class="item-title" lang="es">{title}</span>
        <span class="item-meta" aria-hidden="true">↗</span>
      </a>""")
    template = Template(Path(__file__).with_name("landing.html").read_text(encoding="utf-8"))
    return template.substitute(entries="\n".join(entries))


def main():
    if SITE.exists():
        shutil.rmtree(SITE)

    SITE.mkdir(parents=True)

    notebooks = sorted(SOLUCIONES.glob("*.ipynb"))

    if not notebooks:
        print("No se encontraron notebooks en soluciones/")
        return

    print(f"Encontrados {len(notebooks)} notebooks.")

    for notebook in notebooks:
        print(f"Convirtiendo: {notebook.name}")
        convert_notebook(notebook, SITE)

    index = make_index(notebooks)

    (SITE / "index.html").write_text(
        index,
        encoding="utf-8",
    )

    shutil.copytree(LANDING_ASSETS, SITE / "web-assets")
    print(f"Sitio generado en: {SITE}")


if __name__ == "__main__":
    main()