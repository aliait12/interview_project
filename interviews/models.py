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
