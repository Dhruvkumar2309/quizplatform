from django.contrib import admin

from .models import AttemptAnswer, AttemptQuestion, QuizAttempt


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'status', 'score', 'accuracy', 'started_at', 'completed_at')
    list_filter = ('status', 'categories')
    search_fields = ('student__email', 'student__enrollment_id')


@admin.register(AttemptQuestion)
class AttemptQuestionAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'position')
    search_fields = ('attempt__student__email', 'question__text')


@admin.register(AttemptAnswer)
class AttemptAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt_question', 'selected_option', 'is_correct', 'answered_at')
    list_filter = ('is_correct',)
