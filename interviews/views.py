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
            'status': c.status,
            'dateCandidature': c.dateCandidature.strftime('%Y-%m-%d %H:%M:%S'),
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




@api_view(['PATCH'])
def update_candidat_status(request, candidat_id):
    try:
        candidat = Candidat.objects.get(pk=candidat_id)
    except Candidat.DoesNotExist:
        return Response({'error': 'Candidat non trouvé'}, status=status.HTTP_404_NOT_FOUND)

    new_status = request.data.get('status')
    if new_status:
        candidat.status = new_status
        candidat.save()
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

        # Sélectionner tous les candidats de cette offre avec status "Entretient" ou "EnProcessus"
        offre_candidats = OffreCandidat.objects.filter(
            offre=offre,
            candidat__status__in=['Entretient', 'EnProcessus']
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
            "status": candidat.status,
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
    

# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from django.shortcuts import get_object_or_404
# from .models import Entretien, Question, QuestionSelectionnee
# import random
# from django.utils import timezone
# from datetime import timedelta
# from django.core.files.base import ContentFile
# import logging
# from django.db import transaction

# logger = logging.getLogger(__name__)

# @api_view(['GET'])
# def statut_entretien(request, token):
#     """
#     Endpoint to get interview status and details
#     """
#     try:
#         # Get interview with related offer and candidate
#         entretien = get_object_or_404(
#             Entretien.objects.select_related('offre', 'candidat'),
#             token=token
#         )

#         # Get questions in proper order
#         questions_query = (
#             entretien.questions_selectionnees
#             .select_related('question')
#             .order_by('ordre')
#             if entretien.questions_selectionnees.exists()
#             else entretien.offre.questions.all()
#         )

#         # Prepare questions data
#         questions = []
#         for q in questions_query:
#             question_data = {
#                 "id": q.question.id if hasattr(q, 'question') else q.id,
#                 "texte": q.question.texte if hasattr(q, 'question') else q.texte,
#                 "niveau": q.question.niveau if hasattr(q, 'question') else q.niveau,
#                 "duree_limite": q.question.duree_limite if hasattr(q, 'question') else q.duree_limite,
#             }
#             if hasattr(q, 'ordre'):
#                 question_data["ordre"] = q.ordre
#             questions.append(question_data)

#         # Prepare response data
#         response_data = {
#             "status": "success",
#             "data": {
#                 "token": str(entretien.token),
#                 "statut": entretien.termine,
#                 "date_limite": entretien.date_limite,
#                 "termine": entretien.termine,
#                 "offre": {
#                     "id": entretien.offre.id,
#                     "titre": entretien.offre.titre,
#                     "description": entretien.offre.description,
#                     "metier": entretien.offre.metier,
#                     "filiere": entretien.offre.filiere,
#                     "branche": entretien.offre.branche,
#                     "lieu": entretien.offre.lieu,
#                     "typecontrat": entretien.offre.typecontrat,
#                     "salaire": entretien.offre.salaire,
#                 },
#                 "candidat": {
#                     "id": entretien.candidat.id,
#                     "nomComplet": entretien.candidat.nomComplet,
#                     "email": entretien.candidat.email,
#                     "metierRecherche": entretien.candidat.metierRecherche,
#                     "filiere": entretien.candidat.filiere,
#                     "branche": entretien.candidat.branche,
#                     "universite": entretien.candidat.universite,
#                     "diplome": entretien.candidat.diplome,
#                     "anneeDiplome": entretien.candidat.anneeDiplome,
#                     "competences": entretien.candidat.competences,
#                     "experience": entretien.candidat.experience,
#                     "matchingScore": entretien.candidat.matchingScore,
#                     "status": entretien.candidat.status,
#                 },
#                 "questions": questions,
#             }
#         }

#         return Response(response_data)

#     except Exception as e:
#         logger.error(f"Error in statut_entretien: {str(e)}", exc_info=True)
#         return Response({
#             "status": "error",
#             "message": "Failed to get interview status",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# @api_view(['POST'])
# @transaction.atomic
# def demarrer_entretien(request, token):
#     """
#     Endpoint to start an interview and select random questions
#     """
#     try:
#         # Validate request
#         if not request.method == 'POST':
#             return Response({
#                 "status": "error",
#                 "message": "Method not allowed"
#             }, status=status.HTTP_405_METHOD_NOT_ALLOWED)

#         # Get interview
#         entretien = get_object_or_404(Entretien, token=token)
        
#         # Check if already started
#         if entretien.statut == 'EN_COURS':
#             return Response({
#                 "status": "error",
#                 "message": "Interview already started"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         # Select random questions if not already selected
#         if not entretien.questions_selectionnees.exists():
#             all_questions = list(Question.objects.filter(offre=entretien.offre))
            
#             if not all_questions:
#                 return Response({
#                     "status": "error",
#                     "message": "No questions available for this offer"
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             # Select 5 random questions (or less if not enough)
#             selected_questions = random.sample(
#                 all_questions, 
#                 min(5, len(all_questions)))
            
#             # Create selected questions in order
#             for i, question in enumerate(selected_questions, 1):
#                 QuestionSelectionnee.objects.create(
#                     entretien=entretien,
#                     question=question,
#                     ordre=i
#                 )
        
#         # Update interview status
#         entretien.statut = 'EN_COURS'
#         entretien.date_limite = timezone.now() + timedelta(days=7)
#         entretien.save()
        
#         return Response({
#             "status": "success",
#             "message": "Interview started successfully",
#             "data": {
#                 "date_limite": entretien.date_limite,
#                 "statut": entretien.statut
#             }
#         })

#     except Exception as e:
#         logger.error(f"Error in demarrer_entretien: {str(e)}", exc_info=True)
#         return Response({
#             "status": "error",
#             "message": "Failed to start interview",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# @api_view(['POST'])
# @transaction.atomic
# def completer_entretien(request, token):
#     """
#     Endpoint to complete an interview and upload video
#     """
#     try:
#         # Validate request
#         if not request.method == 'POST':
#             return Response({
#                 "status": "error",
#                 "message": "Method not allowed"
#             }, status=status.HTTP_405_METHOD_NOT_ALLOWED)

#         # Get interview
#         entretien = get_object_or_404(Entretien, token=token)
        
#         # Check if already completed
#         if entretien.termine:
#             return Response({
#                 "status": "error",
#                 "message": "Interview already completed"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         # Validate video file
#         if 'video' not in request.FILES:
#             return Response({
#                 "status": "error",
#                 "message": "No video file provided"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         video_file = request.FILES['video']
        
#         # Validate file size (500MB max)
#         if video_file.size > 500 * 1024 * 1024:
#             return Response({
#                 "status": "error",
#                 "message": "Video file too large (max 500MB)"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         # Save video file
#         try:
#             entretien.video_reponses.save(
#                 f"entretien_{entretien.id}.webm",
#                 ContentFile(video_file.read())
#             )
#         except Exception as e:
#             logger.error(f"Failed to save video: {str(e)}")
#             raise
        
#         # Update interview status
#         entretien.termine = True
#         entretien.statut = 'TERMINE'
#         entretien.save()
        
#         # Update candidate status
#         entretien.candidat.status = 'EntretienPasse'
#         entretien.candidat.save()
        
#         return Response({
#             "status": "success",
#             "message": "Interview completed successfully"
#         })

#     except Exception as e:
#         logger.error(f"Error in completer_entretien: {str(e)}", exc_info=True)
#         return Response({
#             "status": "error",
#             "message": "Failed to complete interview",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

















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
                    "status": entretien.candidat.status,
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


# ------------------ Start interview ------------------
@api_view(['POST'])
@transaction.atomic
def demarrer_entretien(request, token):
    try:
        # # Récupérer l'entretien
        # entretien = get_object_or_404(Entretien, token=token)

        # # Vérifier que l'entretien est bien en attente
        # if entretien.statut != "PENDING":
        #     return Response({
        #         "status": "error",
        #         "message": f"L'entretien est déjà {entretien.get_statut_display()}"
        #     }, status=status.HTTP_400_BAD_REQUEST)

        # # Vérifier s'il y a déjà des questions sélectionnées
        # if not entretien.questions_selectionnees.exists():
        #     # all_questions = list(Question.objects.filter(offre=entretien.offre))
        #     # if not all_questions:
        #     #     return Response({
        #     #         "status": "error",
        #     #         "message": "Aucune question disponible pour cet entretien"
        #     #     }, status=status.HTTP_400_BAD_REQUEST)
        #     all_questions = list(Question.objects.filter(offre=entretien.offre))
        #     if not all_questions:
        #         return Response({
        #             "status": "error",
        #             "message": "Aucune question disponible pour cet entretien"
        #         }, status=status.HTTP_400_BAD_REQUEST)

        #     # Sélection aléatoire de 5 questions maximum
        #     selected_questions = random.sample(all_questions, min(5, len(all_questions)))
        #     for i, question in enumerate(selected_questions, start=1):
        #         QuestionSelectionnee.objects.create(
        #             entretien=entretien,
        #             question=question,
        #             ordre=i
        #         )

        # # Mettre à jour le statut et les dates
        # # entretien.statut = "IN_PROGRESS"
        # # entretien.date_debut = timezone.now()
        # # entretien.date_limite = timezone.now() + timedelta(days=7)
        # # entretien.save()
        # entretien.statut = "IN_PROGRESS"
        # entretien.date_limite = timezone.now() + timedelta(days=7)
        # entretien.save(force_statut="IN_PROGRESS")
        entretien = get_object_or_404(Entretien, token=token)

        if entretien.statut != "PENDING":
            return Response({
                "status": "error",
                "message": f"L'entretien est déjà {entretien.get_statut_display()}"
            }, status=status.HTTP_400_BAD_REQUEST)

        if not entretien.questions_selectionnees.exists():
            all_questions = list(Question.objects.filter(offre=entretien.offre))
            if not all_questions:
                return Response({
                    "status": "error",
                    "message": "Aucune question disponible pour cet entretien"
                }, status=status.HTTP_400_BAD_REQUEST)

            selected_questions = random.sample(all_questions, min(5, len(all_questions)))
            for i, question in enumerate(selected_questions, start=1):
                QuestionSelectionnee.objects.create(
                    entretien=entretien,
                    question=question,
                    ordre=i,
                    temps_attribue=60  # ⚠️ Par exemple, 60 secondes par question
                )

        # Mettre à jour statut et dates
        entretien.statut = "IN_PROGRESS"
        # entretien.date_debut = timezone.now()
        entretien.date_limite = timezone.now() + timedelta(days=7)
        entretien.save(force_statut="IN_PROGRESS")

        return Response({
            "status": "success",
            "message": "Entretien démarré avec succès",
            "data": {
                "statut": entretien.statut,
                "date_debut": entretien.date_debut,
                "date_limite": entretien.date_limite
            }
        })

    except Exception as e:
        import traceback
        logger.error(f"Erreur détaillée: {str(e)}")
        logger.error(traceback.format_exc())
        return Response({
            "status": "error",
            "message": "Échec du démarrage de l'entretien",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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
    Retourne la liste des entretiens terminés avec vidéos et questions sélectionnées.
    """
    try:
        entretiens = Entretien.objects.filter(termine=True).prefetch_related(
            'questions_selectionnees__question',
        ).select_related('candidat', 'offre')
        
        data = []
        for entretien in entretiens:

            # Gestion de l'URL vidéo
            # Ex : http://localhost:8000/media/entretiens/entretien_1.webm
            video_url = None
            if entretien.video_reponses and hasattr(entretien.video_reponses, 'url'):
                try:
                    video_url = request.build_absolute_uri(entretien.video_reponses.url)
                except (ValueError, Exception):
                    video_url = None
            
            # Vérification que le candidat et l'offre existent
            candidat_nom = entretien.candidat.nomComplet if entretien.candidat else "Non spécifié"
            candidat_email = entretien.candidat.email if entretien.candidat else ""
            
            data.append({
                'id': entretien.id,
                'token': entretien.token,
                'candidat_nom': candidat_nom,
                'candidat_email': candidat_email,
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









# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from django.shortcuts import get_object_or_404
# from .models import Entretien, Question, QuestionSelectionnee
# import random
# from django.utils import timezone
# from datetime import timedelta
# from django.core.files.base import ContentFile
# import logging
# from django.db import transaction

# logger = logging.getLogger(__name__)

# # Status constants
# INTERVIEW_STATUS = {
#     'PENDING': 'EN_ATTENTE',
#     'IN_PROGRESS': 'EN_COURS',
#     'COMPLETED': 'TERMINE',
#     'EXPIRED': 'EXPIRE'
# }

# @api_view(['GET'])
# def statut_entretien(request, token):
#     try:
#         entretien = get_object_or_404(
#             Entretien.objects.select_related('offre', 'candidat'),
#             token=token
#         )
        

#         questions = list(
#             entretien.questions_selectionnees.select_related('question')
#             .order_by('ordre')
#             .values('question__id', 'question__texte', 'question__niveau', 'question__duree_limite', 'ordre')
#             if entretien.questions_selectionnees.exists()
#             else entretien.offre.questions.values('id', 'texte', 'niveau', 'duree_limite')
#         )

#         return Response({
#             "status": "success",
#             "data": {
#                 "statut": entretien.current_statut,
#                 "statut_display": entretien.get_statut_display(),
#                 "date_limite": entretien.date_limite,
#                 "termine": entretien.termine,
#                 "offre": {
#                     "id": entretien.offre.id,
#                     "titre": entretien.offre.titre,
#                     "description": entretien.offre.description,
#                     "metier": entretien.offre.metier,
#                     "filiere": entretien.offre.filiere,
#                     "branche": entretien.offre.branche,
#                     "lieu": entretien.offre.lieu,
#                     "typecontrat": entretien.offre.typecontrat,
#                     "salaire": entretien.offre.salaire,
#                 },
#                 "candidat": {
#                     "id": entretien.candidat.id,
#                     "nomComplet": entretien.candidat.nomComplet,
#                     "email": entretien.candidat.email,
#                     "metierRecherche": entretien.candidat.metierRecherche,
#                     "filiere": entretien.candidat.filiere,
#                     "branche": entretien.candidat.branche,
#                     "universite": entretien.candidat.universite,
#                     "diplome": entretien.candidat.diplome,
#                     "anneeDiplome": entretien.candidat.anneeDiplome,
#                     "competences": entretien.candidat.competences,
#                     "experience": entretien.candidat.experience,
#                     "matchingScore": entretien.candidat.matchingScore,
#                     "status": entretien.candidat.status,
#                 },
#                 "questions": questions,
#             }
#         })

#     except Exception as e:
#         logger.error(f"Error in statut_entretien: {str(e)}")
#         return Response({
#             "status": "error",
#             "message": "Failed to get interview status",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# @api_view(['POST'])
# @transaction.atomic
# def demarrer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)
        
#         if entretien.current_statut != INTERVIEW_STATUS['PENDING']:
#             return Response({
#                 "status": "error",
#                 "message": f"Interview is already {entretien.get_statut_display()}"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         if not entretien.questions_selectionnees.exists():
#             all_questions = list(Question.objects.filter(offre=entretien.offre))
#             if not all_questions:
#                 return Response({
#                     "status": "error",
#                     "message": "No questions available"
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             selected_questions = random.sample(all_questions, min(5, len(all_questions)))
#             for i, question in enumerate(selected_questions, 1):
#                 QuestionSelectionnee.objects.create(
#                     entretien=entretien,
#                     question=question,
#                     ordre=i
#                 )
        
#         entretien.statut = INTERVIEW_STATUS['IN_PROGRESS']
#         entretien.date_limite = timezone.now() + timedelta(days=7)
#         entretien.save()
        
#         return Response({
#             "status": "success",
#             "message": "Interview started successfully",
#             "data": {
#                 "statut": entretien.current_statut,
#                 "date_limite": entretien.date_limite
#             }
#         })

#     except Exception as e:
#         logger.error(f"Error in demarrer_entretien: {str(e)}")
#         return Response({
#             "status": "error",
#             "message": "Failed to start interview",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# @api_view(['POST'])
# @transaction.atomic
# def completer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)
        
#         if entretien.termine:
#             return Response({
#                 "status": "error",
#                 "message": "Interview already completed"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         if 'video' not in request.FILES:
#             return Response({
#                 "status": "error",
#                 "message": "No video provided"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         video_file = request.FILES['video']
#         if video_file.size > 500 * 1024 * 1024:  # 500MB limit
#             return Response({
#                 "status": "error",
#                 "message": "Video too large (max 500MB)"
#             }, status=status.HTTP_400_BAD_REQUEST)
        
#         entretien.video_reponses.save(
#             f"entretien_{entretien.id}.webm",
#             ContentFile(video_file.read())
#         )
        
#         entretien.statut = INTERVIEW_STATUS['COMPLETED']
#         entretien.termine = True
#         entretien.save()
        
#         return Response({
#             "status": "success",
#             "message": "Interview completed successfully"
#         })

#     except Exception as e:
#         logger.error(f"Error in completer_entretien: {str(e)}")
#         return Response({
#             "status": "error",
#             "message": "Failed to complete interview",
#             "error": str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# # views.py
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Entretien
# import logging

# logger = logging.getLogger(__name__)

# @api_view(['GET'])
# def statut_entretien(request, token):
#     try:
#         entretien = (
#             Entretien.objects
#             .select_related('offre', 'candidat')
#             .get(token=token)
#         )

#         # Récupération des questions liées à l'offre avec les bons champs
#         questions = list(
#             entretien.offre.questions.values("id", "texte", "niveau", "duree_limite")
#         )

#         data = {
#             "token": str(entretien.token),
#             "statut": entretien.statut,
#             "date_limite": entretien.date_limite,
#             "termine": entretien.termine,

#             "offre": {
#                 "id": entretien.offre.id,
#                 "titre": entretien.offre.titre,
#                 "description": entretien.offre.description,
#                 "metier": entretien.offre.metier,
#                 "filiere": entretien.offre.filiere,
#                 "branche": entretien.offre.branche,
#                 "lieu": entretien.offre.lieu,
#                 "typecontrat": entretien.offre.typecontrat,
#                 "salaire": entretien.offre.salaire,
#             },

#             "candidat": {
#                 "id": entretien.candidat.id,
#                 "nomComplet": entretien.candidat.nomComplet,
#                 "email": entretien.candidat.email,
#                 "metierRecherche": entretien.candidat.metierRecherche,
#                 "filiere": entretien.candidat.filiere,
#                 "branche": entretien.candidat.branche,
#                 "universite": entretien.candidat.universite,
#                 "diplome": entretien.candidat.diplome,
#                 "anneeDiplome": entretien.candidat.anneeDiplome,
#                 "competences": entretien.candidat.competences,
#                 "experience": entretien.candidat.experience,
#                 "matchingScore": entretien.candidat.matchingScore,
#                 "status": entretien.candidat.status,
#             },

#             "questions": questions,
#         }

#         return Response(data)

#     except Entretien.DoesNotExist:
#         return Response(
#             {"error": "Entretien introuvable"},
#             status=status.HTTP_404_NOT_FOUND
#         )
#     except Exception as e:
#         return Response(
#             {"error": f"Erreur interne du serveur: {str(e)}"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

# import random
# from django.utils import timezone
# from datetime import timedelta
# from django.core.files.base import ContentFile
# from django.core.files.storage import FileSystemStorage
# from rest_framework.decorators import api_view
# from .models import Question, QuestionSelectionnee

# @api_view(['POST'])
# def demarrer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)
        
#         # Only select questions if not already selected
#         if not entretien.questions_selectionnees.exists():
#             # Get all questions for this offer
#             all_questions = list(Question.objects.filter(offre=entretien.offre))
            
#             # Select 5 random questions
#             selected_questions = random.sample(
#                                 all_questions, 
#                 min(5, len(all_questions)))
            
#             # Save selected questions with their order
#             for i, question in enumerate(selected_questions, 1):
#                 QuestionSelectionnee.objects.create(
#                     entretien=entretien,
#                     question=question,
#                     ordre=i
#                 )
        
#         # Update interview status and set deadline (e.g., 7 days from now)
#         entretien.statut = 'EN_COURS'
#         entretien.date_limite = timezone.now() + timedelta(days=7)
#         entretien.save()
        
#         return Response({"success": "Entretien démarré avec succès"})
    
#     except Exception as e:
#         return Response(
#             {"error": f"Erreur interne du serveur: {str(e)}"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

# @api_view(['POST'])
# def completer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)
        
#         # Save the video file
#         video_file = request.FILES.get('video')
#         if video_file:
#             entretien.video_reponses.save(
#                 f"entretien_{entretien.id}.webm",
#                 ContentFile(video_file.read())
#             )
        
#         # Mark interview as completed
#         entretien.termine = True
#         entretien.statut = 'TERMINE'
#         entretien.save()
        
#         # Update candidate status
#         candidat = entretien.candidat
#         candidat.status = 'EntretienPasse'
#         candidat.save()
        
#         return Response({"success": "Entretien terminé avec succès"})
    
#     except Exception as e:
#         return Response(
#             {"error": f"Erreur interne du serveur: {str(e)}"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )



# @api_view(['POST'])
# def marquer_termine(request, token):
#     try:
#         token_uuid = uuid.UUID(token)
#     except ValueError:
#         return Response(
#             {"erreur": "Token invalide"},
#             status=status.HTTP_400_BAD_REQUEST
#         )

#     try:
#         entretien = Entretien.objects.get(token=token_uuid)
#         entretien.termine = True
#         entretien.save()
#         return Response({"statut": "success"})
#     except Entretien.DoesNotExist:
#         return Response(
#             {"erreur": "Entretien introuvable"},
#             status=status.HTTP_404_NOT_FOUND
#         )
    

# @api_view(['POST'])
# def completer_entretien(request, token):
#     try:
#         entretien = get_object_or_404(Entretien, token=token)
        
#         # Save the video file
#         video_file = request.FILES.get('video')
#         if video_file:
#             # Save to your preferred storage (S3, local, etc.)
#             # Example for local storage:
#             fs = FileSystemStorage()
#             filename = fs.save(f'interviews/{token}.webm', video_file)
#             entretien.video_reponses = fs.url(filename)
        
#         # Mark interview as completed
#         entretien.statut = 'TERMINE'
#         entretien.termine = True
#         entretien.save()
        
#         return Response({"success": "Entretien terminé avec succès"})
    
#     except Exception as e:
#         return Response(
#             {"error": f"Erreur interne du serveur: {str(e)}"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )