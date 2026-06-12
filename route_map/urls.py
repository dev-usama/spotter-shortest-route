from django.contrib import admin
from django.urls import path
from routing.views import FuelRouteCalculatorView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/route/', FuelRouteCalculatorView.as_view(), name='fuel-route-calculator'),
]