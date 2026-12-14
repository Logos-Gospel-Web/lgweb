import os
from datetime import date
from unittest.mock import patch

from django.core.cache import caches
from django.test import TestCase, override_settings
from django.urls import reverse

from ..models import Banner, HomeBanner, Message, SiteLanguage, Topic


@override_settings(STORAGES={
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
})
class HomeViewTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'MEILI_URL': ''})
        self.env.start()
        self.addCleanup(self.env.stop)

        self.purge = patch('apps.ops.signals.purge_cache')
        self.purge.start()
        self.addCleanup(self.purge.stop)

        caches['components'].clear()

    def test_home_renders_with_banner(self):
        banner = Banner.objects.create(
            title='Banner', image='banner/image/banner.png',
        )
        HomeBanner.objects.create(
            site_language=SiteLanguage.objects.get(pk='tc'),
            position=0,
            publish_date=date(2020, 1, 1),
            banner=banner,
        )

        response = self.client.get('/tc')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, banner.image.url)


class TopicViewTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'MEILI_URL': ''})
        self.env.start()
        self.addCleanup(self.env.stop)

        self.purge = patch('apps.ops.signals.purge_cache')
        self.purge.start()
        self.addCleanup(self.purge.stop)

        caches['components'].clear()

    def make_topic(self, *, use_blog_layout):
        return Topic.objects.create(
            content_type='topic',
            slug='topic',
            use_blog_layout=use_blog_layout,
            title_tc='Topic',
            title_sc='Topic',
            publish_date=date(2020, 1, 1),
        )

    def make_message(self, topic):
        return Message.objects.create(
            content_type='message',
            topic=topic,
            position=0,
            title_tc='Message',
            title_sc='Message',
            content_tc='<p>Message content</p>',
            content_sc='<p>Message content</p>',
            publish_date=date(2020, 1, 1),
        )

    def test_topic_page_renders(self):
        topic = self.make_topic(use_blog_layout=False)
        self.make_message(topic)

        response = self.client.get(reverse('topic', args=('tc', topic.slug)))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Message')

    def test_blog_page_renders(self):
        topic = self.make_topic(use_blog_layout=True)
        self.make_message(topic)

        response = self.client.get(reverse('topic', args=('tc', topic.slug)))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Message content')
