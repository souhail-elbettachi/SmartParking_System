from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('history/', views.history, name='history'),
    path('check-in/', views.check_in, name='check_in'),
    path('checkout/<int:session_id>/', views.checkout_vehicle, name='checkout_vehicle'),
]
