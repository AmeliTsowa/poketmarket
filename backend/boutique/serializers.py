from rest_framework import serializers

from .models import Avis, Categorie, Produit, Utilisateur


class UtilisateurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilisateur
        fields = ["id", "nom_complet", "age", "telephone", "email", "role"]


class InscriptionSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Utilisateur
        fields = ["nom_complet", "age", "telephone", "email", "password"]

    def validate_email(self, valeur):
        valeur = valeur.lower()
        if Utilisateur.objects.filter(email=valeur).exists():
            raise serializers.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return valeur

    def create(self, donnees):
        return Utilisateur.objects.create_user(**donnees)


class ConnexionSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class AdminConnexionSerializer(ConnexionSerializer):
    code = serializers.CharField()
class ProduitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produit
        fields = ["id", "emplacement", "nom", "description", "prix", "stock", "image"]
class CategorieSerializer(serializers.ModelSerializer):
    produits = ProduitSerializer(many=True, read_only=True)

    class Meta:
        model = Categorie
        fields = ["slug", "nom", "nb_emplacements", "produits"]
class VoteSerializer(serializers.Serializer):
    pokemon_id = serializers.IntegerField(min_value=1, max_value=2000)
    pokemon_nom = serializers.RegexField(r"^[A-Za-z0-9\-' .:]{1,60}$")


class AvisCreationSerializer(serializers.ModelSerializer):
    commentaire = serializers.CharField(min_length=3, max_length=1000)

    class Meta:
        model = Avis
        fields = ["note", "commentaire"]


class BotSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=300)