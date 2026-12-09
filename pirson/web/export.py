"""Copie HTML statique du visuel, partageable sans serveur (Task 7)."""
import shutil
import sys
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader

from pirson.demo import AUJOURDHUI, EQUIPES
from pirson.etat import EtatDemo
from pirson.vue import lundi_de
from pirson.web.app import DOSSIER, GABARITS, contexte_equipe, contexte_planning


def exporter(dossier: Path) -> list[Path]:
    """Écrit la copie (planning, une page par équipe, CSS) dans `dossier` ; renvoie les fichiers."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    env = Environment(loader=FileSystemLoader(GABARITS), autoescape=True)
    etat = EtatDemo()
    lundi = lundi_de(AUJOURDHUI)

    pages = {"index.html": env.get_template("planning.html").render(contexte_planning(
        etat, lundi, statique=True, base="", css_href="style.css",
        lien_equipe=lambda equipe_id: f"equipe-{equipe_id}.html"))}
    for e in EQUIPES:
        pages[f"equipe-{e.id}.html"] = env.get_template("equipe.html").render(contexte_equipe(
            etat, e.id, lundi, statique=True, base="", css_href="style.css",
            lien_planning="index.html"))

    ecrits = []
    for nom, html in pages.items():
        chemin = dossier / nom
        chemin.write_text(html, encoding="utf-8")
        ecrits.append(chemin)
    css = dossier / "style.css"
    shutil.copyfile(DOSSIER / "static" / "style.css", css)
    ecrits.append(css)
    return ecrits


def main(argv: Optional[list[str]] = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    dossier = Path(args[0]) if args else Path("export")
    fichiers = exporter(dossier)
    print(f"{len(fichiers)} fichiers écrits dans {dossier}/ ; ouvrir {dossier}/index.html")


if __name__ == "__main__":
    main()
