from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("to_number", "provider", "status", "created_at")
    list_filter = ("provider", "status")
    search_fields = ("to_number", "body")
