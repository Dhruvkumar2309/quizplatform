from django.urls import path

from .views import CategoryListCreateView, CategoryDetailView, QuestionListCreateView, QuestionDetailView, ImportQuestionsView

urlpatterns = [
    path('', CategoryListCreateView.as_view(), name='category-list'),
    path('<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    path('questions/', QuestionListCreateView.as_view(), name='question-list'),
    path('questions/<int:pk>/', QuestionDetailView.as_view(), name='question-detail'),
    path('questions/import/', ImportQuestionsView.as_view(), name='question-import'),
]
