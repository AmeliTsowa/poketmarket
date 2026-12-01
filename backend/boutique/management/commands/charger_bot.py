from django.core.management.base import BaseCommand

from boutique.models import QuestionBot

QUESTIONS = [  # (mots-clés séparés par des virgules, réponse)
    ("bonjour, salut, coucou, hello, bonsoir",
     "Bonjour ! Je suis l'assistant POKETMARKET. Pose-moi une question sur l'inscription, les catégories, le panier, le paiement, la livraison, le vote ou les avis."),
    ("inscrire, inscription, creer un compte, nouveau compte",
     "Pour t'inscrire, ouvre la page de connexion, choisis « S'inscrire » et remplis ton nom complet, ton âge, ton téléphone, ton e-mail et ton mot de passe. Ensuite, tu te connectes avec ton adresse e-mail."),
    ("connecter, connexion, connecte",
     "Sur la page de connexion, choisis « Se connecter », entre ton adresse e-mail et ton mot de passe. L'administrateur utilise l'onglet « Administrateur » avec son code."),
    ("mot de passe, oublie, perdu",
     "La récupération du mot de passe n'est pas encore disponible. Contacte l'administrateur de la boutique."),
    ("categorie, article, produit, peluche, carte, jeu, outfit, accessoire",
     "Les articles sont rangés dans 5 catégories : peluches, packs de cartes, jeux vidéo, outfits Pokémon et petits articles. Va dans « Catégories » et change d'onglet pour les voir."),
    ("panier, commander, commande, acheter, achat",
     "Choisis tes articles, ouvre ton panier, puis remplis la fenêtre de commande : nom, prénom, numéro, moyen de paiement et livraison ou non."),
    ("payer, paiement, mtn, orange, carte bancaire, argent",
     "Tu peux payer par MTN Money, Orange Money ou carte bancaire. Après le paiement, tu reçois un code de paiement, et l'administrateur valide ton paiement."),
    ("livraison, livrer, recuperer, retrait, colis, delai",
     "Sans livraison, tu as une semaine pour récupérer ton colis. Avec livraison, tu indiques ta ville, ton quartier et ton adresse, et on te dit après le paiement combien de jours attendre (1 mois au maximum)."),
    ("voter, vote, favori, classement, prefere",
     "Dans la page « Vote », cherche ton Pokémon favori et appuie sur « Voter ». Le classement montre les Pokémon les plus votés. Tu as un seul vote, que tu peux changer à tout moment."),
    ("avis, note, commentaire, appreciation",
     "Dans la page « Avis », donne une note de 1 à 5 étoiles et écris ton commentaire. Il apparaît après validation par l'administrateur."),
    ("administrateur, admin, valide, validation",
     "L'administrateur valide les paiements et les avis, et gère la boutique."),
]


class Command(BaseCommand):
    help = "Crée les questions/réponses de départ du bot (sans écraser ce que l'admin a modifié)."

    def handle(self, *args, **options):
        for mots, reponse in QUESTIONS:
            QuestionBot.objects.get_or_create(mots_cles=mots, defaults={"reponse": reponse})
        self.stdout.write(self.style.SUCCESS("Questions du bot prêtes."))
