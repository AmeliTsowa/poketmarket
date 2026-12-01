from django.db import transaction
from rest_framework.response import Response
from rest_framework.views import APIView

from .livraison import REGIONS, YAOUNDE, tarif
from .models import Commande, Livraison, LigneCommande, Notification, Paiement, Produit
from .paiement import nettoyer
from .serializers_commandes import CommandeCreationSerializer


def fcfa(n):
    return f"{n:,}".replace(",", " ") + " FCFA"


class ZonesLivraison(APIView):
    """Tarifs et délais de livraison, pour afficher le supplément avant de payer."""

    def get(self, request):
        return Response({"yaounde": YAOUNDE, "regions": [{"nom": nom, **t} for nom, t in REGIONS.items()]})


class Commandes(APIView):
    @transaction.atomic
    def post(self, request):
        s = CommandeCreationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data

        quantites = {}
        for ligne in d["lignes"]:
            quantites[ligne["produit_id"]] = quantites.get(ligne["produit_id"], 0) + ligne["quantite"]
        produits = Produit.objects.in_bulk(list(quantites))
        if len(produits) != len(quantites):
            return Response({"detail": "Un des articles n'existe plus. Recharge la page."}, status=400)

        # Les prix viennent toujours de la base, jamais du téléphone du client.
        sous_total = sum(produits[i].prix * q for i, q in quantites.items())
        t = tarif(d["region"], d["ville"]) if d["livraison"] else None
        total = sous_total + (t["frais"] if t else 0)

        commande = Commande.objects.create(
            utilisateur=request.user, nom=d["nom"], prenom=d["prenom"], telephone=d["telephone"],
            livraison=d["livraison"], total=total)
        for produit_id, quantite in quantites.items():
            LigneCommande.objects.create(commande=commande, produit=produits[produit_id],
                                         quantite=quantite, prix_unitaire=produits[produit_id].prix)
        if t:
            Livraison.objects.create(commande=commande, region=d["region"], ville=d["ville"].strip(),
                                     quartier=d["quartier"].strip(), adresse=d["adresse"].strip(),
                                     frais=t["frais"], delai_jours=t["delai_jours"])
        # Le code est créé maintenant mais reste caché : l'administrateur l'envoie après validation.
        Paiement.objects.create(commande=commande, methode=d["methode"],
                                numero=nettoyer(d["numero_paiement"]), code=Paiement.generer_code())

        if t:
            suite = f"Après validation du paiement, livraison estimée dans {t['delai_jours']} jour(s)."
        else:
            suite = "Après validation du paiement, tu auras une semaine pour récupérer ton colis."
        Notification.objects.create(
            utilisateur=request.user,
            message=f"Commande n°{commande.id} reçue ({fcfa(total)}). Ton paiement attend la validation de l'administrateur. {suite}")
        return Response({"id": commande.id, "total": total, "frais": t["frais"] if t else 0, "message": suite}, status=201)


class Notifications(APIView):
    def get(self, request):
        qs = request.user.notifications.all()
        return Response({
            "non_lues": qs.filter(lue=False).count(),
            "notifications": [{"id": n.id, "message": n.message, "lue": n.lue, "date": n.date_creation} for n in qs[:30]],
        })

    def post(self, request):
        request.user.notifications.filter(lue=False).update(lue=True)
        return Response({"non_lues": 0})
