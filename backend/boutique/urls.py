from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views, views_commandes

urlpatterns = [
    path("auth/inscription/", views.Inscription.as_view()),
    path("auth/connexion/", views.Connexion.as_view()),
    path("auth/admin/connexion/", views.ConnexionAdmin.as_view()),
    path("auth/refresh/", TokenRefreshView.as_view()),
    path("moi/", views.Moi.as_view()),
    path("catalogue/", views.Catalogue.as_view()),
    path("votes/", views.Votes.as_view()),
    path("avis/", views.AvisListe.as_view()),
    path("bot/", views.Bot.as_view()),
    path("livraison/", views_commandes.ZonesLivraison.as_view()),
    path("commandes/", views_commandes.Commandes.as_view()),
    path("notifications/", views_commandes.Notifications.as_view()),
]
