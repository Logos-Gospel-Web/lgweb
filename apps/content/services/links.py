from django.urls import reverse
from django.utils import translation
from packages.core.lang import from_locale

def build_topic_path(topic_slug, lang=None):
    if lang is None:
        lang = from_locale(translation.get_language())
    return reverse('topic', args=(lang, topic_slug))

def build_message_path(topic_slug, position, lang=None):
    if lang is None:
        lang = from_locale(translation.get_language())
    return reverse('message', args=(lang, topic_slug, str(position + 1).zfill(2)))
