from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin, IsStudent
from attempts.models import QuizAttempt
from quizzes.models import Category, Question


class LeaderboardView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        users = get_user_model().objects.filter(is_staff=False, is_active=True).annotate(
            total_points=Sum('quiz_attempts__score', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED)),
            attempts=Count('quiz_attempts', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED), distinct=True),
            accuracy=Avg('quiz_attempts__accuracy', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED)),
        ).order_by('-total_points', '-accuracy', 'email')
        return Response([{'student_id': user.id, 'name': user.get_full_name() or user.email, 'total_points': user.total_points or 0, 'attempts': user.attempts, 'accuracy': round(float(user.accuracy or 0), 2)} for user in users])


class MyStatisticsView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        attempts = QuizAttempt.objects.filter(student=request.user, status=QuizAttempt.Status.COMPLETED)
        summary = attempts.aggregate(attempts=Count('id'), points=Sum('score'), accuracy=Avg('accuracy'))
        history = list(attempts.values('id', 'score', 'accuracy', 'correct_answers', 'requested_questions', 'started_at').order_by('-started_at'))
        return Response({'summary': {'attempts': summary['attempts'], 'total_points': summary['points'] or 0, 'accuracy': round(float(summary['accuracy'] or 0), 2)}, 'history': history})


class CategoryPerformanceView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        rows = Category.objects.filter(attempts__student=request.user, attempts__status=QuizAttempt.Status.COMPLETED).annotate(
            attempts=Count('attempts', distinct=True),
            points=Sum('attempts__score'),
            accuracy=Avg('attempts__accuracy'),
        ).values('id', 'name', 'attempts', 'points', 'accuracy')
        return Response([{**row, 'accuracy': round(float(row['accuracy'] or 0), 2)} for row in rows])


class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        completed = QuizAttempt.objects.filter(status=QuizAttempt.Status.COMPLETED)
        return Response({
            'total_students': get_user_model().objects.filter(is_staff=False).count(),
            'total_questions': Question.objects.filter(is_active=True).count(),
            'total_categories': Category.objects.filter(is_active=True).count(),
            'total_attempts': QuizAttempt.objects.count(),
            'completed_attempts': completed.count(),
            'average_accuracy': round(float(completed.aggregate(value=Avg('accuracy'))['value'] or 0), 2),
        })


class AdminStudentPerformanceView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        users = get_user_model().objects.filter(is_staff=False).annotate(
            attempts=Count('quiz_attempts', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED), distinct=True),
            points=Sum('quiz_attempts__score', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED)),
            accuracy=Avg('quiz_attempts__accuracy', filter=Q(quiz_attempts__status=QuizAttempt.Status.COMPLETED)),
        )
        semester = request.query_params.get('semester')
        if semester:
            users = users.filter(student_profile__semester=semester)
        return Response([{'id': user.id, 'email': user.email, 'name': user.get_full_name(), 'semester': getattr(user.student_profile, 'semester', None), 'attempts': user.attempts, 'points': user.points or 0, 'accuracy': round(float(user.accuracy or 0), 2)} for user in users])


class AdminStudentDetailView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, pk):
        student = get_object_or_404(get_user_model().objects.filter(is_staff=False), pk=pk)
        attempts = QuizAttempt.objects.filter(student=student).prefetch_related('categories').order_by('-started_at')
        return Response({
            'student': {'id': student.id, 'email': student.email, 'name': student.get_full_name(), 'semester': getattr(student.student_profile, 'semester', None)},
            'attempts': list(attempts.values('id', 'status', 'score', 'accuracy', 'correct_answers', 'requested_questions', 'started_at', 'completed_at')),
        })


class AdminCategoryPerformanceView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        rows = Category.objects.filter(attempts__status=QuizAttempt.Status.COMPLETED).annotate(
            attempts=Count('attempts', distinct=True),
            points=Sum('attempts__score'),
            accuracy=Avg('attempts__accuracy'),
        ).values('id', 'name', 'attempts', 'points', 'accuracy')
        return Response([{**row, 'accuracy': round(float(row['accuracy'] or 0), 2)} for row in rows])


class AdminAttemptsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        attempts = QuizAttempt.objects.select_related('student').order_by('-started_at')
        category = request.query_params.get('category')
        if category:
            attempts = attempts.filter(categories=category)
        return Response([{
            'id': attempt.id,
            'student_id': attempt.student_id,
            'student_email': attempt.student.email,
            'status': attempt.status,
            'score': attempt.score,
            'accuracy': float(attempt.accuracy),
            'started_at': attempt.started_at,
            'completed_at': attempt.completed_at,
        } for attempt in attempts])
