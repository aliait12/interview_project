from rest_framework import serializers
from .models import Offre, Question , QuestionSelectionnee

class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = ['id', 'titre', 'description', 'metier', 'filiere', 'branche', 'lieu', 'typecontrat', 'salaire']


class QuestionSerializer(serializers.ModelSerializer):
    offre = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Question
        fields = ['texte', 'duree_limite', 'niveau', 'offre']





# serializers.py
from rest_framework import serializers
from .models import Candidat, OffreCandidat, Entretien, Offre

class CandidatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidat
        fields = ['id', 'nomComplet', 'email', 'metierRecherche', 'filiere', 'branche']

class OffreCandidatSerializer(serializers.ModelSerializer):
    offre = OffreSerializer()
    class Meta:
        model = OffreCandidat
        fields = ['id', 'offre', 'date_ajout']

# class EntretienSerializer(serializers.ModelSerializer):
#     offre = OffreSerializer()
#     class Meta:
#         model = Entretien
#         fields = ['id', 'offre', 'token', 'date_creation', 'date_limite']

class EntretienSerializer(serializers.ModelSerializer):
    offre = OffreSerializer()
    statut = serializers.CharField(read_only=True)
    offre_titre = serializers.CharField(source='offre.titre', read_only=True)
    candidat_email = serializers.CharField(source='candidat.email', read_only=True)

    video_reponses = serializers.FileField(use_url=True, required=False, allow_null=True)


    class Meta:
        model = Entretien
        fields = [
            'id',
            'token',
            'statut',
            'date_creation',
            'date_limite',
            'termine',
            'offre_titre',
            'candidat_email',
            'video_reponses',
        ]
        read_only_fields = ['token', 'date_creation', 'statut']


class QuestionSelectionneeSerializer(serializers.ModelSerializer):
    question = QuestionSerializer()
    
    class Meta:
        model = QuestionSelectionnee
        fields = ['ordre', 'question']