from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.ai import AINotConfigured, AIProviderError, chat_completion, is_configured
from common.permissions import IsNotBlocked
from subscriptions.services import chat_usage, enforce_chat_access, get_plan_for_user

from .models import ChatMessage
from .services import SYSTEM_PROMPT, build_context


class ChatInputSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=1500, trim_whitespace=True)

    def validate_message(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Xabar juda qisqa.")
        return value.strip()


class ChatView(APIView):
    permission_classes = [IsNotBlocked]
    throttle_scope = "chat"

    def post(self, request):
        serializer = ChatInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usage = enforce_chat_access(request.user)

        if not is_configured():
            return Response(
                {
                    "detail": "AI suhbat yordamchisi hali sozlanmagan: AI_API_KEY ni backend/.env ga qo‘shing.",
                    "setup_required": True,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        message = serializer.validated_data["message"]
        history = list(
            ChatMessage.objects.filter(user=request.user).order_by("-created_at")[:6]
        )[::-1]

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.append({"role": "system", "content": build_context(request.user)})
        for item in history:
            messages.append({"role": item.role, "content": item.content})
        messages.append({"role": "user", "content": message})

        try:
            result = chat_completion(
                messages=messages, temperature=0.4, max_tokens=500
            )
        except AINotConfigured:
            return Response(
                {"detail": "AI kaliti sozlanmagan.", "setup_required": True},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except AIProviderError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        ChatMessage.objects.create(
            user=request.user, role=ChatMessage.ROLE_USER, content=message
        )
        assistant_message = ChatMessage.objects.create(
            user=request.user,
            role=ChatMessage.ROLE_ASSISTANT,
            content=result["text"].strip(),
            tokens_used=result["total_tokens"],
        )

        plan = get_plan_for_user(request.user)
        return Response(
            {
                "reply": assistant_message.content,
                "created_at": assistant_message.created_at,
                "usage": chat_usage(request.user),
                "plan_code": plan.code,
                "disclaimer": "AI maslahati tibbiy tashxis emas. Sog‘lig‘ingiz xavf ostida bo‘lsa, shifokorga murojaat qiling.",
            }
        )


class ChatHistoryView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        enforce_chat_access(request.user)
        messages = ChatMessage.objects.filter(user=request.user).order_by("-created_at")[:50]
        return Response(
            {
                "messages": [
                    {
                        "id": item.id,
                        "role": item.role,
                        "content": item.content,
                        "created_at": item.created_at,
                    }
                    for item in reversed(messages)
                ],
                "usage": chat_usage(request.user),
            }
        )

    def delete(self, request):
        enforce_chat_access(request.user)
        ChatMessage.objects.filter(user=request.user).delete()
        return Response({"detail": "Suhbat tarixi tozalandi."})


class ChatStatusView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        plan = get_plan_for_user(request.user)
        usage = chat_usage(request.user)
        return Response(
            {
                "available": plan.has_ai_chat,
                "configured": is_configured(),
                "plan_code": plan.code,
                "usage": usage,
                "server_time": timezone.now(),
            }
        )
