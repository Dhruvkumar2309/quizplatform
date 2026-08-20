import random

from django.db import transaction
from django.utils import timezone

from quizzes.models import Question

from .models import AttemptQuestion, QuizAttempt


ALLOWED_QUESTION_COUNTS = (10, 20, 30)


def select_questions(student, categories, requested_count):
    if requested_count not in ALLOWED_QUESTION_COUNTS:
        raise ValueError('Question count must be 10, 20, or 30.')
    eligible = list(Question.objects.filter(category__in=categories, is_active=True).distinct())
    if len(eligible) < requested_count:
        raise ValueError(f'Only {len(eligible)} active questions are available for the selected categories.')
    incorrect_ids = set(
        Question.objects.filter(
            attempt_questions__attempt__student=student,
            attempt_questions__answer__is_correct=False,
        ).values_list('id', flat=True).distinct()
    )
    weighted = [(question, 3 if question.id in incorrect_ids else 1) for question in eligible]
    selected = []
    while weighted and len(selected) < requested_count:
        questions, weights = zip(*weighted)
        picked = random.choices(questions, weights=weights, k=1)[0]
        selected.append(picked)
        weighted = [(question, weight) for question, weight in weighted if question.id != picked.id]
    return selected


@transaction.atomic
def create_attempt(student, category_ids, requested_count):
    from quizzes.models import Category

    categories = list(Category.objects.filter(id__in=category_ids, is_active=True))
    if not categories or len(categories) != len(set(category_ids)):
        raise ValueError('One or more selected categories are invalid.')
    questions = select_questions(student, categories, requested_count)
    attempt = QuizAttempt.objects.create(student=student, requested_questions=requested_count)
    attempt.categories.set(categories)
    AttemptQuestion.objects.bulk_create([
        AttemptQuestion(attempt=attempt, question=question, position=position)
        for position, question in enumerate(questions, start=1)
    ])
    return attempt


def abandon_attempt(attempt):
    if attempt.status == QuizAttempt.Status.ACTIVE:
        attempt.status = QuizAttempt.Status.ABANDONED
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=['status', 'completed_at', 'updated_at'])
