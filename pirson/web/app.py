"""Appli web locale : écran planning de Brice, écran téléphone des chefs d'équipe et leurs actions."""
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Callable, Optional

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from pirson.demo import AUJOURDHUI, EQUIPES, FICHES, PLUIE
from pirson.etat import EtatDemo
from pirson.meteo import SEUIL_PLUIE
from pirson.vue import grille, icone_meteo, jour_court, jours_semaine, lundi_de

DOSSIER = Path(__file__).parent
GABARITS = DOSSIER / "templates"
ORDRE_ALERTES = {"en_retard": 0, "aujourdhui": 1, "bientot": 2}
NOMS_EQUIPES = {e.id: e.nom for e in EQUIPES}


SEMAINES_MAX = 520  # dix ans de part et d'autre d'aujourd'hui ; au-delà, semaine par défaut


def _semaine_valide(semaine: Optional[str]) -> Optional[date]:
    """Lundi de la semaine donnée (AAAA-MM-JJ), ou None si absente, invalide ou hors limites."""
    try:
        lundi = lundi_de(date.fromisoformat(semaine or ""))
    except ValueError:
        return None
    if abs((lundi - lundi_de(AUJOURDHUI)).days) > 7 * SEMAINES_MAX:
        return None
    return lundi


def semaine_demandee(semaine: Optional[str]) -> date:
    """Lundi de la semaine demandée ; absente ou invalide : semaine d'aujourd'hui."""
    return _semaine_valide(semaine) or lundi_de(AUJOURDHUI)


def _pourcent(x: float) -> int:
    return round(x * 100)


def _chantier(chantier_id: str) -> dict[str, Any]:
    f = FICHES[chantier_id]
    return {"id": chantier_id, "client": f.client, "commune": f.commune, "nature": f.nature}


def _lignes(etat: EtatDemo, jours: list[date],
            lien_equipe: Callable[[str], str]) -> list[dict[str, Any]]:
    """Une ligne par équipe ; jours consécutifs d'un même chantier fusionnés en un bloc."""
    cases = grille(etat.planning.values(), jours[0])
    a_decaler = {d.chantier_id for d in etat.propositions()}
    lignes = []
    for e in EQUIPES:
        cellules: list[dict[str, Any]] = []
        for j in jours:
            case = cases.get(e.id, {}).get(j)
            precedente = cellules[-1] if cellules else None
            if case and precedente and precedente.get("id") == case.chantier_id:
                precedente["largeur"] += 1
                continue
            cellule: dict[str, Any] = {"largeur": 1, "jour": j}
            if case:
                cellule.update(_chantier(case.chantier_id), suite=case.suite,
                               a_decaler=case.chantier_id in a_decaler)
            cellules.append(cellule)
        lignes.append({"equipe": e, "href": lien_equipe(e.id), "cellules": cellules})
    return lignes


def contexte_planning(etat: EtatDemo, lundi: date, statique: bool = False, base: str = "",
                      message: Optional[str] = None, css_href: str = "/static/style.css",
                      lien_equipe: Optional[Callable[[str], str]] = None) -> dict[str, Any]:
    """Tout ce que `planning.html` affiche, en valeurs simples (rendu possible sans requête)."""
    if lien_equipe is None:
        lien_equipe = lambda equipe_id: f"{base}/equipe/{equipe_id}?semaine={lundi.isoformat()}"  # noqa: E731
    jours = jours_semaine(lundi)
    alertes = sorted(etat.alertes(), key=lambda a: (ORDRE_ALERTES[a.niveau], a.date_limite))
    return {
        "statique": statique,
        "base": base,
        "css_href": css_href,
        "message": message,
        "titre": "Planning des équipes",
        "lundi": lundi.isoformat(),
        "numero_semaine": lundi.isocalendar()[1],
        "du": jour_court(jours[0]),
        "au": jour_court(jours[-1]),
        "precedente": (lundi - timedelta(days=7)).isoformat(),
        "suivante": (lundi + timedelta(days=7)).isoformat(),
        "jours": [{"date": j, "libelle": jour_court(j), "icone": icone_meteo(PLUIE.get(j)),
                   "pluie": None if j not in PLUIE else _pourcent(PLUIE[j]),
                   "pluvieux": PLUIE.get(j, 0.0) >= SEUIL_PLUIE,
                   "aujourdhui": j == AUJOURDHUI} for j in jours],
        "lignes": _lignes(etat, jours, lien_equipe),
        "alertes": [dict(_chantier(a.chantier_id), niveau=a.niveau,
                         equipe=NOMS_EQUIPES[etat.planning[a.chantier_id].equipe],
                         date_limite=jour_court(a.date_limite)) for a in alertes],
        "propositions": [dict(_chantier(d.chantier_id),
                              equipe=NOMS_EQUIPES[etat.planning[d.chantier_id].equipe],
                              ancien=jour_court(d.ancien_debut),
                              nouveau=jour_court(d.nouveau_debut),
                              confiance=_pourcent(d.confiance))
                         for d in etat.propositions()],
        "appliques": [dict(_chantier(e.chantier_id), equipe=NOMS_EQUIPES[e.equipe],
                           ancien=jour_court(e.ancien_debut),
                           nouveau=jour_court(e.nouveau_debut),
                           confiance=_pourcent(e.confiance)) for e in etat.annulables()],
        "sans_creneau": [dict(_chantier(cid), equipe=NOMS_EQUIPES[etat.planning[cid].equipe])
                         for cid in etat.sans_creneau()],
        "mode": etat.mode,
        "seuil": _pourcent(etat.seuil),
    }


