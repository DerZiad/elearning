"""Fictional test data: extra exercises plus a few learners with progress.

Everything here is invented. ``load()`` is safe to run on every start: content
is matched on its question text, and a learner's activity is only created
together with the learner.
"""
import datetime

from apps.accounts.models import Personne, hash_password
from apps.grammar import models as grammar
from apps.home.models import Message
from apps.horen.models import ModelTest, ReponseHoren
from apps.lesen import models as lesen
from apps.schreiben import models as schreiben

PASSWORD = "Deutsch2024!"

# (type, question, right answer, wrong choices)
GRAMMAR = [
    ("frage", "? wohnst du? Ich wohne in Berlin.", "wo", ["wann", "wer", "was"]),
    ("frage", "? kommst du nach Hause? Um 18 Uhr.", "wann", ["wo", "wie", "wer"]),
    ("frage", "? heißt du? Ich heiße Lena.", "wie", ["was", "wo", "wann"]),
    ("frage", "? kostet das Buch? Zwölf Euro.", "wie viel", ["wo", "wer", "warum"]),
    ("frage", "? fährst du nach Spanien? Weil ich Urlaub habe.", "warum", ["was", "wo", "wer"]),
    ("frage", "? ist dein Lehrer? Herr Schmidt.", "wer", ["wo", "wann", "wie"]),
    ("gegen", "alt--'?'", "jung", ["klein", "laut", "schnell"]),
    ("gegen", "schnell--'?'", "langsam", ["hell", "teuer", "warm"]),
    ("gegen", "teuer--'?'", "billig", ["lang", "alt", "voll"]),
    ("gegen", "laut--'?'", "leise", ["dick", "gross", "neu"]),
    ("gegen", "warm--'?'", "kalt", ["gross", "dick", "jung"]),
    ("gegen", "voll--'?'", "leer", ["alt", "klein", "gut"]),
    ("ba", "'?' Tisch", "der", ["die", "das"]),
    ("ba", "'?' Lampe", "die", ["der", "das"]),
    ("ba", "'?' Fenster", "das", ["der", "die"]),
    ("ba", "'?' Stuhl", "der", ["die", "das"]),
    ("ba", "'?' Auto", "das", ["der", "die"]),
    ("ba", "'?' Schule", "die", ["der", "das"]),
    ("ua", "'?'-- Katze", "eine", ["ein"]),
    ("ua", "'?'-- Buch", "ein", ["eine"]),
    ("ua", "'?'-- Hund", "ein", ["eine"]),
    ("ua", "'?'-- Tasche", "eine", ["ein"]),
    ("ua", "'?'-- Apfel", "ein", ["eine"]),
    ("ua", "'?'-- Blume", "eine", ["ein"]),
]

READING = [
    (3, "Ein Tag in München",
     "Tobias wohnt seit zwei Jahren in München. Er arbeitet als Koch in einem kleinen Restaurant in der "
     "Altstadt. Jeden Morgen fährt er mit dem Fahrrad zur Arbeit, denn das Restaurant ist nur zehn Minuten "
     "von seiner Wohnung entfernt. Am Montag ist das Restaurant geschlossen. Dann besucht Tobias oft seine "
     "Schwester Clara. Sie wohnt in Augsburg und hat zwei Kinder. Am Abend spielen sie zusammen Karten oder "
     "backen Pizza. Im Sommer möchte Tobias mit Clara und den Kindern an den Bodensee fahren.",
     [("Was ist Tobias von Beruf?", "Koch", ["Lehrer", "Arzt"]),
      ("Wie fährt Tobias zur Arbeit?", "mit dem Fahrrad", ["mit dem Bus", "mit dem Auto"]),
      ("Wann ist das Restaurant geschlossen?", "am Montag", ["am Sonntag", "am Freitag"]),
      ("Wo wohnt Clara?", "in Augsburg", ["in München", "in Hamburg"])]),
    (4, "Einkaufen am Samstag",
     "Am Samstag geht Familie Becker auf den Markt. Frau Becker kauft Tomaten, Kartoffeln und zwei Kilo "
     "Äpfel. Herr Becker möchte frischen Fisch, aber der Fischstand hat heute keinen Lachs mehr. Deshalb "
     "kauft er Käse und Brot. Die Tochter Mia bekommt einen Apfelsaft. Zusammen bezahlen sie 23 Euro. "
     "Danach trinken sie im Café am Markt einen Kaffee und gehen um elf Uhr nach Hause.",
     [("Wann geht Familie Becker auf den Markt?", "am Samstag", ["am Sonntag", "am Mittwoch"]),
      ("Wie viele Kilo Äpfel kauft Frau Becker?", "zwei", ["drei", "fünf"]),
      ("Was kauft Herr Becker statt Fisch?", "Käse und Brot", ["Wurst und Eier", "Milch und Butter"]),
      ("Wie viel bezahlen sie zusammen?", "23 Euro", ["32 Euro", "13 Euro"])]),
]

