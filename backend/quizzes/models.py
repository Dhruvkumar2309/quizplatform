import hashlib
import re

from django.core.exceptions import ValidationError
from django.db import models


def normalize_question_text(value):
    normalized = re.sub(r'\s+', ' ', value.strip()).casefold()
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    normalized_name = models.CharField(max_length=100, unique=True, editable=False)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        self.normalized_name = self.name.casefold()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Question(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='questions')
    text = models.TextField()
    normalized_text = models.CharField(max_length=64, unique=True, editable=False)
    explanation = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=['category', 'is_active'])]

    def save(self, *args, **kwargs):
        self.text = self.text.strip()
        self.normalized_text = normalize_question_text(self.text)
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if self.pk:
            options = self.options.all()
            if options.count() != 4 or options.filter(is_correct=True).count() != 1:
                raise ValidationError('An active question must have exactly four options and one correct option.')

    def __str__(self):
        return self.text


class QuestionOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=500)
    position = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['question', 'position'], name='unique_question_option_position'),
        ]
        ordering = ['position']

    def __str__(self):
        return f'{self.question_id}: {self.position}'
