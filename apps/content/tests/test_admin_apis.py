import os
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ..models import Message, Topic


class EditUrlApiTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'MEILI_URL': ''})
        self.env.start()
        self.addCleanup(self.env.stop)

        self.purge = patch('apps.ops.signals.purge_cache')
        self.purge.start()
        self.addCleanup(self.purge.stop)

    def make_topic(self, slug='topic'):
        return Topic.objects.create(
            content_type='topic',
            slug=slug,
            use_blog_layout=False,
            title_tc='Topic',
            title_sc='Topic',
            publish_date=date(2020, 1, 1),
        )

    def make_message(self, topic, position=0):
        return Message.objects.create(
            content_type='message',
            topic=topic,
            position=position,
            title_tc='Message',
            title_sc='Message',
            publish_date=date(2020, 1, 1),
        )

    def login(self, *, staff):
        user = get_user_model().objects.create_user(
            username='staff' if staff else 'user',
            password='password',
            is_staff=staff,
        )
        self.client.force_login(user)
        return user

    def get_edit_url(self, path):
        return self.client.get('/adminapi/edit-url', {'path': path})

    def test_anonymous_is_rejected(self):
        response = self.get_edit_url('/tc')

        self.assertEqual(response.status_code, 401)

    def test_non_staff_is_rejected(self):
        self.login(staff=False)

        response = self.get_edit_url('/tc')

        self.assertEqual(response.status_code, 401)

    def test_home_edit_url(self):
        self.login(staff=True)

        response = self.get_edit_url(reverse('home', args=('tc',)))

        self.assertEqual(
            response.json()['url'],
            reverse('admin:app_sitelanguage_change', args=['tc']),
        )

    def test_topic_edit_url(self):
        topic = self.make_topic()
        self.login(staff=True)

        response = self.get_edit_url(reverse('topic', args=('tc', topic.slug)))

        self.assertEqual(
            response.json()['url'],
            reverse('admin:app_topic_change', args=[topic.id]),
        )

    def test_message_edit_url(self):
        topic = self.make_topic()
        message = self.make_message(topic)
        self.login(staff=True)

        response = self.get_edit_url(
            reverse('message', args=('tc', topic.slug, '01')),
        )

        self.assertEqual(
            response.json()['url'],
            reverse('admin:app_message_change', args=[message.id]),
        )

    def test_non_editable_page_has_no_url(self):
        self.login(staff=True)

        response = self.get_edit_url(reverse('contact', args=('tc',)))

        self.assertIsNone(response.json()['url'])

    def test_unknown_path_has_no_url(self):
        self.login(staff=True)

        response = self.get_edit_url('/too/many/segments')

        self.assertIsNone(response.json()['url'])

    def test_non_get_is_rejected(self):
        self.login(staff=True)

        response = self.client.post('/adminapi/edit-url', {'path': '/tc'})

        self.assertEqual(response.status_code, 405)
