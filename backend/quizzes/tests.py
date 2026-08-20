import io
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from attempts.models import AttemptAnswer, AttemptQuestion, QuizAttempt
from attempts.services import select_questions

from .models import Category, Question, QuestionOption


class QuizApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin@example.com', email='admin@example.com', password='admin-pass-123')
        self.student = User.objects.create_user(username='student@example.com', email='student@example.com', password='student-pass-123')
        self.category = Category.objects.create(name='Science')

    def test_admin_can_create_question_but_student_read_hides_correctness(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post('/api/categories/questions/', {
            'category': self.category.id,
            'text': 'What is H2O?',
            'explanation': 'H2O is water.',
            'options': [
                {'position': 1, 'text': 'Water', 'is_correct': True},
                {'position': 2, 'text': 'Oxygen', 'is_correct': False},
                {'position': 3, 'text': 'Hydrogen', 'is_correct': False},
                {'position': 4, 'text': 'Salt', 'is_correct': False},
            ],
        }, format='json')
        self.assertEqual(response.status_code, 201)
        question = Question.objects.get()
        self.client.force_authenticate(self.student)
        response = self.client.get('/api/categories/questions/')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('is_correct', response.data[0]['options'][0])
        self.assertNotIn('explanation', response.data[0])

    def test_question_requires_four_options_and_one_correct(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post('/api/categories/questions/', {
            'category': self.category.id,
            'text': 'Invalid question',
            'options': [{'position': 1, 'text': 'Only one', 'is_correct': True}],
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_reactivating_invalid_question_is_rejected(self):
        question = Question.objects.create(category=self.category, text='Inactive question', is_active=False)
        QuestionOption.objects.create(question=question, position=1, text='Only option', is_correct=True)
        self.client.force_authenticate(self.admin)
        response = self.client.patch(f'/api/categories/questions/{question.id}/', {'is_active': True}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_csv_import_skips_duplicate_question(self):
        self.client.force_authenticate(self.admin)
        csv_data = 'category,question,option1,option2,option3,option4,correct_option,explanation\nScience,Capital of water?,A,B,C,D,2,Reason\nScience, capital   of water? ,A,B,C,D,2,Reason\n'
        upload = SimpleUploadedFile('questions.csv', csv_data.encode(), content_type='text/csv')
        response = self.client.post('/api/categories/questions/import/', {'file': upload}, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['imported'], 1)
        self.assertEqual(response.data['duplicates_skipped'], 1)

    def test_xlsx_import_is_supported(self):
        from openpyxl import Workbook

        workbook = Workbook()
        sheet = workbook.active
        sheet.append(['category', 'question', 'option1', 'option2', 'option3', 'option4', 'correct_option', 'explanation'])
        sheet.append(['Science', 'What is gravity?', 'Force', 'Color', 'Sound', 'Shape', '1', 'Gravity attracts mass.'])
        content = io.BytesIO()
        workbook.save(content)
        upload = SimpleUploadedFile('questions.xlsx', content.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        self.client.force_authenticate(self.admin)
        response = self.client.post('/api/categories/questions/import/', {'file': upload}, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['imported'], 1)

    def test_previous_incorrect_questions_receive_higher_weight(self):
        self.client.force_authenticate(self.admin)
        first = Question.objects.create(category=self.category, text='Previously incorrect question')
        QuestionOption.objects.bulk_create([
            QuestionOption(question=first, position=position, text=f'Option {position}', is_correct=position == 1)
            for position in range(1, 5)
        ])
        for index in range(9):
            question = Question.objects.create(category=self.category, text=f'Weighted question {index}')
            QuestionOption.objects.bulk_create([
                QuestionOption(question=question, position=position, text=f'Option {position}', is_correct=position == 1)
                for position in range(1, 5)
            ])
        attempt = QuizAttempt.objects.create(student=self.student, requested_questions=10)
        attempt.categories.add(self.category)
        attempt_question = AttemptQuestion.objects.create(attempt=attempt, question=first, position=1)
        AttemptAnswer.objects.create(
            attempt_question=attempt_question,
            selected_option=first.options.get(position=2),
            is_correct=False,
        )
        with patch('attempts.services.random.choices', side_effect=lambda questions, weights, k: [questions[0]]) as chooser:
            select_questions(self.student, [self.category], 10)
        first_weights = chooser.call_args_list[0].kwargs['weights']
        self.assertEqual(max(first_weights), 3)
        self.assertEqual(min(first_weights), 1)
