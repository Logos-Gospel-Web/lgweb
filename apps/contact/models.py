from django.db import models
from django.utils import timezone

from apps.content.models.base import make_id_field, model
from packages.core.lang import LANGUAGE_LABELS


@model(base=models.Model)
class Contact:
    class Meta:
        app_label = 'app'
        db_table = 'contact'
    id = make_id_field()
    submitted_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.CharField('IP', max_length=45)
    language = models.TextField(choices=LANGUAGE_LABELS)
    name = models.TextField()
    email = models.EmailField()
    comment = models.TextField()

    def __str__(self):
        return f'{self.name} ({timezone.localtime(self.submitted_at).strftime(r"%Y-%m-%d %H:%M:%S")})'