WRITING = [
    ("Neue Wohnung", "Sie sind in eine neue Wohnung umgezogen. Schreiben Sie Ihrem Freund Paul eine E-Mail:\n"
     "– Wo ist die Wohnung?\n– Wie viele Zimmer hat sie?\n– Laden Sie Paul zu einer Party ein."),
    ("Termin beim Arzt absagen", "Sie haben morgen um 10 Uhr einen Termin bei Dr. Schneider, aber Sie können "
     "nicht kommen. Schreiben Sie eine kurze E-Mail:\n– Entschuldigen Sie sich.\n– Nennen Sie den Grund.\n"
     "– Bitten Sie um einen neuen Termin."),
    ("Mein Wochenende", "Ihre Kursleiterin möchte wissen, was Sie am Wochenende gemacht haben. Schreiben Sie "
     "etwa 50 Wörter:\n– Wo waren Sie?\n– Mit wem?\n– Was hat Ihnen gefallen?"),
]

# email, first name, last name, username, city, sex, birth year, grammar per type, reading texts, listening tests
LEARNERS = [
    ("yasmine@deutsch.lernen", "Yasmine", "Alaoui", "yasmine", "Rabat, Marokko", "Femme", 2001,
     {"frage": 12, "gegen": 6, "ba": 18, "ua": 12}, [1, 2, 3], [1, 2]),
    ("karim@deutsch.lernen", "Karim", "Benali", "karim", "Fès, Marokko", "Homme", 1999,
     {"frage": 6, "ba": 12, "ua": 6}, [1], [1]),
    ("sofia@deutsch.lernen", "Sofia", "Martin", "sofia", "Casablanca, Marokko", "Femme", 2002,
     {"gegen": 12, "ba": 6}, [2, 4], []),
    ("lukas@deutsch.lernen", "Lukas", "Weber", "lukas", "Meknès, Marokko", "Homme", 2000,
     {"frage": 18, "gegen": 18, "ba": 18, "ua": 18}, [1, 2, 3, 4], [1, 2]),
    ("nadia@deutsch.lernen", "Nadia", "Haddad", "nadia", "Tanger, Marokko", "Femme", 2003,
     {"ua": 6}, [], []),
]
UNCONFIRMED = ("omar@deutsch.lernen", "Omar", "Tazi", "omar", "Agadir, Marokko", "Homme", 2001)

FORUM = [
    ("yasmine", "Tipp für der / die / das",
     "Ich lerne die Nomen mit einer Farbe: Blau für der, Rot für die, Grün für das. Das funktioniert bei mir super!"),
    ("karim", "Wer übt mit mir Sprechen?",
     "Ich suche einen Partner, um abends 20 Minuten Deutsch zu sprechen. Niveau A2. Wer hat Lust?"),
    ("lukas", "Hörverstehen geschafft",
     "Ich habe beide Hörtests bestanden. Mein Tipp: Hört beim ersten Mal zu, ohne die Fragen zu lesen."),
    ("sofia", "Unterschied zwischen wo und wohin?",
     "Ich verwechsle immer „wo“ und „wohin“. Kann jemand das mit einem einfachen Beispiel erklären?"),
    ("lukas", "Re: wo / wohin",
     "„Wo wohnst du?“ = Ort (ohne Bewegung). „Wohin fährst du?“ = Richtung (mit Bewegung)."),
    ("nadia", "Hallo zusammen!",
     "Ich bin neu hier und lerne seit einem Monat Deutsch. Ich freue mich auf den Austausch!"),
]

