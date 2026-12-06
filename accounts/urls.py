from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),
    path('requests/', views.my_requests, name='my_requests'),
    path('requests/new/', views.request_create, name='request_create'),
    path('lecturer/requests/', views.review_queue, name='review_queue'),
    path('lecturer/requests/<int:pk>/<str:action>/', views.review_action, name='review_action'),
]