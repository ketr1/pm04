from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Clients, Priorities, RequestStatuses, Requests, Roles, Services, Users


class RequestsPageTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.auth_user = User.objects.create_user(
            username='tester',
            password='StrongPassword123',
        )

        now = timezone.now()
        role = Roles.objects.create(name='Operator', description='Works with requests')
        domain_user = Users.objects.create(
            username='operator',
            password_hash='hashed-password',
            last_name='Ivanov',
            first_name='Ivan',
            email='operator@example.com',
            role=role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        client = Clients.objects.create(
            company_name='Test LLC',
            contact_person='Petr Petrov',
            email='client@example.com',
            phone='+79990000000',
            created_at=now,
            updated_at=now,
        )
        service = Services.objects.create(
            name='Technical Support',
            description='Client support',
            is_active=True,
            created_at=now,
        )
        open_status = RequestStatuses.objects.create(name='Open', description='New request')
        closed_status = RequestStatuses.objects.create(name='Closed', description='Completed request')
        high_priority = Priorities.objects.create(name='High', level_value=10)
        low_priority = Priorities.objects.create(name='Low', level_value=1)

        for index in range(12):
            Requests.objects.create(
                client=client,
                service=service,
                status=open_status if index < 11 else closed_status,
                priority=high_priority if index < 11 else low_priority,
                created_by_user=domain_user,
                assigned_to_user=domain_user,
                title=f'Request {index}',
                description='Request description',
                created_at=now - timedelta(minutes=index),
                updated_at=now - timedelta(minutes=index),
            )

        Requests.objects.create(
            client=client,
            service=service,
            status=closed_status,
            priority=low_priority,
            created_by_user=domain_user,
            assigned_to_user=domain_user,
            title='Printer setup',
            description='Network printer configuration',
            created_at=now - timedelta(days=1),
            updated_at=now - timedelta(days=1),
        )

    def test_requests_page_redirects_anonymous_user_to_login(self):
        response = self.client.get(reverse('requests_list'))
        self.assertRedirects(response, '/login/?next=/requests/')

    def test_requests_page_status_code_for_authenticated_user(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'))
        self.assertEqual(response.status_code, 200)

    def test_requests_page_template(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'))
        self.assertTemplateUsed(response, 'requests_list.html')

    def test_requests_page_contains_title(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'))
        self.assertContains(response, 'Заявки')

    def test_requests_page_filters_by_search_query(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'), {'query': 'Printer'})
        self.assertContains(response, 'Printer setup')
        self.assertNotContains(response, 'Request 0')

    def test_requests_page_rejects_short_search_query(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'), {'query': 'a'})
        self.assertContains(response, 'Введите минимум 2 символа для поиска.')

    def test_requests_page_supports_status_filter(self):
        self.client.login(username='tester', password='StrongPassword123')
        closed_status = RequestStatuses.objects.get(name='Closed')
        response = self.client.get(reverse('requests_list'), {'status': closed_status.pk})
        self.assertContains(response, 'Printer setup')
        self.assertNotContains(response, 'Request 0')

    def test_requests_page_is_paginated(self):
        self.client.login(username='tester', password='StrongPassword123')
        response = self.client.get(reverse('requests_list'))
        self.assertEqual(response.context['page_obj'].paginator.per_page, 10)
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 2)
        self.assertEqual(len(response.context['page_obj'].object_list), 10)
