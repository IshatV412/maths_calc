from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/start-quiz/', views.start_quiz, name='start_quiz'),
    path('api/submit-answer/', views.submit_answer, name='submit_answer'),
]
