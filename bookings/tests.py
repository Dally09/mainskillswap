from datetime import time, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from skills.models import Category, Skill

from .models import Booking, InstructorAvailability


User = get_user_model()


class BookingWorkflowTests(TestCase):

    def setUp(self):

        self.instructor = User.objects.create_user(

            username='instructor',

            email='instructor@example.com',

            password='StrongPass123!'

        )


        self.learner = User.objects.create_user(

            username='learner',

            email='learner@example.com',

            password='StrongPass123!'

        )


        self.category = Category.objects.create(

            name='Technology'

        )


        self.skill = Skill.objects.create(

            owner=self.instructor,

            category=self.category,

            title='Python Programming',

            description='Learn Python programming.',

            cash_price_kes=500,

            credit_price=10,

            duration_minutes=60

        )


        # Use tomorrow so the booking is always in the future.

        self.booking_date = (
            timezone.localdate() + timedelta(days=1)
        )


        InstructorAvailability.objects.create(

            instructor=self.instructor,

            weekday=self.booking_date.weekday(),

            start_time=time(8, 0),

            end_time=time(18, 0)

        )


    def booking_data(self, booking_time='10:00'):

        return {

            'booking_date': self.booking_date.isoformat(),

            'booking_time': booking_time,

            'payment_method': 'CASH',

            'learner_message': 'I want to learn Python.'

        }


    def test_booking_requires_login(self):

        response = self.client.get(

            reverse(
                'bookings:create',
                args=[self.skill.pk]
            )

        )

        self.assertEqual(response.status_code, 302)


    def test_learner_can_request_booking(self):

        self.client.force_login(self.learner)

        response = self.client.post(

            reverse(
                'bookings:create',
                args=[self.skill.pk]
            ),

            self.booking_data()

        )

        self.assertRedirects(

            response,

            reverse('bookings:my_bookings')

        )


        booking = Booking.objects.get()

        self.assertEqual(
            booking.learner,
            self.learner
        )

        self.assertEqual(
            booking.instructor,
            self.instructor
        )

        self.assertEqual(
            booking.status,
            'PENDING'
        )

        self.assertEqual(
            booking.price_kes,
            500
        )


    def test_overlapping_booking_is_rejected(self):

        self.client.force_login(self.learner)


        # First booking: 10:00 - 11:00

        self.client.post(

            reverse(
                'bookings:create',
                args=[self.skill.pk]
            ),

            self.booking_data('10:00')

        )


        # Second booking overlaps: 10:30 - 11:30

        response = self.client.post(

            reverse(
                'bookings:create',
                args=[self.skill.pk]
            ),

            self.booking_data('10:30')

        )


        self.assertEqual(
            Booking.objects.count(),
            1
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_instructor_can_confirm_booking(self):

        booking = Booking.objects.create(

            learner=self.learner,

            instructor=self.instructor,

            skill=self.skill,

            scheduled_for=timezone.now() + timedelta(days=1),

            ends_at=timezone.now() + timedelta(days=1, minutes=60),

            duration_minutes=60,

            payment_method='CASH',

            price_kes=500,

            credit_cost=0

        )


        self.client.force_login(self.instructor)


        response = self.client.post(

            reverse(
                'bookings:respond',
                args=[booking.pk]
            ),

            {'action': 'confirm'}

        )


        self.assertRedirects(

            response,

            reverse('bookings:my_bookings')

        )


        booking.refresh_from_db()


        self.assertEqual(
            booking.status,
            'CONFIRMED'
        )


    def test_unrelated_user_cannot_confirm_booking(self):

        booking = Booking.objects.create(

            learner=self.learner,

            instructor=self.instructor,

            skill=self.skill,

            scheduled_for=timezone.now() + timedelta(days=1),

            duration_minutes=60,

            payment_method='CASH',

            price_kes=500

        )


        another_user = User.objects.create_user(

            username='another_user',

            email='another@example.com',

            password='StrongPass123!'

        )


        self.client.force_login(another_user)


        response = self.client.post(

            reverse(
                'bookings:respond',
                args=[booking.pk]
            ),

            {'action': 'confirm'}

        )


        self.assertEqual(
            response.status_code,
            404
        )


        booking.refresh_from_db()


        self.assertEqual(
            booking.status,
            'PENDING'
        )


    def test_instructor_cannot_book_own_skill(self):

        self.client.force_login(self.instructor)


        response = self.client.get(

            reverse(
                'bookings:create',
                args=[self.skill.pk]
            )

        )


        self.assertRedirects(

            response,

            reverse(
                'skills:detail',
                args=[self.skill.pk]
            )

        )