# from django.db import models
# import uuid
# from django.db import models
# from rest_framework import serializers


# class Offre(models.Model):
#     id = models.CharField(primary_key=True, max_length=20)  # e.g., OFF-2025-007
#     titre = models.CharField(max_length=255)
#     description = models.TextField()
#     metier = models.CharField(max_length=255)
#     filiere = models.CharField(max_length=255)
#     branche = models.CharField(max_length=255)
#     lieu = models.CharField(max_length=255)
#     typecontrat = models.CharField(max_length=50)
#     salaire = models.CharField(max_length=50)

#     def __str__(self):
#         return f"{self.id} - {self.titre}"



# class Question(models.Model):
#     NIVEAU_CHOICES = [
#         ('Facile', 'Facile'),
#         ('Moyen', 'Moyen'),
#         ('Difficile', 'Difficile'),
#     ]

#     offre = models.ForeignKey(Offre,on_delete=models.CASCADE,related_name='questions')
#     texte = models.TextField()
#     duree_limite = models.PositiveIntegerField(help_text="Durée en secondes")
#     niveau = models.CharField(max_length=20,choices=NIVEAU_CHOICES,default='Facile')

#     def __str__(self):
#         return f"[{self.niveau}] Question pour {self.offre.id}: {self.texte[:50]}"
    




# def generate_candidat_id():
#     return f"CAND-{uuid.uuid4().hex[:3].upper()}"


# import uuid
# from django.db import models

# def generate_candidat_id():
#     # ton implémentation déjà existante
#     return str(uuid.uuid4())[:10]


# class Candidat(models.Model):
#     id = models.CharField(primary_key=True, max_length=10, default=generate_candidat_id, editable=False)
#     nomComplet = models.CharField(max_length=100)
#     email = models.EmailField()
#     metierRecherche = models.CharField(max_length=100)
#     filiere = models.CharField(max_length=100)
#     branche = models.CharField(max_length=100)
#     universite = models.CharField(max_length=150)
#     diplome = models.CharField(max_length=150)
#     anneeDiplome = models.PositiveIntegerField()
#     competences = models.JSONField()
#     experience = models.CharField(max_length=255)
#     matchingScore = models.PositiveIntegerField()
#     dateCandidature = models.DateTimeField()

#     STATUS_CHOICES = [
#         ('Preselectionne', 'Préselectionné'),
#         ('Refuse', 'Refusé'),
#         ('Invite', 'Invité'),
#         ('EntretienPasse', 'Entretien Passé'),
#     ]
#     status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Preselectionne')

#     def __str__(self):
#         return f"{self.nomComplet} ({self.id})"



# class Entretien(models.Model):
#     candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='entretiens')
#     offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='entretiens')
#     token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_limite = models.DateTimeField(null=True, blank=True)

#     def __str__(self):
#         return f"Entretien {self.offre.titre} pour {self.candidat.email}"


# class OffreCandidat(models.Model):
#     offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='offre_candidats')
#     candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='offre_candidats')
#     date_ajout = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.candidat.nomComplet} pour {self.offre.titre}"





# ------------------ Entretien ------------------
# class Entretien(models.Model):
#     candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='entretiens')
#     offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='entretiens')
#     token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_limite = models.DateTimeField(null=True, blank=True)

#     def __str__(self):
#         return f"Entretien {self.offre.titre} pour {self.candidat.email}"
# class Entretien(models.Model):
#     candidat = models.ForeignKey('Candidat', on_delete=models.CASCADE, related_name='entretiens')
#     offre = models.ForeignKey('Offre', on_delete=models.CASCADE, related_name='entretiens')
#     token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_limite = models.DateTimeField(null=True, blank=True)
#     termine = models.BooleanField(default=False)

#     @property
#     def statut(self):
#         now = timezone.now()
#         if hasattr(self, 'termine') and self.termine:
#             return 'termine'
#         elif self.date_limite and now > self.date_limite:
#             return 'expire'
#         return 'actif'

#     def __str__(self):
#         return f"{self.offre.titre} - {self.candidat.email}"




from django.db import models
import uuid
from django.utils import timezone

# ------------------ Offre ------------------
class Offre(models.Model):
    id = models.CharField(primary_key=True, max_length=20)  # ex: OFF-2025-007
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


# ------------------ Question ------------------
class Question(models.Model):
    NIVEAU_CHOICES = [
        ('Facile', 'Facile'),
        ('Moyen', 'Moyen'),
        ('Difficile', 'Difficile'),
    ]

    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='questions')
    texte = models.TextField()
    duree_limite = models.PositiveIntegerField(help_text="Durée en secondes")
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='Facile')

    def __str__(self):
        return f"[{self.niveau}] Question pour {self.offre.id}: {self.texte[:50]}"


