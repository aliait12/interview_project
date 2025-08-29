from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from .models import Offre, Question, Candidat, Entretien , OffreCandidat
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .serializers import QuestionSerializer
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from .models import Recruteur, Offre   # ✅ importer les deux modèles



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from .models import Recruteur, Offre, OffreCandidat, Entretien


class api_recruteur(APIView):
    """
    Retourne les informations d'un recruteur, ses offres, le nombre de candidats par offre,
    et le nombre d'entretiens planifiés.
    """
    def get(self, request, recruteur_id):
        try:
            recruteur = Recruteur.objects.get(id=recruteur_id)
        except Recruteur.DoesNotExist:
            return Response({'error': 'Recruteur non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        # Offres avec nombre de candidats
        offres = Offre.objects.filter(recruteur=recruteur).annotate(nb_candidats=Count('offre_candidats'))

        # Total candidats
        total_candidats = OffreCandidat.objects.filter(offre__recruteur=recruteur).count()

        offres_data = []
        for offre in offres:
            # Nombre d'entretiens planifiés pour chaque offre
            nb_ent_planifies_offre = Entretien.objects.filter(offre=offre, termine=False).count()
            offres_data.append({
                'id': offre.id,
                'titre': offre.titre,
                'description': offre.description,
                'metier': offre.metier,
                'filiere': offre.filiere,
                'branche': offre.branche,
                'lieu': offre.lieu,
                'typecontrat': offre.typecontrat,
                'salaire': offre.salaire,
                'date_creation': offre.date_creation.strftime('%Y-%m-%d %H:%M:%S') if offre.date_creation else None,
                'nb_candidats': offre.nb_candidats,
            })

        return Response({
            'recruteur': {
                'id': recruteur.id,
                'nomComplet': recruteur.nomComplet,
                'email': recruteur.email,
                'entreprise': recruteur.entreprise,
                'poste': recruteur.poste,
            },
            'offres': offres_data,
            'total_candidats': total_candidats,
        })
    # """
    # Retourne les informations d'un recruteur, ses offres et le nombre de candidats par offre.
    # """
    # def get(self, request, recruteur_id):
    #     try:
    #         recruteur = Recruteur.objects.get(id=recruteur_id)
    #     except Recruteur.DoesNotExist:
    #         return Response({'error': 'Recruteur non trouvé'}, status=status.HTTP_404_NOT_FOUND)

    #     # Récupérer les offres avec le nombre de candidats pour chaque offre
    #     offres = Offre.objects.filter(recruteur=recruteur).annotate(nb_candidats=Count('offre_candidats'))
    #     total_candidats = OffreCandidat.objects.filter(offre__recruteur=recruteur).count()

    #     offres_data = []
    #     for offre in offres:
    #         offres_data.append({
    #             'id': offre.id,
    #             'titre': offre.titre,
    #             'description': offre.description,
    #             'metier': offre.metier,
    #             'filiere': offre.filiere,
    #             'branche': offre.branche,
    #             'lieu': offre.lieu,
    #             'typecontrat': offre.typecontrat,
    #             'salaire': offre.salaire,
    #             'date_creation': offre.date_creation.strftime('%Y-%m-%d %H:%M:%S') if offre.date_creation else None,
    #             'nb_candidats': offre.nb_candidats
    #         })

    #     return Response({
    #         'recruteur': {
    #             'id': recruteur.id,
    #             'nomComplet': recruteur.nomComplet,
    #             'email': recruteur.email,
    #             'entreprise': recruteur.entreprise,
    #             'poste': recruteur.poste,
    #         },
    #         'offres': offres_data,
    #         'total_candidats': total_candidats
    #     })


class api_offres_recruteur(APIView):
    """
    Retourne les détails d'une offre spécifique.
    """
    def get(self, request, offre_id):
        try:
            offre = Offre.objects.get(id=offre_id)
        except Offre.DoesNotExist:
            return Response({'error': 'Offre non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        # Nombre de candidats pour cette offre
        nb_candidats = OffreCandidat.objects.filter(offre=offre).count()

        offre_data = {
            'id': offre.id,
            'titre': offre.titre,
            'description': offre.description,
            'metier': offre.metier,
            'filiere': offre.filiere,
            'branche': offre.branche,
            'lieu': offre.lieu,
            'typecontrat': offre.typecontrat,
            'salaire': offre.salaire,
            'date_creation': offre.date_creation.strftime('%Y-%m-%d %H:%M:%S') if offre.date_creation else None,
            'nb_candidats': nb_candidats
        }

        return Response({'offre': offre_data})

# class api_recruteur(APIView):
#     def get(self, request, recruteur_id):
#         try:
#             recruteur = Recruteur.objects.get(id=recruteur_id)
#         except Recruteur.DoesNotExist:
#             return Response({'error': 'Recruteur non trouvé'}, status=status.HTTP_404_NOT_FOUND)

#         offres = Offre.objects.filter(recruteur=recruteur)
#         offres_data = []
#         for offre in offres:
#             offres_data.append({
#                 'id': offre.id,
#                 'titre': offre.titre,
#                 'description': offre.description,
#                 'metier': offre.metier,
#                 'filiere': offre.filiere,
#                 'branche': offre.branche,
#                 'lieu': offre.lieu,
#                 'typecontrat': offre.typecontrat,
#                 'salaire': offre.salaire,
#                 'date_creation': offre.date_creation.strftime('%Y-%m-%d %H:%M:%S') if offre.date_creation else None,
#             })

#         return Response({
#             'recruteur': {
#                 'id': recruteur.id,
#                 'nomComplet': recruteur.nomComplet,
#                 'email': recruteur.email,
#                 'entreprise': recruteur.entreprise,
#                 'poste': recruteur.poste,
#             },
#             'offres': offres_data
#         })

# class api_offres_recruteur(APIView):
#     def get(self, request, offre_id):
#         try:
#             offre = Offre.objects.get(id=offre_id)
#         except Offre.DoesNotExist:
#             return Response({'error': 'Offre non trouvée'}, status=status.HTTP_404_NOT_FOUND)

#         offre_data = {
#             'id': offre.id,
#             'titre': offre.titre,
#             'description': offre.description,
#             'metier': offre.metier,
#             'filiere': offre.filiere,
#             'branche': offre.branche,
#             'lieu': offre.lieu,
#             'typecontrat': offre.typecontrat,
#             'salaire': offre.salaire,
#             'date_creation': offre.date_creation.strftime('%Y-%m-%d %H:%M:%S') if offre.date_creation else None,
#         }

#         return Response({'offre': offre_data})


class OffreQuestionsView(APIView):
    def post(self, request, offre_id):
        try:
            offre = Offre.objects.get(id=offre_id)
        except Offre.DoesNotExist:
            return Response({'error': 'Offre non trouvée'}, status=status.HTTP_404_NOT_FOUND)
        
        questions_data = request.data.get('questions')
        if not questions_data or not isinstance(questions_data, list):
            return Response({'error': 'Format invalide ou questions manquantes'}, status=status.HTTP_400_BAD_REQUEST)

        # Supprimer les anciennes questions liées à cette offre
        Question.objects.filter(offre=offre).delete()

        created_questions = []
        errors = []

        for index, q_data in enumerate(questions_data):
            serializer = QuestionSerializer(data=q_data)  # ✅ Utiliser le serializer
            if serializer.is_valid():
                question = serializer.save(offre=offre)  # ✅ Passe l'offre ici
                created_questions.append(question)
            else:
                errors.append({'index': index, 'errors': serializer.errors})

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {'message': f'{len(created_questions)} questions enregistrées avec succès'},
            status=status.HTTP_201_CREATED
        )



from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Offre, OffreCandidat

def api_candidats_offre(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)
    offre_candidats = OffreCandidat.objects.filter(offre=offre).select_related('candidat')

    candidats_data = []
    for oc in offre_candidats:
        c = oc.candidat
        candidats_data.append({
            'id': c.id,
            'nomComplet': c.nomComplet,
            'email': c.email,
            'metierRecherche': c.metierRecherche,
            'filiere': c.filiere,
            'branche': c.branche,
            'universite': c.universite,
            'diplome': c.diplome,
            'anneeDiplome': c.anneeDiplome,
            'competences': c.competences,
            'experience': c.experience,
            'matchingScore': c.matchingScore,
            'status': oc.status,   # ✅ on prend le status de l'association OffreCandidat
            'dateCandidature': c.dateCandidature.strftime('%Y-%m-%d %H:%M:%S') if c.dateCandidature else None,
            'date_ajout': oc.date_ajout.strftime('%Y-%m-%d %H:%M:%S'),
        })

    return JsonResponse({
        'offre': {
            'id': offre.id,
            'titre': offre.titre,
            'description': offre.description,
            'metier': offre.metier,
            'filiere': offre.filiere,
            'branche': offre.branche,
            'lieu': offre.lieu,
            'typecontrat': offre.typecontrat,
            'salaire': offre.salaire,
        },
        'candidats': candidats_data,
    })




# 🎯 Génération du lien d’entretien
def generer_lien_entretien(request, offre_id, candidat_id):
    offre = get_object_or_404(Offre, id=offre_id)
    candidat = get_object_or_404(Candidat, id=candidat_id)

    entretien, created = Entretien.objects.get_or_create(
        offre=offre,
        candidat=candidat,
        defaults={'date_limite': timezone.now() + timezone.timedelta(days=7)}
    )

    lien_entretien = request.build_absolute_uri(reverse('vue_entretien', args=[entretien.token]))

    return render(request, 'interviews/lien_entretien.html', {
        'lien': lien_entretien,
        'candidat': candidat,
        'offre': offre,
    })


# 🎯 Vue entretien (affichage des questions)
def vue_entretien(request, token):
    entretien = get_object_or_404(Entretien, token=token)
    candidat = entretien.candidat
    offre = entretien.offre
    questions = offre.questions.all()

    context = {
        'entretien': entretien,
        'candidat': candidat,
        'offre': offre,
        'questions': questions,
    }
    return render(request, 'recruteur/vue_entretien.html', context)


# views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import OffreCandidat

@api_view(['PATCH'])
def update_candidat_status(request, candidat_id, offre_id):
    try:
        offre_candidat = OffreCandidat.objects.get(candidat_id=candidat_id, offre_id=offre_id)
    except OffreCandidat.DoesNotExist:
        return Response({'error': 'Relation Offre-Candidat non trouvée'}, status=status.HTTP_404_NOT_FOUND)

    new_status = request.data.get('status')
    if new_status:
        # Vérification optionnelle si le status est valide
        if new_status not in dict(OffreCandidat.STATUS_CHOICES):
            return Response({'error': 'Status invalide'}, status=status.HTTP_400_BAD_REQUEST)

        offre_candidat.status = new_status
        offre_candidat.save()
        return Response({'message': 'Status mis à jour avec succès'})
    else:
        return Response({'error': 'Status manquant'}, status=status.HTTP_400_BAD_REQUEST)



from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
import json
from .models import Candidat, Offre, OffreCandidat, Entretien
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail



from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Entretien

def interview_api_view(request, token):
    try:
        import uuid
        uuid_token = uuid.UUID(str(token))  # vérifie que le token est un UUID
    except ValueError:
        return JsonResponse({"success": False, "error": "Format du token invalide"}, status=400)

    # Récupère l'entretien
    entretien = get_object_or_404(Entretien, token=uuid_token)

    data = {
        "success": True,
        "token": str(entretien.token),
        "offre": entretien.offre_id,  # ici ton champ existant
    }

    return JsonResponse(data, status=200)



def inviter_candidat(candidat, offre, jours_validite=3):
    """Crée un entretien et envoie le lien par email."""
    date_limite = timezone.now() + timedelta(days=jours_validite)
    entretien = Entretien.objects.create(
        candidat=candidat,
        offre=offre,
        date_limite=date_limite
    )

    lien = f"http://localhost:8000/api/interview/{entretien.token}/"

    send_mail(
        subject="Invitation à un entretien",
        message=(
            f"Bonjour {candidat.nomComplet},\n"
            f"Vous êtes invité(e) à un entretien pour l'offre {offre.titre}.\n"
            f"Voici votre lien : {lien}\n"
            f"⚠️ Ce lien expire le {date_limite.strftime('%d/%m/%Y %H:%M')}."
        ),
        from_email="no-reply@monsite.com",
        recipient_list=[candidat.email],
    )

    return entretien




@csrf_exempt
def send_interview_links(request):
    if request.method != "POST":
        return JsonResponse({"error": "Méthode non autorisée"}, status=405)

    try:
        data = json.loads(request.body)
        offre_id = data.get("offre_id")
        deadline = data.get("deadline", 3)

        if not offre_id:
            return JsonResponse({"error": "offre_id manquant"}, status=400)

        offre = get_object_or_404(Offre, id=offre_id)

        # ✅ Filtrer sur le champ status de OffreCandidat (pas Candidat)
        offre_candidats = OffreCandidat.objects.filter(
            offre=offre,
            status__in=['Entretient', 'EnProcessus']
        )

        links = []
        for oc in offre_candidats:
            entretien = inviter_candidat(oc.candidat, offre, jours_validite=deadline)
            links.append({
                "candidat": oc.candidat.nomComplet,
                "email": oc.candidat.email,
                "link": f"http://localhost:8000/api/interview/{entretien.token}/"
            })

        return JsonResponse({
            "message": f"Liens envoyés pour {len(links)} candidats",
            "links": links,
            "offre": {
                "id": offre.id,
                "titre": offre.titre,
                "description": offre.description
            }
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)




# views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Candidat, OffreCandidat, Entretien , QuestionSelectionnee
from .serializers import CandidatSerializer, OffreCandidatSerializer, EntretienSerializer

# ✅ Endpoint pour récupérer le candidat connecté
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_candidat(request):
    candidat = Candidat.objects.get(email=request.user.email)
    serializer = CandidatSerializer(candidat)
    return Response(serializer.data)

# ✅ Endpoint pour récupérer les candidatures du candidat connecté
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def candidat_applications(request):
    candidat = Candidat.objects.get(email=request.user.email)
    applications = OffreCandidat.objects.filter(candidat=candidat)
    serializer = OffreCandidatSerializer(applications, many=True)
    return Response(serializer.data)

# ✅ Endpoint pour récupérer les entretiens du candidat connecté
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def candidat_interviews(request):
    candidat = Candidat.objects.get(email=request.user.email)
    entretiens = Entretien.objects.filter(candidat=candidat)
    serializer = EntretienSerializer(entretiens, many=True)
    return Response(serializer.data)


def get_candidat(request, candidat_id):
    try:
        candidat = Candidat.objects.get(id=candidat_id)
        data = {
            "id": candidat.id,
            "nomComplet": candidat.nomComplet,
            "email": candidat.email,
            "metierRecherche": candidat.metierRecherche,
            "filiere": candidat.filiere,
            "branche": candidat.branche,
            "universite": candidat.universite,
            "diplome": candidat.diplome,
            "anneeDiplome": candidat.anneeDiplome,
            "competences": candidat.competences,
            "experience": candidat.experience,
            "matchingScore": candidat.matchingScore,
            "dateCandidature": candidat.dateCandidature,
            "applications": list(candidat.offre_candidats.values(
                "offre__id", "offre__titre", "date_ajout"
            )),
            "entretiens": list(candidat.entretiens.values(
                "offre__id", "offre__titre", "token", "date_limite"
            )),
        }
        return JsonResponse(data)
    except Candidat.DoesNotExist:
        return JsonResponse({"error": "Candidat non trouvé"}, status=404)







from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Entretien, Question, QuestionSelectionnee
import random
from django.utils import timezone
from datetime import timedelta
from django.core.files.base import ContentFile
import logging
from django.db import transaction
from .serializers import EntretienSerializer, QuestionSelectionneeSerializer


logger = logging.getLogger(__name__)

# Status constants
INTERVIEW_STATUS = {
    'PENDING': 'EN_ATTENTE',
    'IN_PROGRESS': 'EN_COURS',
    'COMPLETED': 'TERMINE',
    'EXPIRED': 'EXPIRE'
}

# ------------------ Get interview status ------------------
@api_view(['GET'])
def statut_entretien(request, token):
    try:
        entretien = get_object_or_404(
            Entretien.objects.select_related('offre', 'candidat'),
            token=token
        )

        if entretien.questions_selectionnees.exists():
            # Si l'entretien a déjà des questions sélectionnées
            questions = list(
                entretien.questions_selectionnees
                .select_related('question')
                .order_by('ordre')
                .values(
                    'question__id',
                    'question__texte',
                    'question__niveau',
                    'question__duree_limite',
                    'ordre'
                )
            )
        else:
            # Sinon, renvoyer toutes les questions liées à l'offre
            questions = list(
                entretien.offre.questions
                .values('id', 'texte', 'niveau', 'duree_limite')
            )


        return Response({
            "status": "success",
            "data": {
                "statut": entretien.current_statut,
                "statut_display": entretien.get_statut_display(),
                "date_limite": entretien.date_limite,
                "termine": entretien.termine,
                "offre": {
                    "id": entretien.offre.id,
                    "titre": entretien.offre.titre,
                    "description": entretien.offre.description,
                    "metier": entretien.offre.metier,
                    "filiere": entretien.offre.filiere,
                    "branche": entretien.offre.branche,
                    "lieu": entretien.offre.lieu,
                    "typecontrat": entretien.offre.typecontrat,
                    "salaire": entretien.offre.salaire,
                },
                "candidat": {
                    "id": entretien.candidat.id,
                    "nomComplet": entretien.candidat.nomComplet,
                    "email": entretien.candidat.email,
                    "metierRecherche": entretien.candidat.metierRecherche,
                    "filiere": entretien.candidat.filiere,
                    "branche": entretien.candidat.branche,
                    "universite": entretien.candidat.universite,
                    "diplome": entretien.candidat.diplome,
                    "anneeDiplome": entretien.candidat.anneeDiplome,
                    "competences": entretien.candidat.competences,
                    "experience": entretien.candidat.experience,
                    "matchingScore": entretien.candidat.matchingScore,
                },
                "questions": questions,
            }
        })

    except Exception as e:
        logger.error(f"Error in statut_entretien: {str(e)}")
        return Response({
            "status": "error",
            "message": "Failed to get interview status",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




from .services import assigner_questions_pour_entretien

logger = logging.getLogger(__name__)

# ------------------ Start interview ------------------
@api_view(['POST'])
@transaction.atomic
def demarrer_entretien(request, token):
    try:
        entretien = get_object_or_404(Entretien, token=token)

        # Déjà démarré / terminé / expiré ?
        if entretien.statut != "PENDING":
            return Response({
                "status": "error",
                "message": f"L'entretien est déjà {entretien.get_statut_display()}"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Vérifier qu'il existe des questions attachées à l'offre
        total_questions_offre = Question.objects.filter(offre=entretien.offre).count()
        if total_questions_offre == 0:
            return Response({
                "status": "error",
                "message": "Aucune question disponible pour cette offre"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Assigner exactement le nombre voulu par l'offre
        nb_apres = assigner_questions_pour_entretien(entretien, randomize=True)
        if nb_apres == 0:
            return Response({
                "status": "error",
                "message": "Impossible d'assigner des questions pour cet entretien"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Mettre à jour statut et dates
        maintenant = timezone.now()
        entretien.date_debut = maintenant

        # deadline configurable via payload ? sinon défaut 7 jours
        deadline_days = request.data.get('deadline_days')
        try:
            deadline_days = int(deadline_days) if deadline_days is not None else 7
            if deadline_days < 1:
                deadline_days = 7
        except (TypeError, ValueError):
            deadline_days = 7

        entretien.date_limite = maintenant + timedelta(days=deadline_days)

        # Forcer le statut pour éviter current_statut de l'écraser
        entretien.save(force_statut="IN_PROGRESS")

        return Response({
            "status": "success",
            "message": "Entretien démarré avec succès",
            "data": {
                "token": str(entretien.token),
                "statut": entretien.statut,
                "nb_questions": entretien.offre.nombre_questions_entretien,
                "date_debut": entretien.date_debut,
                "date_limite": entretien.date_limite
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        import traceback
        logger.error(f"Erreur détaillée: {str(e)}")
        logger.error(traceback.format_exc())
        return Response({
            "status": "error",
            "message": "Échec du démarrage de l'entretien",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
# # ------------------ Start interview ------------------
# @api_view(['POST'])
# @transaction.atomic
# def demarrer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)

#         if entretien.statut != "PENDING":
#             return Response({
#                 "status": "error",
#                 "message": f"L'entretien est déjà {entretien.get_statut_display()}"
#             }, status=status.HTTP_400_BAD_REQUEST)

#         if not entretien.questions_selectionnees.exists():
#             all_questions = list(Question.objects.filter(offre=entretien.offre))
#             if not all_questions:
#                 return Response({
#                     "status": "error",
#                     "message": "Aucune question disponible pour cet entretien"
#                 }, status=status.HTTP_400_BAD_REQUEST)

#             selected_questions = random.sample(all_questions, min(5, len(all_questions)))
#             for i, question in enumerate(selected_questions, start=1):
#                 QuestionSelectionnee.objects.create(
#                     entretien=entretien,
#                     question=question,
#                     ordre=i,
#                     temps_attribue=60  # ⚠️ Par exemple, 60 secondes par question
#                 )

#         # Mettre à jour statut et dates
#         entretien.statut = "IN_PROGRESS"
#         # entretien.date_debut = timezone.now()
#         entretien.date_limite = timezone.now() + timedelta(days=7)
#         entretien.save(force_statut="IN_PROGRESS")

#         return Response({
#             "status": "success",
#             "message": "Entretien démarré avec succès",
#             "data": {
#                 "statut": entretien.statut,
#                 "date_debut": entretien.date_debut,
#                 "date_limite": entretien.date_limite
#             }
#         })

#     except Exception as e:
#         import traceback
#         logger.error(f"Erreur détaillée: {str(e)}")
#         logger.error(traceback.format_exc())
#         return Response({
#             "status": "error",
#             "message": "Échec du démarrage de l'entretien",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ------------------ Complete interview ------------------
@api_view(['POST'])
@transaction.atomic
def completer_entretien(request, token):
    try:
        entretien = get_object_or_404(Entretien, token=token)

        if entretien.statut == "COMPLETED":
            return Response({"status": "error", "message": "Entretien déjà terminé"}, status=400)

        if 'video' not in request.FILES:
            return Response({"status": "error", "message": "Aucune vidéo fournie"}, status=400)

        video_file = request.FILES['video']
        entretien.video_reponses.save(f"entretien_{entretien.id}.webm", ContentFile(video_file.read()))

        entretien.statut = "COMPLETED"
        entretien.termine = True
        entretien.date_limite = timezone.now()
        entretien.save()

        return Response({"status": "success", "message": "Entretien terminé avec succès"})
    except Exception as e:
        logger.error(f"Error in completer_entretien: {str(e)}")
        return Response({
            "status": "error",
            "message": "Échec de la finalisation de l'entretien",
            "error": str(e)
        }, status=500)


@api_view(['GET'])
def entretiens_termine(request):
    """
    Retourne la liste des entretiens terminés avec vidéos, questions sélectionnées, score et feedback.
    """
    try:
        entretiens = Entretien.objects.filter(termine=True).prefetch_related(
            'questions_selectionnees__question',
        ).select_related('candidat', 'offre')
        
        data = []
        for entretien in entretiens:

            # Gestion de l'URL vidéo
            video_url = None
            if entretien.video_reponses and hasattr(entretien.video_reponses, 'url'):
                try:
                    video_url = request.build_absolute_uri(entretien.video_reponses.url)
                except (ValueError, Exception):
                    video_url = None
            
            # Vérification que le candidat et l'offre existent
            candidat_nom = entretien.candidat.nomComplet if entretien.candidat else "Non spécifié"
            candidat_email = entretien.candidat.email if entretien.candidat else ""
            
            # Récupérer le statut depuis OffreCandidat
            candidat_status = "Inconnu"
            if entretien.candidat and entretien.offre:
                offre_candidat = OffreCandidat.objects.filter(
                    candidat=entretien.candidat,
                    offre=entretien.offre
                ).first()
                if offre_candidat:
                    candidat_status = offre_candidat.status

            data.append({
                'id': entretien.id,
                'token': entretien.token,
                'candidat_nom': candidat_nom,
                'candidat_email': candidat_email,
                'candidat_status': candidat_status,
                'candidat_id': entretien.candidat.id if entretien.candidat else None,
                'offre': {
                    'id': entretien.offre.id if entretien.offre else None,
                    'titre': entretien.offre.titre if entretien.offre else "Offre supprimée",
                    'description': entretien.offre.description if entretien.offre else ""
                },
                'video_reponses': video_url,
                'date_creation': entretien.date_creation,
                'date_limite': entretien.date_limite,
                'statut': entretien.statut,
                'termine': entretien.termine,
                'score': entretien.score,           # <-- Ajouté
                'feedback': entretien.feedback,     # <-- Ajouté
                'questions_selectionnees': QuestionSelectionneeSerializer(
                    entretien.questions_selectionnees.all(), 
                    many=True
                ).data
            })

        return Response(data)
    
    except Exception as e:
        return Response(
            {'error': f'Une erreur est survenue: {str(e)}'}, 
            status=500
        )

# @api_view(['GET'])
# def entretiens_termine(request):
#     """
#     Retourne la liste des entretiens terminés avec vidéos et questions sélectionnées.
#     """
#     try:
#         entretiens = Entretien.objects.filter(termine=True).prefetch_related(
#             'questions_selectionnees__question',
#         ).select_related('candidat', 'offre')
        
#         data = []
#         for entretien in entretiens:

#             # Gestion de l'URL vidéo
#             video_url = None
#             if entretien.video_reponses and hasattr(entretien.video_reponses, 'url'):
#                 try:
#                     video_url = request.build_absolute_uri(entretien.video_reponses.url)
#                 except (ValueError, Exception):
#                     video_url = None
            
#             # Vérification que le candidat et l'offre existent
#             candidat_nom = entretien.candidat.nomComplet if entretien.candidat else "Non spécifié"
#             candidat_email = entretien.candidat.email if entretien.candidat else ""
            
#             # Récupérer le statut depuis OffreCandidat
#             candidat_status = "Inconnu"
#             if entretien.candidat and entretien.offre:
#                 offre_candidat = OffreCandidat.objects.filter(
#                     candidat=entretien.candidat,
#                     offre=entretien.offre
#                 ).first()
#                 if offre_candidat:
#                     candidat_status = offre_candidat.status

#             data.append({
#                 'id': entretien.id,
#                 'token': entretien.token,
#                 'candidat_nom': candidat_nom,
#                 'candidat_email': candidat_email,
#                 'candidat_status': candidat_status,  # <-- status depuis OffreCandidat
#                 'candidat_id': entretien.candidat.id if entretien.candidat else None,
#                 'offre': {
#                     'id': entretien.offre.id if entretien.offre else None,
#                     'titre': entretien.offre.titre if entretien.offre else "Offre supprimée",
#                     'description': entretien.offre.description if entretien.offre else ""
#                 },
#                 'video_reponses': video_url,
#                 'date_creation': entretien.date_creation,
#                 'date_limite': entretien.date_limite,
#                 'statut': entretien.statut,
#                 'termine': entretien.termine,
#                 'questions_selectionnees': QuestionSelectionneeSerializer(
#                     entretien.questions_selectionnees.all(), 
#                     many=True
#                 ).data
#             })

#         return Response(data)
    
#     except Exception as e:
#         return Response(
#             {'error': f'Une erreur est survenue: {str(e)}'}, 
#             status=500
#         )

















# ------------------ Evaluate interview ------------------
@api_view(['POST', 'PATCH'])  # <-- Allow PATCH
def evaluate_entretien(request, pk):
    try:
        entretien = get_object_or_404(Entretien, pk=pk)

        score = request.data.get('score')
        feedback = request.data.get('feedback', '')

        if score is not None:
            try:
                score = float(score)
                if not (0 <= score <= 10):
                    return Response({"error": "Le score doit être entre 0 et 10."}, status=400)
                entretien.score = score
            except ValueError:
                return Response({"error": "Le score doit être un nombre."}, status=400)

        entretien.feedback = feedback
        entretien.save()

        return Response({
            "message": "Entretien évalué avec succès.",
            "entretien": {
                "id": entretien.id,
                "score": entretien.score,
                "feedback": entretien.feedback
            }
        })

    except Exception as e:
        return Response({
            "error": f"Une erreur est survenue: {str(e)}"
        }, status=500)

