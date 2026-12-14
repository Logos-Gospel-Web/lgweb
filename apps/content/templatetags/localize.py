from django import template
from django.utils import translation
from packages.core.lang import to_locale, from_locale

register = template.Library()

@register.simple_tag(takes_context=True)
def localize(context, variable):
    if isinstance(variable, str):
        return translation.gettext(variable)
    return variable[context['language']]

@register.filter(name="localize")
def localize_filter(variable):
    if isinstance(variable, str):
        return translation.gettext(variable)
    lang = from_locale(translation.get_language())
    return variable[lang]

@register.filter
def get_locale(lang):
    return to_locale(lang)
