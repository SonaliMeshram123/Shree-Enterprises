from django.urls import path
from . import views
from .api import chatbot_api
from .api1 import chatbot_api1

urlpatterns = [
    path('', views.index, name='index'),
    path('index/', views.index, name='index'),
    path('training/', views.training, name='training'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Chatbot API
    path('api/chat/', chatbot_api, name='chatbot_api'),

    # Second Chatbot API
    path('api/chat1/', chatbot_api1, name='chatbot_api1'),
]
