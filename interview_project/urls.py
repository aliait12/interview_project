from django.contrib import admin
from django.urls import path
from interviews.views import question_form

urlpatterns = [
    path('admin/', admin.site.urls),
    path('recruteur/questions/', question_form, name='question_form'),
]
# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', include('interviews.urls')),  # attention au pluriel 'interviews'
# ]