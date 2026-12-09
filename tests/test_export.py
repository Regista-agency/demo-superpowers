from pirson.web.export import exporter

BANDEAU = "Copie de démonstration, la version interactive se montre en rendez-vous"

def test_export_complet(tmp_path):
    noms = sorted(p.name for p in exporter(tmp_path))
    assert noms == ["equipe-E1.html", "equipe-E2.html", "equipe-E3.html", "equipe-E4.html",
                    "equipe-E5.html", "index.html", "style.css"]
    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert BANDEAU in index and "Dupont" in index and 'href="equipe-E1.html"' in index
    assert "<form" not in index and "/static/" not in index
    assert BANDEAU in (tmp_path / "equipe-E1.html").read_text(encoding="utf-8")

def test_export_pages_equipe(tmp_path):
    exporter(tmp_path)
    for n in range(1, 6):
        html = (tmp_path / f"equipe-E{n}.html").read_text(encoding="utf-8")
        assert BANDEAU in html and "<form" not in html and "/static/" not in html
        assert 'href="index.html"' in html and "?semaine" not in html
    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert "?semaine" not in index