# ------------------ Candidat ------------------
def generate_candidat_id():
    return str(uuid.uuid4())[:10]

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
    dateCandidature = models.DateTimeField(default=timezone.now)

    STATUS_CHOICES = [
        ('Preselectionne', 'Préselectionné'),
        ('Refuse', 'Refusé'),
        ('Invite', 'Invité'),
        ('EntretienPasse', 'Entretien Passé'),
        ('Retire', 'Retiré'),
        ('Pending', 'En attente'),
        ('Entretient', "Entretien"),
        ('EnProcessus', "En Processus d'entretien"),
        ('EnNegotiation', 'En négociation'),
        ('Recrute', 'Recruté'),
    ]
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Preselectionne')

    def __str__(self):
        return f"{self.nomComplet} ({self.id})"




from django.core.exceptions import ValidationError
# class Entretien(models.Model):
#     STATUT_CHOICES = [
#         ('actif', 'Actif'),
#         ('expire', 'Expiré'),
#         ('termine', 'Terminé'),
#     ]

#     candidat = models.ForeignKey('Candidat', on_delete=models.CASCADE, related_name='entretiens')
#     offre = models.ForeignKey('Offre', on_delete=models.CASCADE, related_name='entretiens')
#     token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_limite = models.DateTimeField(null=True, blank=True)
#     statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
#     termine = models.BooleanField(default=False)

#     class Meta:
#         verbose_name = "Entretien"
#         verbose_name_plural = "Entretiens"
#         ordering = ['-date_creation']

#     def clean(self):
#         """Validation supplémentaire"""
#         if self.date_limite and self.date_limite < timezone.now():
#             raise ValidationError("La date limite ne peut pas être dans le passé")

#     @property
#     def statut(self):
#         """Détermine dynamiquement le statut"""
#         if self.termine:
#             return 'termine'
#         if self.date_limite and timezone.now() > self.date_limite:
#             return 'expire'
#         return 'actif'

#     def get_statut_display(self):
#         """Version lisible du statut"""
#         return dict(self.STATUT_CHOICES).get(self.statut, 'Inconnu')

#     def __str__(self):
#         return f"{self.offre.titre} - {self.candidat.email} ({self.get_statut_display()})"

class Entretien(models.Model):

    STATUT_CHOICES = [
        ("PENDING", "En attente"),
        ("IN_PROGRESS", "En cours"),
        ("COMPLETED", "Terminé"),
        ("EXPIRED", "Expiré"),
    ]

    candidat = models.ForeignKey('Candidat', on_delete=models.CASCADE, related_name='entretiens')
    offre = models.ForeignKey('Offre', on_delete=models.CASCADE, related_name='entretiens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PENDING')
    termine = models.BooleanField(default=False)
    video_reponses = models.FileField(upload_to='entretiens/', null=True, blank=True)

    class Meta:
        verbose_name = "Entretien"
        verbose_name_plural = "Entretiens"
        ordering = ['-date_creation']

    @property
    def current_statut(self):
        """Calculate current status dynamically"""
        if self.termine:
            return 'TERMINE'
        if self.date_limite and timezone.now() > self.date_limite:
            return 'EXPIRE'
        return self.statut

    def clean(self):
        """Additional validation"""
        if self.date_limite and self.date_limite < timezone.now():
            raise ValidationError("La date limite ne peut pas être dans le passé")

    # def save(self, *args, **kwargs):
    #     """Override save to update status"""
    #     self.statut = self.current_statut
    #     super().save(*args, **kwargs)

    def save(self, *args, **kwargs):
        force_statut = kwargs.pop('force_statut', None)
        if force_statut:
            self.statut = force_statut
        else:
            self.statut = self.current_statut
        super().save(*args, **kwargs)


    def __str__(self):
        return f"{self.offre.titre} - {self.candidat.email} ({self.get_statut_display()})"


# ------------------ OffreCandidat ------------------
class OffreCandidat(models.Model):
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='offre_candidats')
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='offre_candidats')
    date_ajout = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidat.nomComplet} pour {self.offre.titre}"




class QuestionSelectionnee(models.Model):
    entretien = models.ForeignKey(Entretien, on_delete=models.CASCADE, related_name="questions_selectionnees")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="selections")
    ordre = models.PositiveIntegerField()  # ex: Q1, Q2, Q3...
    temps_attribue = models.IntegerField(help_text="Temps en secondes accordé à cette question")

    class Meta:
        unique_together = ('entretien', 'question')
        ordering = ['ordre']

    def __str__(self):
        return f"Q{self.ordre} - {self.question.texte[:30]} (Entretien {self.entretien.token})"



