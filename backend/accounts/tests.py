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

    def test_registered_student_can_login_with_email(self):
        registration = self.client.post('/api/auth/register/', {
            'email': 'registered@example.com',
            'password': 'strong-pass-123',
        }, format='json')
        self.assertEqual(registration.status_code, 201)
        response = self.client.post('/api/auth/login/', {
            'email': 'REGISTERED@EXAMPLE.COM',
            'password': 'strong-pass-123',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)

    def test_staff_user_can_login_with_email_when_username_differs(self):
        user = User.objects.create_superuser(
            username='Dhruv',
            email='admin@example.com',
            password='strong-pass-123',
        )
        response = self.client.post('/api/auth/login/', {
            'email': 'admin@example.com',
            'password': 'strong-pass-123',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['user']['id'], user.id)
        self.assertTrue(response.data['user']['is_staff'])

    def test_incorrect_password_is_rejected(self):
        User.objects.create_user(username='wrong-password@example.com', email='wrong-password@example.com', password='strong-pass-123')
        response = self.client.post('/api/auth/login/', {
            'email': 'wrong-password@example.com',
            'password': 'incorrect-password',
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['non_field_errors'][0], 'Invalid email or password.')

    def test_unknown_email_is_rejected(self):
        response = self.client.post('/api/auth/login/', {
            'email': 'unknown@example.com',
            'password': 'strong-pass-123',
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['non_field_errors'][0], 'Invalid email or password.')

    def test_inactive_user_is_rejected_with_safe_error(self):
        user = User.objects.create_user(username='inactive@example.com', email='inactive@example.com', password='strong-pass-123', is_active=False)
        response = self.client.post('/api/auth/login/', {
            'email': user.email,
            'password': 'strong-pass-123',
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['non_field_errors'][0], 'Invalid email or password.')
