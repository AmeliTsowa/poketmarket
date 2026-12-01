"""Règles des numéros de paiement (côté serveur : on ne fait jamais confiance au formulaire seul)."""
import re

# Préfixes acceptés après +237. À élargir ici si besoin.
PREFIXES = {
    "mtn_money": ["67", "680", "681", "650", "654"],
    "orange_money": ["655", "69", "659"],
}
NOMS = {"mtn_money": "MTN Money", "orange_money": "Orange Money"}


def nettoyer(numero):
    return re.sub(r"[\s.\-()]", "", numero or "")


def _international(numero):
    n = nettoyer(numero)
    return "+" + n[2:] if n.startswith("00") else n


def est_etranger(numero):
    """Vrai si le numéro est écrit avec un indicatif autre que +237."""
    n = _international(numero)
    return n.startswith("+") and not n.startswith("+237")


def numero_local(numero):
    """Les 9 chiffres camerounais (sans +237), ou '' si le format est invalide."""
    n = _international(numero)
    if n.startswith("+237"):
        n = n[4:]
    elif n.startswith("237") and len(n) == 12:
        n = n[3:]
    return n if re.fullmatch(r"\d{9}", n) else ""


def verifier_numero(methode, numero):
    """Retourne un message d'erreur, ou '' si le numéro correspond bien à l'opérateur choisi."""
    if est_etranger(numero):
        return "Ce numéro n'est pas camerounais : le paiement se fait par PayPal."
    local = numero_local(numero)
    prefixes = PREFIXES[methode]
    if not local or not local.startswith(tuple(prefixes)):
        return (f"Ce numéro n'est pas un numéro {NOMS[methode]} valide : "
                f"après +237, il doit commencer par {', '.join(prefixes)}.")
    return ""
