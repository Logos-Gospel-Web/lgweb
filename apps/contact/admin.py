from django.contrib import admin

from apps.contact.models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    fields = ['name', 'email', 'comment', 'submitted_at', 'language', 'ip_address']
    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    class Media:
        css = { 'all': ('admin/admin.css',) }
