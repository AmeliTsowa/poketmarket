from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import JournalAdmin, Paiement, Utilisateur

DONNEES = {"nom_complet": "Ada Test", "age": 22, "telephone": "699123456",
           "email": "Ada@Test.com", "password": "motdepasse123"}


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()  # remet à zéro la limite d'essais

    def post(self, url, data):
        return self.client.post(url, data, format="json")

    def test_inscription_puis_connexion(self):
        r = self.post("/api/auth/inscription/", DONNEES)
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password", r.data["utilisateur"])
        r = self.post("/api/auth/connexion/", {"email": "ada@test.com", "password": DONNEES["password"]})
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)

    def test_mauvais_mot_de_passe(self):
        self.post("/api/auth/inscription/", DONNEES)
        r = self.post("/api/auth/connexion/", {"email": "ada@test.com", "password": "faux"})
        self.assertEqual(r.status_code, 400)

    def test_email_deja_utilise(self):
        self.post("/api/auth/inscription/", DONNEES)
        self.assertEqual(self.post("/api/auth/inscription/", DONNEES).status_code, 400)

    def test_mot_de_passe_chiffre(self):
        self.post("/api/auth/inscription/", DONNEES)
        self.assertNotEqual(Utilisateur.objects.get().password, DONNEES["password"])

    @override_settings(ADMIN_CODE="1234")
    def test_connexion_admin(self):
        Utilisateur.objects.create_superuser("boss@test.com", "motdepasse123",
                                             nom_complet="Boss", age=30, telephone="699000000")
        base = {"email": "boss@test.com", "password": "motdepasse123"}
        self.assertEqual(self.post("/api/auth/admin/connexion/", {**base, "code": "0000"}).status_code, 403)
        self.assertEqual(self.post("/api/auth/admin/connexion/", {**base, "code": "1234"}).status_code, 200)
        self.assertEqual(JournalAdmin.objects.count(), 1)
        self.post("/api/auth/inscription/", DONNEES)  # un client ne peut pas passer par l'accès admin
        r = self.post("/api/auth/admin/connexion/",
                      {"email": "ada@test.com", "password": DONNEES["password"], "code": "1234"})
        self.assertEqual(r.status_code, 403)

    def test_code_de_paiement(self):
        code = Paiement.generer_code()
        self.assertTrue(code.isdigit() and len(code) == 4 and code != "0000")
