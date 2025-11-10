from django.test import TestCase
from django.urls import reverse
from .models import User

class AccountsTestCase(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='Testpass123',
            role='patient',
            first_name='Test',
            last_name='User'
        )

    # -----------------------------
    # Test registration page
    # -----------------------------
    def test_register_page_loads(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')

    # -----------------------------
    # Test login page
    # -----------------------------
    def test_login_page_loads(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    # -----------------------------
    # Test user registration
    # -----------------------------
    def test_user_can_register(self):
        response = self.client.post(reverse('accounts:register'), data={
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'role': 'patient',
            'password1': 'ComplexPass123',
            'password2': 'ComplexPass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success
        new_user = User.objects.get(username='newuser')
        self.assertEqual(new_user.email, 'newuser@example.com')

    # -----------------------------
    # Test user login
    # -----------------------------
    def test_user_can_login(self):
        login = self.client.post(reverse('accounts:login'), data={
            'username': 'testuser',
            'password': 'Testpass123'
        })
        self.assertEqual(login.status_code, 302)  # Should redirect after login
        self.assertTrue('_auth_user_id' in self.client.session)

    # -----------------------------
    # Test profile access
    # -----------------------------
    def test_profile_page_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

        # Login first
        self.client.login(username='testuser', password='Testpass123')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/profile.html')

    # -----------------------------
    # Test profile edit
    # -----------------------------
    def test_profile_edit(self):
        self.client.login(username='testuser', password='Testpass123')
        response = self.client.post(reverse('accounts:profile_edit'), data={
            'first_name': 'Updated',
            'last_name': 'User',
            'email': 'updated@example.com',
            'phone': '0789123456'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after update

        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.email, 'updated@example.com')
