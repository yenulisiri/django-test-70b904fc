from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculatorAPIView.as_view(), name='calculate'),
    path('history/', views.CalculationHistoryAPIView.as_view(), name='calculation-history'),
]