# author, topic, text, corrected by (username or None), correction, remark
ESSAYS = [
    ("yasmine", "Mein Wochenende",
     "Am Samstag war ich mit meiner Schwester in Rabat. Wir haben am Strand gegessen und viel gelacht. "
     "Am Sonntag habe ich Deutsch gelernt und einen Film gesehen. Das Wochenende war sehr schön.",
     "lukas",
     "Am Samstag war ich mit meiner Schwester in Rabat. Wir haben am Strand gegessen und viel gelacht. "
     "Am Sonntag habe ich Deutsch gelernt und einen Film gesehen. Das Wochenende war sehr schön.",
     "Sehr gut! Keine Fehler. Vielleicht noch ein Satz dazu, was dir am besten gefallen hat."),
    ("lukas", "Neue Wohnung",
     "Lieber Paul, ich habe eine neue Wohnung in Meknès. Sie hat drei Zimmer und ein grosse Balkon. "
     "Am Freitag mache ich eine Party. Kommst du? Viele Grüße, Lukas",
     "yasmine",
     "Lieber Paul, ich habe eine neue Wohnung in Meknès. Sie hat drei Zimmer und einen großen Balkon. "
     "Am Freitag mache ich eine Party. Kommst du? Viele Grüße, Lukas",
     "„der Balkon“ ist maskulin: einen großen Balkon. Sonst prima!"),
    ("karim", "Termin beim Arzt absagen",
     "Sehr geehrter Dr. Schneider, leider ich kann morgen nicht kommen, weil ich muss arbeiten. "
     "Haben Sie nächste Woche ein Termin? Mit freundlichen Grüßen, Karim Benali",
     None, None, None),
    ("sofia", "Neue Wohnung",
     "Hallo Paul! Meine neue Wohnung ist in Casablanca, nah am Meer. Sie hat zwei Zimmer und eine Küche. "
     "Ich mache am Samstag eine Party, du bist eingeladen! Bis bald, Sofia",
     None, None, None),
]


def load(stdout=None):
    _content()
    created = _learners()
    if stdout and created:
        stdout.write(f"Created {created} test learners with progress, forum posts and essays.")


def _content():
    for kind, question, answer, wrong in GRAMMAR:
        ubung, new = grammar.Ubung.objects.get_or_create(frage=question, type=kind, defaults={"losung": answer})
        if new:
            grammar.Essai.objects.bulk_create(grammar.Essai(choix=c, numf=ubung) for c in wrong)

    for text_id, title, body, questions in READING:
        text, new = lesen.Text.objects.get_or_create(id=text_id, defaults={"title": title, "text": body})
        if not new:
            continue
        for question, answer, wrong in questions:
            ubung = lesen.Ubung.objects.create(frage=question, losung=answer, type="frage", numtext=text)
            lesen.Essai.objects.bulk_create(lesen.Essai(choix=c, numf=ubung) for c in wrong)

    for topic, instructions in WRITING:
        schreiben.Excercice.objects.get_or_create(sujet=topic, defaults={"text": instructions})


def _learners():
    created = {}
    for email, first, last, username, city, sex, year, grammar_done, texts, tests in LEARNERS:
        if Personne.objects.filter(email=email).exists():
            continue
        personne = _personne(email, first, last, username, city, sex, year, valid=True)
        grammar_count = 0
        for kind, count in grammar_done.items():
            for ubung in grammar.Ubung.objects.filter(type=kind).order_by("id")[:count]:
                grammar.Reponse.objects.create(ubung=ubung, pers=personne, valide=True)
                grammar_count += 1
        reading = lesen.Ubung.objects.filter(numtext_id__in=texts, type="frage")
        for ubung in reading:
            lesen.Reponse.objects.create(ubung=ubung, pers=personne, valide=True)
        listening = ModelTest.objects.filter(id__in=tests)
        for test in listening:
            ReponseHoren.objects.create(personnes=personne, modeltest=test, valid=True)
        personne.succes_grammar = grammar_count
        personne.succes_lesen = reading.count()
        personne.succes_horen = listening.count()
        personne.save()
        created[username] = personne

    if not created:
        return 0

    email, first, last, username, city, sex, year = UNCONFIRMED
    if not Personne.objects.filter(email=email).exists():
        _personne(email, first, last, username, city, sex, year, valid=False)

    for author, subject, message in FORUM:
        if author in created:
            Message.objects.create(personne=created[author], subject=subject, message=message)

    for author, topic, text, corrector, corrected_text, remark in ESSAYS:
        if author not in created:
            continue
        reponse = schreiben.Reponse.objects.create(
            personne=created[author], excercice=schreiben.Excercice.objects.get(sujet=topic), rep=text,
            legal=True, corrected=corrector is not None,
        )
        if corrector:
            schreiben.Correction.objects.create(reponse=reponse, text=corrected_text, remarque=remark)
    return len(created)


def _personne(email, first, last, username, city, sex, year, valid):
    return Personne.objects.create(
        email=email, password=hash_password(PASSWORD), prenom=first, nom=last, username=username,
        datedenaissance=datetime.date(year, 3, 14), Address=city, Sexe=sex, valid=valid,
    )
