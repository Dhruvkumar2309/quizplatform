from django.conf import settings
from django.db import models

from quizzes.models import Category, Question, QuestionOption


class QuizAttempt(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        COMPLETED = 'completed', 'Completed'
        ABANDONED = 'abandoned', 'Abandoned'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    categories = models.ManyToManyField(Category, related_name='attempts')
    requested_questions = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    score = models.PositiveIntegerField(default=0)
    answered_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=['student', 'status']), models.Index(fields=['status', 'completed_at'])]

    def refresh_score(self):
        answers = self.attempt_questions.filter(answer__isnull=False).values_list('answer__is_correct', flat=True)
        self.answered_questions = len(answers)
        self.correct_answers = sum(answers)
        self.score = self.correct_answers
        self.accuracy = (self.correct_answers / self.answered_questions * 100) if self.answered_questions else 0
        self.save(update_fields=['answered_questions', 'correct_answers', 'score', 'accuracy', 'updated_at'])


class AttemptQuestion(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='attempt_questions')
    question = models.ForeignKey(Question, on_delete=models.PROTECT, related_name='attempt_questions')
    position = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'question'], name='unique_attempt_question'),
            models.UniqueConstraint(fields=['attempt', 'position'], name='unique_attempt_position'),
        ]
        ordering = ['position']


class AttemptAnswer(models.Model):
    attempt_question = models.OneToOneField(AttemptQuestion, on_delete=models.CASCADE, related_name='answer')
    selected_option = models.ForeignKey(QuestionOption, on_delete=models.PROTECT, related_name='attempt_answers')
    is_correct = models.BooleanField()
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=['is_correct', 'answered_at'])]
