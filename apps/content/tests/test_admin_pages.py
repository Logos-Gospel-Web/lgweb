import os
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ..models import Message, Topic


class AdminPageTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'MEILI_URL': ''})
        self.env.start()
        self.addCleanup(self.env.stop)

        self.purge = patch('apps.ops.signals.purge_cache')
        self.purge.start()
        self.addCleanup(self.purge.stop)

        user = get_user_model().objects.create_superuser(
            username='admin',
            password='password',
        )
        self.client.force_login(user)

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

    def test_message_change_page_renders(self):
        message = self.make_message(self.make_topic())

        response = self.client.get(
            reverse('admin:app_message_change', args=[message.id]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'richtext-editor__field')

    def test_topic_change_page_renders(self):
        topic = self.make_topic()

        response = self.client.get(
            reverse('admin:app_topic_change', args=[topic.id]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'richtext-editor__field')
