from django.db import transaction
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsStudent
from quizzes.models import QuestionOption
from quizzes.serializers import FeedbackOptionSerializer

from .models import AttemptAnswer, QuizAttempt
from .serializers import AnswerSubmissionSerializer, AttemptSerializer
from .services import abandon_attempt, create_attempt


class StartQuizView(APIView):
    permission_classes = [IsStudent]

    def post(self, request):
        category_ids = request.data.get('category_ids', [])
        requested_count = request.data.get('question_count')
        if not isinstance(category_ids, list) or not category_ids:
            return Response({'detail': 'category_ids must be a non-empty list.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            attempt = create_attempt(request.user, category_ids, int(requested_count))
        except (TypeError, ValueError) as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(AttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class OwnedAttemptMixin:
    permission_classes = [IsStudent]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user).prefetch_related('categories', 'attempt_questions__question__options', 'attempt_questions__answer')


class AttemptDetailView(OwnedAttemptMixin, generics.RetrieveAPIView):
    serializer_class = AttemptSerializer


class AnswerView(OwnedAttemptMixin, APIView):
    @transaction.atomic
    def post(self, request, pk, question_id):
        attempt = self.get_queryset().filter(pk=pk).first()
        if not attempt:
            return Response({'detail': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
        if attempt.status != QuizAttempt.Status.ACTIVE:
            return Response({'detail': 'This attempt is no longer active.'}, status=status.HTTP_400_BAD_REQUEST)
        attempt_question = attempt.attempt_questions.filter(question_id=question_id).select_related('question').first()
        if not attempt_question:
            return Response({'detail': 'Question does not belong to this attempt.'}, status=status.HTTP_404_NOT_FOUND)
        if hasattr(attempt_question, 'answer'):
            return Response({'detail': 'This question has already been answered.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = AnswerSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        selected = QuestionOption.objects.filter(question_id=question_id, pk=serializer.validated_data['option_id']).first()
        if not selected:
            return Response({'detail': 'Selected option does not belong to this question.'}, status=status.HTTP_400_BAD_REQUEST)
        answer = AttemptAnswer.objects.create(attempt_question=attempt_question, selected_option=selected, is_correct=selected.is_correct)
        attempt.refresh_score()
        correct = attempt_question.question.options.get(is_correct=True)
        return Response({
            'selected_option': FeedbackOptionSerializer(selected).data,
            'is_correct': answer.is_correct,
            'correct_option': FeedbackOptionSerializer(correct).data,
            'explanation': attempt_question.question.explanation,
            'current_score': attempt.score,
            'current_progress': {'answered': attempt.answered_questions, 'total': attempt.requested_questions},
        })


class CompleteAttemptView(OwnedAttemptMixin, APIView):
    def post(self, request, pk):
        attempt = self.get_queryset().filter(pk=pk).first()
        if not attempt:
            return Response({'detail': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
        if attempt.status != QuizAttempt.Status.ACTIVE:
            return Response(AttemptSerializer(attempt).data)
        if attempt.answered_questions < attempt.requested_questions:
            return Response({'detail': 'Answer all questions before completing the attempt.'}, status=status.HTTP_400_BAD_REQUEST)
        attempt.refresh_score()
        attempt.status = QuizAttempt.Status.COMPLETED
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=['status', 'completed_at', 'updated_at'])
        return Response(AttemptSerializer(attempt).data)


class AbandonAttemptView(OwnedAttemptMixin, APIView):
    def post(self, request, pk):
        attempt = self.get_queryset().filter(pk=pk).first()
        if not attempt:
            return Response({'detail': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
        abandon_attempt(attempt)
        return Response(AttemptSerializer(attempt).data)
