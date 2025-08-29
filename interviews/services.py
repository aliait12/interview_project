# interviews/services.py
import random
from django.db import transaction
from .models import QuestionSelectionnee, Question

def assigner_questions_pour_entretien(entretien, *, randomize=True):
    """
    S'assure que l'entretien a exactement le nombre de questions requis
    par l'offre (Offre.nombre_questions_entretien). Complète si besoin.
    """
    with transaction.atomic():
        deja = set(
            QuestionSelectionnee.objects
            .filter(entretien=entretien)
            .values_list('question_id', flat=True)
        )

        nb_voulu = entretien.offre.nombre_questions_entretien
        pool = list(
            Question.objects.filter(offre=entretien.offre).exclude(id__in=deja)
        )

        if not pool and len(deja) == 0:
            # aucune question disponible
            return 0

        k = max(0, nb_voulu - len(deja))
        if k <= 0:
            # déjà assez de questions
            return len(deja)

        if randomize:
            random.shuffle(pool)

        a_prendre = pool[:k]

        # déterminer l'ordre en continuant après les questions existantes
        last_ordre = (
            QuestionSelectionnee.objects
            .filter(entretien=entretien)
            .order_by('-ordre')
            .values_list('ordre', flat=True)
            .first()
        ) or 0

        to_create = []
        for i, q in enumerate(a_prendre, start=1):
            to_create.append(QuestionSelectionnee(
                entretien=entretien,
                question=q,
                ordre=last_ordre + i,
                # on utilise la durée propre à la question
                temps_attribue=q.duree_limite
            ))
        QuestionSelectionnee.objects.bulk_create(to_create)

        return len(deja) + len(to_create)
