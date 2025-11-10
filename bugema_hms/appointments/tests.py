from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from .models import Appointment


class AppointmentTestCase(TestCase):

    def setUp(self):
        # Create test users
        self.doctor = User.objects.create_user(
            username='doctor1',
            email='doctor@example.com',
            password='DoctorPass123',
            role='doctor',
            first_name='Doc',
            last_name='Strange'
        )
        self.patient = User.objects.create_user(
            username='patient1',
            email='patient@example.com',
            password='PatientPass123',
            role='patient',
            first_name='John',
            last_name='Doe'
        )

        # Create a test appointment
        self.appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            date=timezone.localdate() + timezone.timedelta(days=1),
            time=timezone.localtime().time(),
            reason='General checkup'
        )

    # --------------------------------------------------
    # Test list page
    # --------------------------------------------------
    def test_appointment_list_requires_login(self):
        response = self.client.get(reverse('appointments:list'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_patient_can_view_their_appointments(self):
        self.client.login(username='patient1', password='PatientPass123')
        response = self.client.get(reverse('appointments:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'General checkup')

    # --------------------------------------------------
    # Test booking (create)
    # --------------------------------------------------
    def test_patient_can_book_appointment(self):
        self.client.login(username='patient1', password='PatientPass123')
        response = self.client.post(reverse('appointments:book'), {
            'doctor': self.doctor.id,
            'date': timezone.localdate() + timezone.timedelta(days=2),
            'time': '14:00',
            'reason': 'Flu symptoms'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Appointment.objects.filter(reason='Flu symptoms').exists()
        )

    # --------------------------------------------------
    # Test detail page
    # --------------------------------------------------
    def test_appointment_detail_access(self):
        self.client.login(username='patient1', password='PatientPass123')
        response = self.client.get(reverse('appointments:detail', args=[self.appointment.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'General checkup')

    # --------------------------------------------------
    # Test editing appointment
    # --------------------------------------------------
    def test_patient_can_edit_appointment(self):
        self.client.login(username='patient1', password='PatientPass123')
        response = self.client.post(reverse('appointments:edit', args=[self.appointment.pk]), {
            'doctor': self.doctor.id,
            'date': timezone.localdate() + timezone.timedelta(days=3),
            'time': '10:30',
            'reason': 'Updated reason'
        })
        self.assertEqual(response.status_code, 302)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.reason, 'Updated reason')

    # --------------------------------------------------
    # Test cancelling appointment
    # --------------------------------------------------
    def test_patient_can_cancel_appointment(self):
        self.client.login(username='patient1', password='PatientPass123')
        response = self.client.post(reverse('appointments:cancel', args=[self.appointment.pk]))
        self.assertEqual(response.status_code, 302)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, 'cancelled')
