from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),               # Home page
    path('dashboard/', views.dashboard, name='dashboard'),  # Dashboard page
    path('results/', views.results, name='results'),        # Forecast results
    path('forecast/', views.results, name='forecast'),
    path('live/', views.live, name='live'),                # Live forex data
    path('historical/', views.historical_chart, name='historical_chart'),  # Historical chart
    path('data/', views.live, name='forex_data'),         # Alias for live data API
]
