from django.urls import path

from .views import AbandonAttemptView, AnswerView, CompleteAttemptView, StartQuizView, AttemptDetailView

urlpatterns = [
    path('start/', StartQuizView.as_view(), name='quiz-start'),
    path('attempts/<int:pk>/', AttemptDetailView.as_view(), name='attempt-detail'),
    path('attempts/<int:pk>/answer/<int:question_id>/', AnswerView.as_view(), name='answer-submit'),
    path('attempts/<int:pk>/complete/', CompleteAttemptView.as_view(), name='attempt-complete'),
    path('attempts/<int:pk>/abandon/', AbandonAttemptView.as_view(), name='attempt-abandon'),
]
