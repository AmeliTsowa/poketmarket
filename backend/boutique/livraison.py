"""Tarifs et délais de livraison (FCFA), calculés depuis Yaoundé. À ajuster ici."""
import unicodedata

YAOUNDE = {"frais": 1500, "delai_jours": 1}

REGIONS = {
    "Centre": {"frais": 3000, "delai_jours": 3},        # hors Yaoundé
    "Littoral": {"frais": 5000, "delai_jours": 5},
    "Ouest": {"frais": 5000, "delai_jours": 5},
    "Sud": {"frais": 5000, "delai_jours": 5},
    "Est": {"frais": 6500, "delai_jours": 7},
    "Sud-Ouest": {"frais": 6500, "delai_jours": 7},
    "Nord-Ouest": {"frais": 6500, "delai_jours": 7},
    "Adamaoua": {"frais": 8000, "delai_jours": 10},
    "Nord": {"frais": 10000, "delai_jours": 14},
    "Extrême-Nord": {"frais": 10000, "delai_jours": 14},
}


def _simple(texte):
    return "".join(c for c in unicodedata.normalize("NFKD", texte.strip().lower()) if not unicodedata.combining(c))


def tarif(region, ville):
    if region == "Centre" and _simple(ville) == "yaounde":
        return dict(YAOUNDE)
    return dict(REGIONS[region])
