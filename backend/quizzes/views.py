from django.db.models import Count
from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from accounts.permissions import IsAdmin

from .importers import import_questions
from .models import Category, Question
from .permissions import IsAdminOrReadOnly
from .serializers import CategorySerializer, QuestionSerializer, StudentQuestionSerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.filter(is_active=True).annotate(question_count=Count('questions', distinct=True))
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_create(self, serializer):
        if not self.request.user.is_staff:
            self.permission_denied(self.request)
        serializer.save()


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all().annotate(question_count=Count('questions', distinct=True))
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active', 'updated_at'])


class QuestionListCreateView(generics.ListCreateAPIView):
    queryset = Question.objects.filter(is_active=True).prefetch_related('options')
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        return QuestionSerializer if self.request.user.is_staff and self.request.method == 'POST' else StudentQuestionSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        return queryset


class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Question.objects.all().prefetch_related('options')
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        return QuestionSerializer if self.request.user.is_staff and self.request.method in ('PUT', 'PATCH') else StudentQuestionSerializer

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active', 'updated_at'])


class ImportQuestionsView(generics.GenericAPIView):
    permission_classes = [IsAdmin]
    parser_classes = [MultiPartParser]

    def post(self, request):
        upload = request.FILES.get('file')
        if not upload:
            return Response({'detail': 'Upload a CSV or XLSX file in the file field.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            return Response(import_questions(upload), status=status.HTTP_201_CREATED)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
