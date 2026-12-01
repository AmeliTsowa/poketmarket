from django.core.management.base import BaseCommand

from boutique.models import Categorie

CATEGORIES = [  # (slug, nom, nombre d'emplacements ; None = libre)
    ("peluches", "Peluches", 10),
    ("cartes", "Packs de cartes", 20),
    ("jeux", "Jeux vidéo", None),
    ("outfits", "Outfits Pokémon", 10),
    ("petits-articles", "Petits articles", 10),
]


class Command(BaseCommand):
    help = "Crée les 5 catégories de POKETMARKET (sans effet si elles existent déjà)."

    def handle(self, *args, **options):
        for ordre, (slug, nom, nb) in enumerate(CATEGORIES, 1):
            Categorie.objects.update_or_create(
                slug=slug, defaults={"nom": nom, "ordre": ordre, "nb_emplacements": nb})
        self.stdout.write(self.style.SUCCESS("Catégories prêtes."))
