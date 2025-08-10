from django.db import models



class Offre(models.Model):
    id = models.CharField(primary_key=True, max_length=20)  # e.g., OFF-2025-007
    titre = models.CharField(max_length=255)
    description = models.TextField()
    metier = models.CharField(max_length=255)
    filiere = models.CharField(max_length=255)
    branche = models.CharField(max_length=255)
    lieu = models.CharField(max_length=255)
    typecontrat = models.CharField(max_length=50)
    salaire = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.id} - {self.titre}"
class Question(models.Model):
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='questions')
    texte = models.TextField()
    duree_limite = models.PositiveIntegerField(help_text="Durée en secondes")

    def __str__(self):
        return f"Question pour {self.offre.id}: {self.texte[:50]}"



import uuid
from django.db import models

def generate_candidat_id():
    return f"CAND-{uuid.uuid4().hex[:3].upper()}"

class Candidat(models.Model):
    id = models.CharField(primary_key=True, max_length=10, default=generate_candidat_id, editable=False)
    nomComplet = models.CharField(max_length=100)
    email = models.EmailField()
    metierRecherche = models.CharField(max_length=100)
    filiere = models.CharField(max_length=100)
    branche = models.CharField(max_length=100)
    universite = models.CharField(max_length=150)
    diplome = models.CharField(max_length=150)
    anneeDiplome = models.PositiveIntegerField()
    competences = models.JSONField()
    experience = models.CharField(max_length=255)
    matchingScore = models.PositiveIntegerField()
    dateCandidature = models.DateTimeField()

    STATUS_CHOICES = [
        ('Preselectionne', 'Préselectionné'),
        ('Refuse', 'Refusé'),
        ('Invite', 'Invité'),
        ('EntretienPasse', 'Entretien Passé'),
    ]
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Preselectionne')

    def __str__(self):
        return f"{self.nomComplet} ({self.id})"



class Entretien(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='entretiens')
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='entretiens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Entretien {self.offre.titre} pour {self.candidat.email}"
