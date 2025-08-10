from django.urls import path
from . import views

urlpatterns = [
    path('recruteur/questions/', views.question_form, name='question_form'),  # ta route existante
    path('recruteur/offre/<str:offre_id>/candidats/', views.liste_candidats_offre, name='liste_candidats_offre'),
    path('recruteur/offre/<str:offre_id>/candidat/<str:candidat_id>/generer-lien/', views.generer_lien_entretien, name='generer_lien_entretien'),
        path('entretien/<uuid:token>/', views.vue_entretien, name='vue_entretien'),

]
