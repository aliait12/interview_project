from rest_framework import serializers
from .models import Offre, Question

class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = ['id', 'titre', 'description', 'metier', 'filiere', 'branche', 'lieu', 'typecontrat', 'salaire']

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'texte', 'duree_limite', 'offre']
