import unicodedata
from hmac import compare_digest
from django.conf import settings
from django.contrib.auth import authenticate
from django.db.models import Avg, Count
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Avis, Categorie, JournalAdmin, QuestionBot, Utilisateur, Vote
from .serializers import (AdminConnexionSerializer, AvisCreationSerializer, BotSerializer,
                          CategorieSerializer, ConnexionSerializer, InscriptionSerializer,
                          UtilisateurSerializer, VoteSerializer)

ERREUR_IDENTIFIANTS = "E-mail ou mot de passe incorrect."


def jetons(user):
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.role
    return {"access": str(refresh.access_token), "refresh": str(refresh),
            "utilisateur": UtilisateurSerializer(user).data}


class Inscription(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        s = InscriptionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response(jetons(s.save()), status=201)


class Connexion(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        s = ConnexionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = authenticate(request, username=s.validated_data["email"].lower(),
                            password=s.validated_data["password"])
        if user is None or user.role != Utilisateur.CLIENT:
            return Response({"detail": ERREUR_IDENTIFIANTS}, status=400)
        return Response(jetons(user))


class ConnexionAdmin(APIView):
    """L'administrateur donne son e-mail, son mot de passe ET le code administrateur."""
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        s = AdminConnexionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if not settings.ADMIN_CODE:
            return Response({"detail": "Connexion administrateur non configurée."}, status=403)
        user = authenticate(request, username=s.validated_data["email"].lower(),
                            password=s.validated_data["password"])
        code_ok = compare_digest(s.validated_data["code"].encode(), settings.ADMIN_CODE.encode())
        if user is None or user.role != Utilisateur.ADMIN or not code_ok:
            return Response({"detail": "Identifiants ou code administrateur incorrects."}, status=403)
        JournalAdmin.objects.create(admin=user, action="connexion")
        return Response(jetons(user))


class Moi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UtilisateurSerializer(request.user).data)
class Catalogue(ListAPIView):
    """Les 5 catégories avec leurs produits (réservé aux personnes connectées)."""
    serializer_class = CategorieSerializer
    queryset = Categorie.objects.prefetch_related("produits")
    pagination_class = None

class Votes(APIView):
    """GET : classement + vote de la personne. POST : voter (un seul vote, modifiable)."""

    def etat(self, user):
        classement = (Vote.objects.values("pokemon_id", "pokemon_nom")
                      .annotate(votes=Count("id")).order_by("-votes", "pokemon_nom")[:10])
        mon_vote = Vote.objects.filter(utilisateur=user).values("pokemon_id", "pokemon_nom").first()
        return {"classement": list(classement), "mon_vote": mon_vote}

    def get(self, request):
        return Response(self.etat(request.user))

    def post(self, request):
        s = VoteSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        Vote.objects.update_or_create(utilisateur=request.user, defaults=s.validated_data)
        return Response(self.etat(request.user))


class AvisListe(APIView):
    """GET : avis publiés + moyenne + mes avis. POST : donner un avis (publié après validation admin)."""

    def get(self, request):
        publies = Avis.objects.filter(statut=Avis.PUBLIE).select_related("utilisateur").order_by("-date_creation")
        stats = publies.aggregate(moyenne=Avg("note"), total=Count("id"))
        mes_avis = Avis.objects.filter(utilisateur=request.user).order_by("-date_creation")
        return Response({
            "moyenne": round(stats["moyenne"], 1) if stats["moyenne"] else None,
            "total": stats["total"],
            "avis": [{"id": a.id, "auteur": (a.utilisateur.nom_complet.split() or ["Client"])[0],
                      "note": a.note, "commentaire": a.commentaire, "date": a.date_creation}
                     for a in publies[:50]],
            "mes_avis": [{"id": a.id, "note": a.note, "commentaire": a.commentaire, "statut": a.statut}
                         for a in mes_avis[:10]],
        })

    def post(self, request):
        s = AvisCreationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        s.save(utilisateur=request.user, statut=Avis.EN_ATTENTE)
        return Response({"detail": "Merci ! Ton avis sera visible après validation par l'administrateur."}, status=201)


def normaliser(texte):
    """Minuscules sans accents, pour comparer la question aux mots-clés."""
    return "".join(c for c in unicodedata.normalize("NFKD", texte.lower()) if not unicodedata.combining(c))


REPONSE_PAR_DEFAUT = ("Je n'ai pas la réponse à cette question. Essaie avec d'autres mots : "
                      "inscription, catégories, panier, paiement, livraison, vote ou avis.")


class Bot(APIView):
    def post(self, request):
        s = BotSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        message = normaliser(s.validated_data["message"])
        meilleure, meilleur_score = None, 0
        for question in QuestionBot.objects.filter(actif=True):
            mots = [normaliser(m).strip() for m in question.mots_cles.split(",") if m.strip()]
            score = sum(1 for m in mots if m in message)
            if score > meilleur_score:
                meilleure, meilleur_score = question, score
        return Response({"reponse": meilleure.reponse if meilleure else REPONSE_PAR_DEFAUT})