from django.test import TestCase

# Create your tests here.
from decimal import Decimal
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Category, Skill

User = get_user_model()


class SkillMarketplaceTests(TestCase):

    def setUp(self):
        self.instructor = User.objects.create_user(
            username='instructor',
            email='instructor@example.com',
            password='StrongPass123!'
        )

        self.category = Category.objects.create(
            name='Technology',
            description='Technology-related skills.'
        )

        self.skill = Skill.objects.create(
            owner=self.instructor,
            category=self.category,
            title='Python Programming',
            description='Learn Python programming.',
            cash_price_kes=Decimal('500.00'),
            credit_price=10,
            duration_minutes=60
        )

    def test_marketplace_displays_active_skills(self):
        response = self.client.get(
            reverse('skills:browse')
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            'Python Programming'
        )

    def test_marketplace_search(self):
        response = self.client.get(
            reverse('skills:browse'),
            {'q': 'Python'}
        )

        self.assertContains(
            response,
            'Python Programming'
        )

    def test_create_skill_requires_login(self):
        response = self.client.get(
            reverse('skills:create')
        )

        self.assertEqual(response.status_code, 302)

    def test_owner_can_edit_skill(self):
        self.client.login(
            username='instructor',
            password='StrongPass123!'
        )

        response = self.client.get(
            reverse(
                'skills:edit',
                args=[self.skill.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_edit_skill(self):
        User.objects.create_user(
            username='learner',
            email='learner@example.com',
            password='StrongPass123!'
        )

        self.client.login(
            username='learner',
            password='StrongPass123!'
        )

        response = self.client.get(
            reverse(
                'skills:edit',
                args=[self.skill.pk]
            )
        )

        self.assertEqual(response.status_code, 404)
