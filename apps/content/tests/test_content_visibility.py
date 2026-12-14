from datetime import date, timedelta
from unittest.mock import patch

from django.test import TestCase

from ..models import (
    Banner, ChildMenuItem, Page, HomeBanner, ParentMenuItem, Promotion,
)
from ..services import content_visibility


class ContentVisibilityTests(TestCase):
    def setUp(self):
        self.purge = patch('apps.ops.signals.purge_cache')
        self.purge.start()
        self.addCleanup(self.purge.stop)

        self.last_check = date(2026, 6, 15)
        self.last_check_patcher = patch.object(
            content_visibility, '_visibility_watermark', self.last_check,
        )
        self.last_check_patcher.start()
        self.addCleanup(self.last_check_patcher.stop)

        self.today = self.last_check + timedelta(days=1)
        self.tomorrow = self.today + timedelta(days=1)

    def make_page(self, publish, enabled=True):
        return Page.objects.create(content_type='topic', publish_date=publish, enabled=enabled)

    def make_banner(self):
        return Banner.objects.create(
            title='Banner', image='banner/image/banner.png',
        )

    def make_home_banner(self, publish):
        return HomeBanner.objects.create(
            site_language_id='tc',
            position=0,
            publish_date=publish,
            banner=self.make_banner(),
        )

    def make_promotion(self, publish):
        return Promotion.objects.create(
            site_language_id='tc',
            position=0,
            publish_date=publish,
            image='promotion/image/promotion.png',
            title='Title',
            description='Description',
            page=self.make_page(date(2026, 1, 1)),
        )

    def make_parent_menu(self, publish):
        return ParentMenuItem.objects.create(
            position=0,
            title_tc='Title',
            title_sc='Title',
            publish_date=publish,
        )

    def make_child_menu(self, publish):
        return ChildMenuItem.objects.create(
            parent=self.make_parent_menu(date(2026, 1, 1)),
            position=0,
            title_tc='Title',
            title_sc='Title',
            publish_date=publish,
        )

    def test_same_day_content_is_not_new(self):
        self.make_page(self.last_check)

        self.assertFalse(content_visibility.check_and_advance_visibility_watermark(self.last_check))

    def test_detects_newly_visible_page(self):
        self.make_page(self.today)

        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_future_content_is_not_new_until_its_publish_date(self):
        self.make_page(self.tomorrow)

        self.assertFalse(content_visibility.check_and_advance_visibility_watermark(self.today))
        self.assertEqual(content_visibility._visibility_watermark, self.today)
        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.tomorrow))

    def test_disabled_page_is_not_new(self):
        self.make_page(self.today, enabled=False)

        self.assertFalse(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_detects_newly_visible_home_banner(self):
        self.make_home_banner(self.today)

        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_detects_newly_visible_promotion(self):
        self.make_promotion(self.today)

        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_detects_newly_visible_parent_menu_item(self):
        self.make_parent_menu(self.today)

        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_detects_newly_visible_child_menu_item(self):
        self.make_child_menu(self.today)

        self.assertTrue(content_visibility.check_and_advance_visibility_watermark(self.today))

    def test_advances_watermark_when_nothing_is_new(self):
        self.assertFalse(content_visibility.check_and_advance_visibility_watermark(self.today))
        self.assertEqual(content_visibility._visibility_watermark, self.today)
