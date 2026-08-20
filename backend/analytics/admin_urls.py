from django.urls import path

from .views import (
    AdminCategoryPerformanceView,
    AdminDashboardView,
    AdminStudentDetailView,
    AdminStudentPerformanceView,
    AdminAttemptsView,
)

urlpatterns = [
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('students/', AdminStudentPerformanceView.as_view(), name='admin-students'),
    path('students/<int:pk>/', AdminStudentDetailView.as_view(), name='admin-student-detail'),
    path('categories/', AdminCategoryPerformanceView.as_view(), name='admin-category-performance'),
    path('attempts/', AdminAttemptsView.as_view(), name='admin-attempts'),
]
