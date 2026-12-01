from rest_framework import serializers

from .livraison import REGIONS
from .models import Paiement
from .paiement import PREFIXES, est_etranger, verifier_numero


class LigneSerializer(serializers.Serializer):
    produit_id = serializers.IntegerField(min_value=1)
    quantite = serializers.IntegerField(min_value=1, max_value=20)


class CommandeCreationSerializer(serializers.Serializer):
    nom = serializers.CharField(max_length=80)
    prenom = serializers.CharField(max_length=80)
    telephone = serializers.RegexField(r"^\+?[\d\s.\-]{8,20}$", error_messages={"invalid": "Numéro de téléphone invalide."})
    lignes = LigneSerializer(many=True, allow_empty=False)
    livraison = serializers.BooleanField()
    region = serializers.ChoiceField(choices=list(REGIONS), required=False)
    ville = serializers.CharField(max_length=80, required=False, allow_blank=True, default="")
    quartier = serializers.CharField(max_length=80, required=False, allow_blank=True, default="")
    adresse = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
    methode = serializers.ChoiceField(choices=[m for m, _ in Paiement.METHODES])
    numero_paiement = serializers.CharField(max_length=25, required=False, allow_blank=True, default="")

    def validate(self, d):
        if d["livraison"]:
            for champ in ("region", "ville", "quartier", "adresse"):
                if not str(d.get(champ, "")).strip():
                    raise serializers.ValidationError({champ: "Ce champ est obligatoire pour une livraison."})
        methode = d["methode"]
        if methode in PREFIXES:
            erreur = verifier_numero(methode, d["numero_paiement"])
            if erreur:
                raise serializers.ValidationError({"numero_paiement": erreur})
        elif methode == Paiement.CARTE and est_etranger(d["telephone"]):
            raise serializers.ValidationError({"methode": "La carte bancaire est réservée aux Camerounais. Choisis PayPal."})
        return d
