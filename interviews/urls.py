urlpatterns = [
    path('api/offres/', views.api_offres, name='api_offres'),
    path('api/offres/<str:offre_id>/questions/', views.api_questions_by_offre, name='api_questions_by_offre'),
]