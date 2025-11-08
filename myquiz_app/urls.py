from django.urls import path
from . import views

app_name = 'myquiz_app'

urlpatterns = [
    path('home', views.home, name='home'),
    path('quiz_list/', views.quiz_list, name='quiz_list'),
    path('events/<int:pk>/attempt/', views.events_list, name='events_list'),
    path('quizess/<int:submission_id>/', views.quiz_attempt, name='quiz_attempt'),
    path('result/', views.result_view, name='result_view'),
]
