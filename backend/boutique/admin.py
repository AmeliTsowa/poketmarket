from django.contrib import admin
from . import models
@admin.register(models.Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    """Lecture seule : on ne voit que le nom (ni e-mail, ni téléphone, ni mot de passe)."""
    list_display = ["nom_complet", "role", "date_inscription"]
    search_fields = ["nom_complet"]
    fields = ["nom_complet", "role", "date_inscription"]
    readonly_fields = ["nom_complet", "role", "date_inscription"]
    def has_add_permission(self, request):
        return False
for modele in (models.Categorie, models.Produit, models.Commande, models.Livraison,
               models.Notification, models.Vote, models.Avis, models.QuestionBot, models.JournalAdmin):
    admin.site.register(modele)
from . import admin_paiements