from django.urls import path
from routing.views import FuelRouteCalculatorView

urlpatterns = [
    path('calculate-route/', FuelRouteCalculatorView.as_view(), name='calculate_route'),
]