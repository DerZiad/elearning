"""Smoke tests: every page renders and the exercise flows still work."""
import os
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.test import TestCase

from apps.accounts.models import Personne, hash_password
from apps.grammar.models import Reponse as GrammarReponse
from apps.grammar.models import Ubung
from apps.horen.models import ModelTest, Question
from apps.lesen.models import Text
from apps.lesen.models import Ubung as LesenUbung

PUBLIC_PAGES = ["/", "/Auth/signin", "/Auth/signup", "/Auth/recover", "/aboutus", "/impressum",
                "/essatials/", "/essatials/allemagne", "/essatials/autriche", "/Grammar/alphabet", "/Grammar/pronomscours"]
LEARNER_PAGES = ["/", "/choice", "/afficher", "/edit", "/forum", "/aboutus", "/Grammar/", "/Grammar/menuCours",
                 "/Grammar/ubung", "/Grammar/frage", "/Grammar/gegenteile", "/Grammar/bestimmte-artikel",
                 "/Grammar/unbestimmte-artikel", "/Grammar/artikel", "/Grammar/adjektive", "/Grammar/adverbes",
                 "/Grammar/numeraux", "/Grammar/pronompersonnels", "/Grammar/pronomsindefinis", "/Lesen/",
                 "/Horen/", "/Horen/?id=1", "/Horen/poadcast/", "/Schreiben/"]


class SmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with mock.patch.dict(os.environ, {"SEED_TEST_DATA": "false"}):
            call_command("seed", verbosity=0)

    def login(self, email="demo@deutsch.lernen", password="Deutsch2024!"):
        response = self.client.post("/Auth/signin", {"email": email, "password": password})
        self.assertEqual(response.status_code, 302)

    def test_public_pages(self):
        for url in PUBLIC_PAGES:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_learner_pages(self):
        self.login()
        for url in LEARNER_PAGES:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_pages_are_in_german(self):
        response = self.client.get("/")
        self.assertContains(response, '<html lang="de">')
        self.assertContains(response, "Lerne Deutsch")
        self.assertContains(self.client.get("/Auth/signin"), "Passwort vergessen?")

    def test_protected_pages_redirect_when_logged_out(self):
        for url in ["/Grammar/frage", "/Lesen/", "/Horen/", "/Schreiben/", "/forum", "/edit"]:
            self.assertEqual(self.client.get(url).status_code, 302)

    def _answer_grammar(self, quiz_type, url, right=True):
        questions = list(Ubung.objects.filter(type=quiz_type).order_by("id")[:6])
        data = {"_count": "6"}
        data.update({q.frage: (q.losung if right else "???") for q in questions})
        return self.client.post(url, data)

    def test_grammar_quizzes_score_points(self):
        self.login()
        for quiz_type, url in [("frage", "/Grammar/frage"), ("gegen", "/Grammar/gegenteile"),
                               ("ba", "/Grammar/bestimmte-artikel"), ("ua", "/Grammar/unbestimmte-artikel")]:
            response = self._answer_grammar(quiz_type, url)
            self.assertContains(response, "6 / 6")
        self.assertEqual(Personne.objects.get(username="demo").succes_grammar, 24)

    def test_wrong_fragewoerter_come_back(self):
        self.login()
        self._answer_grammar("frage", "/Grammar/frage", right=False)
        self.assertFalse(GrammarReponse.objects.filter(ubung__type="frage").exists())

    def test_two_learners_can_answer_the_same_question(self):
        Personne.objects.create(email="b@b.de", password=hash_password("Second1234"), nom="Bb", prenom="Bb",
                                username="second", datedenaissance="2000-01-01", valid=True)
        self.login()
        self._answer_grammar("gegen", "/Grammar/gegenteile")
        self.client.get("/Auth/disconnect")
        self.login("b@b.de", "Second1234")
        response = self._answer_grammar("gegen", "/Grammar/gegenteile")
        self.assertContains(response, "6 / 6")

    def test_incomplete_quiz_shows_error(self):
        self.login()
        q = Ubung.objects.filter(type="ba").first()
        response = self.client.post("/Grammar/bestimmte-artikel", {"_count": "6", q.frage: q.losung})
        self.assertContains(response, "Es fehlen Antworten")

    def test_reading_flow(self):
        self.login()
        for text in Text.objects.all():
            data = {"id": text.id}
            data.update({u.frage: u.losung for u in LesenUbung.objects.filter(numtext=text)})
            self.assertContains(self.client.post("/Lesen/", data), "4 / 4")
        self.assertEqual(Personne.objects.get(username="demo").succes_lesen, 8)
        self.assertContains(self.client.get("/Lesen/"), "alle verfügbaren Texte")

    def test_listening_flow(self):
        self.login()
        test = ModelTest.objects.first()
        data = {"id": test.id}
        data.update({q.quest: q.reponse for q in Question.objects.filter(audio__modeltest=test)})
        self.assertEqual(self.client.post("/Horen/", data).status_code, 302)
        self.assertEqual(Personne.objects.get(username="demo").succes_horen, 1)

    def test_signup_and_confirmation(self):
        self.assertEqual(self.client.post("/Auth/signup", {"id": "1", "email": "demo@deutsch.lernen"}).json(),
                         {"email": "Diese E-Mail-Adresse wird bereits verwendet"})
        response = self.client.post("/Auth/signup", {
            "nom": "Muster", "prenom": "Max", "datedenaissance": "1-2-2001", "username": "maxi",
            "password": "Passwort1234", "email": "max@example.com", "sexe": "Homme", "address": "Hauptstraße 1, Berlin"})
        self.assertContains(response, "max@example.com")
        self.assertEqual(len(mail.outbox), 1)
        code = self.client.session["codeG"]
        self.assertIn(code, mail.outbox[0].body)
        self.assertEqual(self.client.post("/Auth/confirm", {"email": "max@example.com", "code": code}).status_code, 302)
        self.assertTrue(Personne.objects.get(username="maxi").valid)

    def test_writing_peer_correction(self):
        other = Personne.objects.create(email="b@b.de", password=hash_password("Second1234"), nom="Bb", prenom="Bb",
                                        username="second", datedenaissance="2000-01-01", valid=True)
        self.login("b@b.de", "Second1234")
        page = self.client.get("/Schreiben/")
        first = page.context["exercice"]
        self.client.post("/Schreiben/", {"id": first.id, "schreiben": "Hallo Michael, wie geht es dir?"})
        self.client.get("/Auth/disconnect")
        self.login()
        exercise = self.client.get("/Schreiben/").context["exercice"]
        response = self.client.post("/Schreiben/", {"id": exercise.id, "schreiben": "Liebe Anna, ich komme gern."})
        self.assertContains(response, "Hallo Michael")
        own, peer = response.context["reponseperso"], response.context["reponse"]
        self.assertEqual(peer.personne, other)
        response = self.client.post("/Schreiben/correction", {
            "id": peer.id, "idperso": own.id, "correction": "Hallo Michael, wie geht es dir? Gut.",
            "remarque": "Sehr schön geschrieben!"})
        self.assertContains(response, "Super gemacht")
        self.assertEqual(mail.outbox[-1].to, ["b@b.de"])

    def test_forum_and_bad_words(self):
        self.login()
        self.client.post("/forum", {"subject": "der die das", "message": "Wie lernt man die Artikel?"})
        self.assertContains(self.client.get("/forum"), "Wie lernt man die Artikel?")
        response = self.client.post("/forum", {"subject": "hey", "message": "you idiot"})
        self.assertContains(response, "Schimpfwörter")

    def test_profile_save_does_not_delete_account(self):
        self.login()
        self.client.post("/edit", {"action": "changeinfo", "nom": "Neu", "prenom": "Demo", "address": "Meknès",
                                   "dateday": "3", "datemonth": "4", "dateyear": "1999", "sexe": "Femme"})
        self.assertEqual(Personne.objects.get(username="demo").nom, "Neu")

    def test_admin_can_use_the_site_sign_in_form(self):
        for login in ("admin", "admin@deutsch.lernen"):
            self.client.logout()
            response = self.client.post("/Auth/signin", {"email": login, "password": "admin"})
            self.assertRedirects(response, "/admin/")
        self.client.logout()
        response = self.client.post("/Auth/signin", {"email": "admin", "password": "wrong"})
        self.assertContains(response, "ungültig")



class TestDataTests(TestCase):
    """The fictional learners, posts and essays loaded by default on first start."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed", verbosity=0)

    def test_test_learners_have_progress(self):
        lukas = Personne.objects.get(email="lukas@deutsch.lernen")
        self.assertEqual(lukas.succes_grammar, GrammarReponse.objects.filter(pers=lukas).count())
        self.assertGreater(lukas.total_success, 70)
        response = self.client.post("/Auth/signin", {"email": "lukas@deutsch.lernen", "password": "Deutsch2024!"})
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get("/"), "lukas")
        self.assertContains(self.client.get("/forum"), "wohin")
        call_command("seed", verbosity=0)  # running again changes nothing
        self.assertEqual(Personne.objects.filter(email="lukas@deutsch.lernen").count(), 1)
        self.assertEqual(Ubung.objects.filter(frage="'?' Tisch").count(), 1)

    def test_pages_work_with_test_data(self):
        response = self.client.post("/Auth/signin", {"email": "demo@deutsch.lernen", "password": "Deutsch2024!"})
        self.assertEqual(response.status_code, 302)
        for page in ["/Grammar/frage", "/Lesen/", "/Horen/", "/Schreiben/", "/forum"]:
            self.assertEqual(self.client.get(page).status_code, 200, page)
