from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import StudentProfile


class AccountApiTests(APITestCase):
    def test_registration_creates_student_with_hashed_password(self):
        response = self.client.post('/api/auth/register/', {
            'email': 'student@example.com',
            'password': 'strong-pass-123',
            'first_name': 'Test',
            'semester': 3,
        }, format='json')
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username='student@example.com')
        self.assertTrue(user.check_password('strong-pass-123'))
        self.assertFalse(user.is_staff)
        self.assertEqual(StudentProfile.objects.get(user=user).semester, 3)

    def test_public_registration_cannot_create_admin(self):
        response = self.client.post('/api/auth/register/', {
            'email': 'admin@example.com',
            'password': 'strong-pass-123',
            'is_staff': True,
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertFalse(User.objects.get(username='admin@example.com').is_staff)

    def test_login_returns_token(self):
        User.objects.create_user(username='login@example.com', email='login@example.com', password='strong-pass-123')
        response = self.client.post('/api/auth/login/', {'email': 'login@example.com', 'password': 'strong-pass-123'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)
