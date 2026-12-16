import os
from pathlib import Path
from django.core.files.uploadedfile import TemporaryUploadedFile, UploadedFile
from django.db.models import signals
from django.dispatch import receiver

from apps.content.models import Banner
from packages.core.random_alphanumeric import random_alphanumeric
from packages.infrastructure.font_subset import create_font_subset


@receiver(signals.pre_save, sender=Banner)
def banner_pre_save(sender, instance, **kwargs):
    if instance.font_file:
        if not isinstance(instance.font_file.file, UploadedFile):
            return

        if instance.subset_font:
            instance.subset_font.delete(save=False)

        font_file: UploadedFile = instance.font_file.file # TemporaryUploadedFile
        subset_font_name = random_alphanumeric() + Path(instance.font_file.name).suffix
        subset_font_file = TemporaryUploadedFile(subset_font_name, font_file.content_type, 0, font_file.charset, font_file.content_type_extra)
        create_font_subset(font_file.file.name, subset_font_file.file.name, instance.title)
        subset_font_file.size = os.path.getsize(subset_font_file.file.name)
        instance.subset_font.name = subset_font_name
        instance.subset_font.file = subset_font_file
        instance.subset_font._committed = False
    elif instance.subset_font:
        instance.subset_font.delete(save=False)
