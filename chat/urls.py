from django.urls import path
from . import views
from .views import register_user
from .views import chatbot

urlpatterns = [
    path('', views.home, name='home'),
    path('home_reload/', views.home_reload, name='home_reload'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('profile/', views.profile, name='profile'),
    path('contact/', views.contact, name='contact'),
    #path('login/', views.login_register, name='login'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_user, name='register'),
    path('chat/', views.chatbot, name='chatbot_api'),
    #path('voice/', voice_input, name='voice_input'),
]