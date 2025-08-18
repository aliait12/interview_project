from django.contrib import admin
from .models import Offre, Question, Candidat, Entretien, OffreCandidat

# Enregistre les modèles
admin.site.register(Offre)
admin.site.register(Question)
admin.site.register(Candidat)
admin.site.register(Entretien)
admin.site.register(OffreCandidat)