def contexte_equipe(etat: EtatDemo, equipe_id: str, lundi: date, statique: bool = False,
                    base: str = "", css_href: str = "/static/style.css",
                    lien_planning: Optional[str] = None) -> dict[str, Any]:
    """Tout ce que `equipe.html` affiche, en valeurs simples (rendu possible sans requête)."""
    equipe = next((e for e in EQUIPES if e.id == equipe_id), None)
    if equipe is None:
        raise KeyError(equipe_id)
    jours = jours_semaine(lundi)
    cases = grille(etat.planning.values(), lundi).get(equipe_id, {})
    return {
        "statique": statique,
        "base": base,
        "css_href": css_href,
        "titre": equipe.nom,
        "equipe": equipe,
        "lien_planning": lien_planning if lien_planning is not None else f"{base}/?semaine={lundi.isoformat()}",
        "numero_semaine": lundi.isocalendar()[1],
        "du": jour_court(jours[0]),
        "au": jour_court(jours[-1]),
        "precedente": (lundi - timedelta(days=7)).isoformat(),
        "suivante": (lundi + timedelta(days=7)).isoformat(),
        "jours": [dict(libelle=jour_court(j), icone=icone_meteo(PLUIE.get(j)),
                       chantier=_chantier(cases[j].chantier_id) if j in cases else None)
                  for j in jours],
        "changements": [{"annule": e.decision == "annule",
                         "ancien": jour_court(e.ancien_debut),
                         "nouveau": jour_court(e.nouveau_debut),
                         **_chantier(e.chantier_id)} for e in etat.changements(equipe_id)],
    }


def creer_app(etat: Optional[EtatDemo] = None) -> FastAPI:
    etat = etat if etat is not None else EtatDemo()
    app = FastAPI(title="Toiture Pirson, planning")
    app.mount("/static", StaticFiles(directory=DOSSIER / "static"), name="static")
    gabarits = Jinja2Templates(directory=GABARITS)

    def retour(semaine: Optional[str], message: Optional[str] = None) -> RedirectResponse:
        """Retour au planning, sur la semaine affichée si elle est valide."""
        lundi = _semaine_valide(semaine)
        parametres = ([f"semaine={lundi.isoformat()}"] if lundi else []) \
            + ([f"message={message}"] if message else [])
        return RedirectResponse("/?" + "&".join(parametres) if parametres else "/", status_code=303)

    @app.get("/")
    def planning(request: Request, semaine: Optional[str] = None,
                 message: Optional[str] = None):
        contexte = contexte_planning(etat, semaine_demandee(semaine), message=message)
        return gabarits.TemplateResponse(request, "planning.html", contexte)

    @app.get("/equipe/{equipe_id}")
    def equipe(request: Request, equipe_id: str, semaine: Optional[str] = None):
        try:
            contexte = contexte_equipe(etat, equipe_id, semaine_demandee(semaine))
        except KeyError:
            raise HTTPException(status_code=404, detail="Équipe inconnue")
        return gabarits.TemplateResponse(request, "equipe.html", contexte)

    @app.post("/decalages/{chantier_id}/valider")
    def valider(chantier_id: str, semaine: Optional[str] = Form(None)):
        try:
            etat.valider(chantier_id)
        except ValueError:
            return retour(semaine)
        return retour(semaine, "prevenir")

    @app.post("/decalages/{chantier_id}/refuser")
    def refuser(chantier_id: str, semaine: Optional[str] = Form(None)):
        try:
            etat.refuser(chantier_id)
        except ValueError:
            pass
        return retour(semaine)

    @app.post("/decalages/{chantier_id}/annuler")
    def annuler(chantier_id: str, semaine: Optional[str] = Form(None)):
        try:
            etat.annuler(chantier_id)
        except ValueError:
            pass
        return retour(semaine)

    @app.post("/mode")
    async def mode(request: Request):
        formulaire = await request.form()
        try:
            seuil = int(str(formulaire.get("seuil", "")))
            if seuil % 5:
                raise ValueError(f"seuil hors du pas de 5 : {seuil}")
            etat.changer_mode(str(formulaire.get("mode", "")), seuil / 100)  # type: ignore[arg-type]
        except ValueError:
            pass
        return retour(str(formulaire.get("semaine", "")) or None)

    @app.post("/reinitialiser")
    def reinitialiser(semaine: Optional[str] = Form(None)):
        etat.reinitialiser()
        return retour(semaine)

    return app


app = creer_app()
