from django.urls import path
from . import views

app_name = 'newsletter'

urlpatterns = [
    path('subscribe/', views.SubscribeView.as_view(), name='subscribe'),
    path('verify/<uuid:token>/', views.VerifyEmailView.as_view(), name='verify_email'),
]
