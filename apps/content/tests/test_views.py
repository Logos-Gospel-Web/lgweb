import os
from datetime import date
from unittest.mock import patch

from django.core.cache import caches
from django.test import TestCase, override_settings

from ..models import Banner, HomeBanner, HomePage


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
            language=HomePage.objects.get(pk='tc'),
            position=0,
            publish=date(2020, 1, 1),
            banner=banner,
        )

        response = self.client.get('/tc')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, banner.image.url)
