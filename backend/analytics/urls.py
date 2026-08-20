from django.urls import path

from .views import CategoryPerformanceView, LeaderboardView, MyStatisticsView

urlpatterns = [
    path('', LeaderboardView.as_view(), name='leaderboard'),
    path('me/', MyStatisticsView.as_view(), name='my-statistics'),
    path('categories/', CategoryPerformanceView.as_view(), name='category-performance'),
]
