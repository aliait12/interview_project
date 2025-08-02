from django.shortcuts import render, redirect
from django.urls import reverse
from .models import Offre, Question

def question_form(request):
    offres = Offre.objects.all()
    selected_offre_code = request.GET.get('offre') or request.POST.get('offre')
    questions = []

    if selected_offre_code:
        try:
            offre = Offre.objects.get(id=selected_offre_code)
            questions = Question.objects.filter(offre=offre)
        except Offre.DoesNotExist:
            selected_offre_code = None

    if request.method == 'POST':
        texte = request.POST.get('texte')
        offre_id = request.POST.get('offre')

        if texte and offre_id:
            try:
                offre = Offre.objects.get(id=offre_id)
                duree_sec = 60  # durée par défaut
                Question.objects.create(texte=texte, duree_limite=duree_sec, offre=offre)
                return redirect(reverse('question_form') + f'?offre={offre_id}')
            except Offre.DoesNotExist:
                pass

    context = {
        'offres': offres,
        'selected_offre_code': selected_offre_code,
        'questions': questions,
    }
    return render(request, 'recruteur/question_form.html', context)

# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from .models import Offre, Question
# from .serializers import OffreSerializer, QuestionSerializer

# @api_view(['GET'])
# def api_offres(request):
#     offres = Offre.objects.all()
#     serializer = OffreSerializer(offres, many=True)
#     return Response(serializer.data)

# @api_view(['GET'])
# def api_questions_by_offre(request, offre_id):
#     try:
#         offre = Offre.objects.get(id=offre_id)
#         questions = Question.objects.filter(offre=offre)
#         serializer = QuestionSerializer(questions, many=True)
#         return Response(serializer.data)
#     except Offre.DoesNotExist:
#         return Response({'error': 'Offre not found'}, status=404)
