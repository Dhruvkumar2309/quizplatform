from rest_framework import serializers

from .models import Category, Question, QuestionOption


class CategorySerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'description', 'is_active', 'question_count', 'created_at')
        read_only_fields = ('id', 'question_count', 'created_at')


class QuestionOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionOption
        fields = ('id', 'text', 'position', 'is_correct')
        read_only_fields = ('id',)


class StudentOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionOption
        fields = ('id', 'text', 'position')


class QuestionSerializer(serializers.ModelSerializer):
    options = QuestionOptionSerializer(many=True)

    class Meta:
        model = Question
        fields = ('id', 'category', 'text', 'explanation', 'is_active', 'options', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate_options(self, options):
        if len(options) != 4:
            raise serializers.ValidationError('Each question must have exactly four options.')
        if sum(option['is_correct'] for option in options) != 1:
            raise serializers.ValidationError('Each question must have exactly one correct option.')
        positions = [option['position'] for option in options]
        if sorted(positions) != [1, 2, 3, 4]:
            raise serializers.ValidationError('Option positions must be 1, 2, 3, and 4.')
        return options

    def validate(self, attrs):
        is_active = attrs.get('is_active', self.instance.is_active if self.instance else True)
        if is_active and self.instance and 'options' not in attrs:
            options = list(self.instance.options.values('position', 'is_correct'))
            if len(options) != 4 or sum(option['is_correct'] for option in options) != 1 or sorted(option['position'] for option in options) != [1, 2, 3, 4]:
                raise serializers.ValidationError('An active question must have exactly four options, positions 1-4, and exactly one correct option.')
        return attrs

    def create(self, validated_data):
        options = validated_data.pop('options')
        question = Question.objects.create(**validated_data)
        QuestionOption.objects.bulk_create([
            QuestionOption(question=question, **option) for option in options
        ])
        return question

    def update(self, instance, validated_data):
        options = validated_data.pop('options', None)
        instance = super().update(instance, validated_data)
        if options is not None:
            instance.options.all().delete()
            QuestionOption.objects.bulk_create([
                QuestionOption(question=instance, **option) for option in options
            ])
        return instance


class StudentQuestionSerializer(serializers.ModelSerializer):
    options = StudentOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'category', 'text', 'options')


class FeedbackOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionOption
        fields = ('id', 'text', 'position', 'is_correct')
