import secrets

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

U = settings.AUTH_USER_MODEL


class UtilisateurManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("L'e-mail est obligatoire.")
        user = self.model(email=self.normalize_email(email).lower(), **extra)
        user.set_password(password)  # le mot de passe est toujours chiffré
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.update(role=Utilisateur.ADMIN, is_staff=True, is_superuser=True)
        return self.create_user(email, password, **extra)


class Utilisateur(AbstractBaseUser, PermissionsMixin):
    CLIENT, ADMIN = "client", "admin"
    ROLES = [(CLIENT, "Client"), (ADMIN, "Administrateur")]

    email = models.EmailField(unique=True)
    nom_complet = models.CharField(max_length=150)
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    telephone = models.CharField(
        max_length=20, validators=[RegexValidator(r"^\+?\d{8,15}$", "Numéro de téléphone invalide.")])
    role = models.CharField(max_length=10, choices=ROLES, default=CLIENT)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_inscription = models.DateTimeField(auto_now_add=True)

    objects = UtilisateurManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nom_complet", "age", "telephone"]

    def __str__(self):
        return self.nom_complet

    def get_short_name(self):
        return self.nom_complet


class Categorie(models.Model):
    slug = models.SlugField(unique=True)
    nom = models.CharField(max_length=80)
    ordre = models.PositiveSmallIntegerField(default=0)
    nb_emplacements = models.PositiveSmallIntegerField(null=True, blank=True)  # vide = nombre libre

    class Meta:
        ordering = ["ordre"]

    def __str__(self):
        return self.nom


class Produit(models.Model):
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name="produits")
    emplacement = models.PositiveSmallIntegerField()  # place dans la page (1, 2, 3...)
    nom = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    prix = models.PositiveIntegerField(help_text="Prix en FCFA")
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="produits/", blank=True)

    class Meta:
        ordering = ["categorie__ordre", "emplacement"]
        constraints = [models.UniqueConstraint(fields=["categorie", "emplacement"], name="emplacement_unique")]

    def __str__(self):
        return self.nom


class Commande(models.Model):
    EN_ATTENTE, VALIDEE, TERMINEE, ANNULEE = "en_attente", "validee", "terminee", "annulee"
    STATUTS = [(EN_ATTENTE, "En attente"), (VALIDEE, "Validée"), (TERMINEE, "Terminée"), (ANNULEE, "Annulée")]

    utilisateur = models.ForeignKey(U, on_delete=models.PROTECT, related_name="commandes")
    nom = models.CharField(max_length=80)
    prenom = models.CharField(max_length=80)
    telephone = models.CharField(max_length=20)
    livraison = models.BooleanField(default=False)
    statut = models.CharField(max_length=12, choices=STATUTS, default=EN_ATTENTE)
    total = models.PositiveIntegerField(default=0)
    date_creation = models.DateTimeField(auto_now_add=True)


class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey(Produit, on_delete=models.PROTECT)
    quantite = models.PositiveSmallIntegerField(default=1)
    prix_unitaire = models.PositiveIntegerField()  # prix au moment de l'achat


class Paiement(models.Model):
    MTN, ORANGE, CARTE, PAYPAL = "mtn_money", "orange_money", "carte", "paypal"
    METHODES = [(MTN, "MTN Money"), (ORANGE, "Orange Money"), (CARTE, "Carte bancaire"), (PAYPAL, "PayPal")]
    EN_ATTENTE, VALIDE, REFUSE = "en_attente", "valide", "refuse"
    STATUTS = [(EN_ATTENTE, "En attente"), (VALIDE, "Validé"), (REFUSE, "Refusé")]

    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name="paiement")
    region = models.CharField(max_length=30, blank=True)
    frais = models.PositiveIntegerField(default=0)
    methode = models.CharField(max_length=15, choices=METHODES)
    numero = models.CharField(max_length=25, blank=True)
    code = models.CharField(max_length=4, db_index=True)  # 0001 à 9999
    statut = models.CharField(max_length=10, choices=STATUTS, default=EN_ATTENTE)
    valide_par = models.ForeignKey(U, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_validation = models.DateTimeField(null=True, blank=True)

    @classmethod
    def generer_code(cls):
        """Code aléatoire de 0001 à 9999, différent de ceux des paiements en attente."""
        pris = set(cls.objects.filter(statut=cls.EN_ATTENTE).values_list("code", flat=True))
        libres = [f"{n:04d}" for n in range(1, 10000) if f"{n:04d}" not in pris]
        if not libres:
            raise ValueError("Aucun code de paiement libre.")
        return secrets.choice(libres)


class Livraison(models.Model):
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name="livraison_info")
    region = models.CharField(max_length=30, blank=True)
    frais = models.PositiveIntegerField(default=0)
    ville = models.CharField(max_length=80)
    quartier = models.CharField(max_length=80)
    adresse = models.CharField(max_length=200)
    delai_jours = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(30)])  

class Notification(models.Model):
    utilisateur = models.ForeignKey(U, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=300)
    lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]


class Vote(models.Model):
    utilisateur = models.OneToOneField(U, on_delete=models.CASCADE, related_name="vote")  # 1 vote par personne
    pokemon_id = models.PositiveIntegerField()
    pokemon_nom = models.CharField(max_length=60)
    date_vote = models.DateTimeField(auto_now=True)


class Avis(models.Model):
    EN_ATTENTE, PUBLIE, REFUSE = "en_attente", "publie", "refuse"
    STATUTS = [(EN_ATTENTE, "En attente"), (PUBLIE, "Publié"), (REFUSE, "Refusé")]

    utilisateur = models.ForeignKey(U, on_delete=models.CASCADE, related_name="avis")
    note = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    commentaire = models.TextField(blank=True)
    statut = models.CharField(max_length=10, choices=STATUTS, default=EN_ATTENTE)
    date_creation = models.DateTimeField(auto_now_add=True)


class QuestionBot(models.Model):
    mots_cles = models.TextField(help_text="Mots-clés séparés par des virgules")
    reponse = models.TextField()
    actif = models.BooleanField(default=True)


class JournalAdmin(models.Model):
    admin = models.ForeignKey(U, on_delete=models.SET_NULL, null=True, related_name="+")
    action = models.CharField(max_length=80)
    detail = models.CharField(max_length=300, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
