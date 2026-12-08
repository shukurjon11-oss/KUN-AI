from django.conf import settings
from django.db import models


class ChatMessage(models.Model):
    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"
    ROLE_CHOICES = [(ROLE_USER, "Foydalanuvchi"), (ROLE_ASSISTANT, "Yordamchi")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_messages"
    )
    role = models.CharField("Rol", max_length=10, choices=ROLE_CHOICES)
    content = models.TextField("Xabar")
    tokens_used = models.PositiveIntegerField("Token", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "AI xabari"
        verbose_name_plural = "AI xabarlari"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user} — {self.role}: {self.content[:40]}"
