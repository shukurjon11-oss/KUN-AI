from django.contrib import admin

from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "short_content", "tokens_used", "created_at")
    list_filter = ("role", "created_at")
    search_fields = ("user__first_name", "user__last_name", "content")
    date_hierarchy = "created_at"

    @admin.display(description="Xabar")
    def short_content(self, obj):
        return obj.content[:80]
