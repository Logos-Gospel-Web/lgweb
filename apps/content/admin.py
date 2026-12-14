from django import forms
from django.contrib import admin
from django.forms.widgets import Input, TextInput, HiddenInput
from packages.core.lang import LANGUAGE_LABELS, localized_field_name
from apps.content.models import Banner, SiteLanguage, HomeBanner, Promotion, Message, Topic, ChildMenuItem, ParentMenuItem

def make_multilingual_fields(*fields: str, collapsed: bool = False):
    return tuple(((name, {
        'classes': ('grp-collapse', 'grp-closed' if collapsed else 'grp-open'),
        'fields': tuple((localized_field_name(field, lang) for field in fields)),
    }) for lang, name in LANGUAGE_LABELS.items()))

class RichTextInput(Input):
    input_type = 'text'
    template_name = 'forms/widgets/richtext.html'
    class Media:
        css = {
            'all': (
                '/richtext_editor_style.css',
            )
        }
        js = (
            '/richtext_editor_script.js',
        )

class ColorInput(TextInput):
    input_type = 'color'

class BannerForm(forms.ModelForm):
    class Meta:
        model = Banner
        exclude = ['subset_font']
        widgets = {
            'title': TextInput(),
            'font_color': ColorInput(),
            'shadow_color': ColorInput(),
        }

@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    form = BannerForm

    class Media:
        css = { 'all': ('admin/admin.css',) }

class MessageForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = Message
        widgets = {
            'content_type': HiddenInput(attrs={'value': 'message'}),
            'title_tc': TextInput(),
            'title_sc': TextInput(),
            'author_tc': TextInput(),
            'author_sc': TextInput(),
            'prefix_tc': TextInput(),
            'prefix_sc': TextInput(),
            'content_tc': RichTextInput(),
            'content_sc': RichTextInput(),
        }

class MessageInline(admin.StackedInline):
    model = Message
    sortable_field_name = 'position'
    fk_name = 'topic'
    extra = 0
    form = MessageForm
    show_change_link = True
    fieldsets = (
        (None, {
            'fields': ('content_type', 'position', 'enabled', 'publish_date'),
        }),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == self.sortable_field_name:
            kwargs["widget"] = HiddenInput()
        return super(MessageInline, self).formfield_for_dbfield(db_field, request, **kwargs)

class TopicForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = Topic
        widgets = {
            'content_type': HiddenInput(attrs={'value': 'topic'}),
            'title_tc': TextInput(),
            'title_sc': TextInput(),
            'author_tc': TextInput(),
            'author_sc': TextInput(),
            'closing_message_tc': RichTextInput(),
            'closing_message_sc': RichTextInput(),
            'description_tc': RichTextInput(),
            'description_sc': RichTextInput(),
            'message_author_label_tc': TextInput(),
            'message_author_label_sc': TextInput(),
            'message_author_format_tc': TextInput(),
            'message_author_format_sc': TextInput(),
        }

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    form = TopicForm
    inlines = [MessageInline]
    fieldsets = (
        (None, {
            'fields': ('content_type', 'enabled', 'publish_date', 'use_blog_layout', 'slug'),
        }),
    ) + make_multilingual_fields(
        'banner', 'title', 'author', 'message_author_label', 'message_author_format', 'description', 'closing_message',
        collapsed=True,
    )
    class Media:
        js = ('admin/buttons.js',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    form = MessageForm
    fieldsets = (
        (None, {
            'fields': ('content_type', 'topic', 'position', 'enabled', 'publish_date', 'audio_shared'),
        }),
    ) + make_multilingual_fields(
        'title', 'author', 'banner', 'prefix',
        'document', 'audio', 'content',
    )
    class Media:
        js = ('admin/buttons.js',)

class ChildMenuItemForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = ChildMenuItem
        widgets = {
            'position': HiddenInput(),
            'title_tc': TextInput(),
            'title_sc': TextInput(),
        }

class ChildMenuItemInline(admin.StackedInline):
    model = ChildMenuItem
    sortable_field_name = 'position'
    fk_name = 'parent'
    extra = 0
    form = ChildMenuItemForm
    fieldsets = (
        (None, {
            'fields': ('position', 'enabled', 'publish_date', 'page'),
        }),
    ) + make_multilingual_fields('title')

class ParentMenuItemForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = ParentMenuItem
        widgets = {
            'title_tc': TextInput(),
            'title_sc': TextInput(),
        }

@admin.register(ParentMenuItem)
class ParentMenuItemAdmin(admin.ModelAdmin):
    form = ParentMenuItemForm
    inlines = [ChildMenuItemInline]
    fieldsets = (
        (None, {
            'fields': ('position', 'enabled', 'publish_date', 'page'),
        }),
    ) + make_multilingual_fields('title')

    class Media:
        css = { 'all': ('admin/admin.css',) }

class HomeBannerForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = HomeBanner
        widgets = {
            'position': HiddenInput(),
        }

class HomeBannerInline(admin.StackedInline):
    model = HomeBanner
    sortable_field_name = 'position'
    fk_name = 'site_language'
    extra = 0
    form = HomeBannerForm
    fieldsets = (
        (None, {
            'fields': ('position', 'publish_date', 'banner', 'page'),
        }),
    )

class PromotionForm(forms.ModelForm):
    class Meta:
        exclude = []
        model = Promotion
        widgets = {
            'position': HiddenInput(),
            'alt': TextInput(),
            'title': TextInput(),
        }

class PromotionInline(admin.StackedInline):
    model = Promotion
    sortable_field_name = 'position'
    fk_name = 'site_language'
    extra = 0
    form = PromotionForm
    fieldsets = (
        (None, {
            'fields': ('position', 'publish_date', 'title', 'description', 'image', 'alt', 'page'),
        }),
    )

@admin.register(SiteLanguage)
class SiteLanguageAdmin(admin.ModelAdmin):
    inlines = [HomeBannerInline, PromotionInline]
    exclude = ['code']

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    class Media:
        css = { 'all': ('admin/admin.css',) }

import apps.contact.admin  # noqa: E402,F401
