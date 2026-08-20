from rest_framework import serializers

from quizzes.serializers import StudentQuestionSerializer

from .models import AttemptQuestion, QuizAttempt


class AttemptQuestionSerializer(serializers.ModelSerializer):
    question = StudentQuestionSerializer(read_only=True)
    answer = serializers.SerializerMethodField()

    class Meta:
        model = AttemptQuestion
        fields = ('id', 'position', 'question', 'answer')

    def get_answer(self, obj):
        if not hasattr(obj, 'answer'):
            return None
        return {'selected_option': obj.answer.selected_option_id, 'is_correct': obj.answer.is_correct}


class AttemptSerializer(serializers.ModelSerializer):
    categories = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    questions = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = ('id', 'categories', 'requested_questions', 'status', 'score', 'answered_questions', 'correct_answers', 'accuracy', 'started_at', 'completed_at', 'questions')

    def get_questions(self, obj):
        return AttemptQuestionSerializer(obj.attempt_questions.all(), many=True).data


class AnswerSubmissionSerializer(serializers.Serializer):
    option_id = serializers.IntegerField(min_value=1)
