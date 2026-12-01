from django.contrib import admin
from django.utils import timezone

from .models import Commande, JournalAdmin, Notification, Paiement


def _notifier(commande, message):
    Notification.objects.create(utilisateur=commande.utilisateur, message=message)


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ["commande", "methode", "numero", "code", "statut", "date_creation"]
    list_filter = ["statut", "methode"]
    actions = ["valider", "refuser", "confirmer_livraison"]

    @admin.action(description="Valider le paiement et envoyer le code au client")
    def valider(self, request, queryset):
        n = 0
        for p in queryset.filter(statut=Paiement.EN_ATTENTE).select_related("commande__utilisateur"):
            c = p.commande
            p.statut, p.valide_par, p.date_validation = Paiement.VALIDE, request.user, timezone.now()
            p.save()
            c.statut = Commande.VALIDEE
            c.save()
            if c.livraison:
                suite = f"Livraison estimée dans {c.livraison_info.delai_jours} jour(s)."
            else:
                suite = "Tu as une semaine pour venir récupérer ton colis."
            _notifier(c, f"Ton paiement de la commande n°{c.id} est validé. {suite} "
                         f"Ton code de paiement : {p.code}. Garde-le et donne-le à la livraison "
                         f"ou au retrait pour confirmer ton paiement.")
            JournalAdmin.objects.create(admin=request.user, action="paiement validé", detail=f"commande {c.id}")
            n += 1
        self.message_user(request, f"{n} paiement(s) validé(s), code envoyé aux clients.")

    @admin.action(description="Refuser le paiement")
    def refuser(self, request, queryset):
        n = 0
        for p in queryset.filter(statut=Paiement.EN_ATTENTE).select_related("commande__utilisateur"):
            c = p.commande
            p.statut, p.valide_par, p.date_validation = Paiement.REFUSE, request.user, timezone.now()
            p.save()
            c.statut = Commande.ANNULEE
            c.save()
            _notifier(c, f"Ton paiement de la commande n°{c.id} a été refusé par l'administrateur. "
                         f"La commande est annulée. Contacte-nous pour plus d'informations.")
            JournalAdmin.objects.create(admin=request.user, action="paiement refusé", detail=f"commande {c.id}")
            n += 1
        self.message_user(request, f"{n} paiement(s) refusé(s), clients prévenus.")

    @admin.action(description="Confirmer la livraison (code donné par le client)")
    def confirmer_livraison(self, request, queryset):
        n = 0
        for p in queryset.filter(statut=Paiement.VALIDE).select_related("commande__utilisateur"):
            c = p.commande
            c.statut = Commande.TERMINEE
            c.save()
            _notifier(c, f"Merci ! Ta commande n°{c.id} est livrée et ton paiement est confirmé.")
            JournalAdmin.objects.create(admin=request.user, action="livraison confirmée", detail=f"commande {c.id}")
            n += 1
        self.message_user(request, f"{n} commande(s) terminée(s).")
