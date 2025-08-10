from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from .models import Offre, Question, Candidat, Entretien


# 🎯 Gestion des questions par offre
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
        action = request.POST.get('action')

        if action == 'add':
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

        elif action == 'delete':
            question_id = request.POST.get('question_id')
            offre_id = request.POST.get('offre')

            if question_id:
                try:
                    question = Question.objects.get(id=question_id)
                    question.delete()
                    return redirect(reverse('question_form') + f'?offre={offre_id}')
                except Question.DoesNotExist:
                    pass

    context = {
        'offres': offres,
        'selected_offre_code': selected_offre_code,
        'questions': questions,
    }
    return render(request, 'recruteur/question_form.html', context)


# 🎯 Liste des candidats liés à une offre via leurs entretiens
def liste_candidats_offre(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)
    candidats = Candidat.objects.filter(entretiens__offre=offre).distinct()

    return render(request, 'interviews/liste_candidats.html', {
        'offre': offre,
        'candidats': candidats,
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
