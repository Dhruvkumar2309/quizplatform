from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from quizzes.models import Category, Question, QuestionOption

from .models import AttemptAnswer, QuizAttempt


class AttemptApiTests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='student@example.com', email='student@example.com', password='student-pass-123')
        self.other_student = User.objects.create_user(username='other@example.com', email='other@example.com', password='student-pass-123')
        self.category = Category.objects.create(name='General Knowledge')
        for index in range(10):
            question = Question.objects.create(category=self.category, text=f'Question {index}')
            QuestionOption.objects.bulk_create([
                QuestionOption(question=question, position=position, text=f'Option {position}', is_correct=position == 1)
                for position in range(1, 5)
            ])

    def test_quiz_start_rejects_invalid_count(self):
        self.client.force_authenticate(self.student)
        response = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 5}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_quiz_start_has_unique_backend_selected_questions(self):
        self.client.force_authenticate(self.student)
        response = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 10}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(response.data['questions']), 10)
        self.assertEqual(len({item['question']['id'] for item in response.data['questions']}), 10)
        self.assertNotIn('explanation', response.data['questions'][0]['question'])
        self.assertNotIn('is_correct', response.data['questions'][0]['question']['options'][0])

    def test_student_cannot_access_another_student_attempt(self):
        self.client.force_authenticate(self.student)
        response = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 10}, format='json')
        attempt_id = response.data['id']
        self.client.force_authenticate(self.other_student)
        response = self.client.get(f'/api/quizzes/attempts/{attempt_id}/')
        self.assertEqual(response.status_code, 404)

    def test_answer_updates_score_and_returns_feedback(self):
        self.client.force_authenticate(self.student)
        start = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 10}, format='json')
        item = start.data['questions'][0]
        response = self.client.post(f"/api/quizzes/attempts/{start.data['id']}/answer/{item['question']['id']}/", {'option_id': item['question']['options'][0]['id']}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_correct'])
        self.assertEqual(response.data['current_score'], 1)
        self.assertIn('explanation', response.data)

    def test_answer_rejects_option_from_another_question(self):
        self.client.force_authenticate(self.student)
        start = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 10}, format='json')
        questions = start.data['questions']
        question_a = questions[0]['question']
        question_b = questions[1]['question']
        response = self.client.post(
            f"/api/quizzes/attempts/{start.data['id']}/answer/{question_a['id']}/",
            {'option_id': question_b['options'][0]['id']},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['detail'], 'Selected option does not belong to this question.')

    def test_abandon_marks_attempt_abandoned(self):
        self.client.force_authenticate(self.student)
        start = self.client.post('/api/quizzes/start/', {'category_ids': [self.category.id], 'question_count': 10}, format='json')
        response = self.client.post(f"/api/quizzes/attempts/{start.data['id']}/abandon/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], QuizAttempt.Status.ABANDONED)
