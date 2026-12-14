from django.db import models
from django.db.models import Q

from packages.core.lang import LANGUAGES, LANGUAGE_NAMES
from .base import (
    WithTopicQuerySet,
    make_id_field,
    model,
    print_multilingual,
)


@model()
class HomePage:
    class Meta:
        db_table = 'home_page'
    language = models.TextField(primary_key=True, choices=LANGUAGE_NAMES)

    def __str__(self):
        return next(LANGUAGE_NAMES[lang] for lang in LANGUAGES if lang == self.language)


@model()
class Banner:
    class Meta:
        db_table = 'banner'

    id = make_id_field()
    title = models.TextField()
    image = models.ImageField(upload_to='banner/image/')
    # break points when screen width smaller than the specified number
    image_480 = models.ImageField(upload_to='banner/image/', blank=True)
    image_720 = models.ImageField(upload_to='banner/image/', blank=True)
    hide_title = models.BooleanField('Hide Title', default=False)
    font = models.FileField(upload_to='banner/font/', blank=True)
    subfont = models.FileField(upload_to='banner/subfont/', blank=True)
    font_size = models.IntegerField(default=28)
    letter_spacing = models.IntegerField(default=30)
    font_weight = models.IntegerField(default=700, choices=[(400, 'Normal'), (700, 'Bold')])
    font_color = models.CharField(max_length=7, default='#ffffff')
    shadow_x = models.IntegerField(default=10)
    shadow_y = models.IntegerField(default=10)
    shadow_blur = models.IntegerField(default=20)
    shadow_color = models.CharField(max_length=7, default='#000000')
    offset_x = models.IntegerField(default=0)
    offset_y = models.IntegerField(default=0)

    def __str__(self):
        return self.title


class HomeBannerQuerySet(WithTopicQuerySet):
    page_field = 'target_page'


@model()
class HomeBanner:
    objects = HomeBannerQuerySet.as_manager()
    class Meta:
        db_table = 'home_banner'
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(
                fields=['language', 'position'],
                name='app_homebanner_unique_language_position',
            ),
        ]

    id = make_id_field()
    language = models.ForeignKey('HomePage', on_delete=models.CASCADE)
    position = models.PositiveSmallIntegerField()
    publish = models.DateField('Publish at', blank=True, null=True)
    banner = models.ForeignKey('Banner', on_delete=models.CASCADE)
    target_page = models.ForeignKey('Page', blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'Home Banner {self.position + 1}'


class PromotionQuerySet(WithTopicQuerySet):
    page_field = 'page'


@model()
class Promotion:
    objects = PromotionQuerySet.as_manager()
    class Meta:
        db_table = 'promotion'
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(
                fields=['language', 'position'],
                name='app_promotion_unique_language_position',
            ),
        ]
    id = make_id_field()
    position = models.PositiveSmallIntegerField()
    publish = models.DateField('Publish at', blank=True, null=True)
    language = models.ForeignKey('HomePage', on_delete=models.CASCADE)
    image = models.ImageField('Image', upload_to='promotion/image/')
    alt = models.TextField('Image Hint', blank=True)
    title = models.TextField('Title')
    description = models.TextField('Description')
    page = models.ForeignKey('Page', on_delete=models.CASCADE)

    def __str__(self):
        return self.title


class MenuQuerySet(WithTopicQuerySet):
    page_field = 'page'

    def filter_disabled_item(self, now, include_null=False):
        query = self.with_topic().filter(enabled=True, publish__lte=now)
        q = {f'{self.page_field}__enabled': True, f'{self.page_field}__publish__lte': now}
        if include_null:
            return query.filter(Q(**{f'{self.page_field}__isnull': True}) | Q(**q))
        return query.filter(**q)


@model(multilingual=['title'])
class MenuItem:
    objects = MenuQuerySet.as_manager()
    class Meta:
        db_table = 'menu_item'
        ordering = ['position']
    id = make_id_field()
    position = models.PositiveSmallIntegerField()
    enabled = models.BooleanField('Enabled', default=True)
    publish = models.DateField('Publish at', blank=True, null=True)
    page = models.ForeignKey('Page', blank=True, null=True, on_delete=models.SET_NULL)
    title = lambda _: models.TextField('Title')

    def __str__(self):
        return print_multilingual(self, 'title')


@model(base=MenuItem)
class ParentMenuItem:
    class Meta:
        verbose_name = 'Menu Item'
        db_table = 'parent_menu_item'
        ordering = ['position']
    pass


@model(base=MenuItem)
class ChildMenuItem:
    class Meta:
        verbose_name = 'Submenu Item'
        db_table = 'child_menu_item'
        ordering = ['position']
    parent = models.ForeignKey('ParentMenuItem', on_delete=models.CASCADE, related_name='children')
