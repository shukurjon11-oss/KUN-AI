"""Food photo analysis on top of the shared AI client.

The prompt requests strict JSON so the result can be saved and edited.
"""
import base64
import json
import re

from common.ai import chat_completion
from django.conf import settings

SYSTEM_PROMPT = """Sen Kun AI platformasining oziq-ovqat tahlilchisisan.
Foydalanuvchi O‘zbekistonda yashaydi, shuning uchun milliy taomlarni ham taniysan
(osh, somsa, lagman, manti, norin, shashlik, xonim, non va boshqalar).

Vazifang: rasmdagi taomni aniqlash va taxminiy ozuqaviy qiymatini berish.

Faqat quyidagi JSON obyektni qaytar, boshqa matn yozma:
{
  "dish_name": "taom nomi o‘zbek tilida",
  "items": [{"name": "tarkib", "grams": 0}],
  "portion_grams": 0,
  "calories": 0,
  "protein_g": 0,
  "fat_g": 0,
  "carbs_g": 0,
  "confidence": 0.0,
  "advice": "o‘zbek tilida qisqa tavsiya",
  "clarifying_question": "aniqlashtirish savoli yoki bo‘sh matn"
}

Qoidalar:
- Qiymatlar butun yoki bir xonali kasr son bo‘lsin, birlik yozilmasin.
- confidence 0 dan 1 gacha: rasm aniq va taom tanish bo‘lsa yuqori.
- Porsiya hajmi noaniq bo‘lsa confidence ni pasaytir va clarifying_question ber.
- Tibbiy tashxis qo‘yma, faqat ozuqaviy ma’lumot va umumiy tavsiya ber.
- advice qisqa (1-2 gap) va faqat o‘zbek tilida bo‘lsin.
"""


def _extract_json(text: str) -> dict:
    if not text:
        raise ValueError("empty")
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _number(value, default=0.0):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"\d+(?:[.,]\d+)?", value)
        if match:
            return float(match.group(0).replace(",", "."))
    return float(default)


def _clamp(value, low, high):
    return max(low, min(high, value))


def _fallback_advice(protein, carbs, fat) -> str:
    parts = []
    if protein >= 20:
        parts.append("Taomingizda oqsil yetarli.")
    else:
        parts.append("Oqsil miqdori kam — tuxum, tvorog yoki tovuq go‘shti qo‘shish mumkin.")
    if carbs >= 60:
        parts.append("Uglevod ko‘p, porsiyani kichraytirish tavsiya etiladi.")
    parts.append("Kun davomida sabzavot va meva iste’mol qilishni unutmang.")
    return " ".join(parts)


def normalize_result(raw: dict) -> dict:
    dish_name = str(raw.get("dish_name") or raw.get("name") or "").strip()[:200]
    if not dish_name:
        raise ValueError("dish_name missing")

    calories = int(_clamp(_number(raw.get("calories"), 0), 0, 5000))
    protein = round(_clamp(_number(raw.get("protein_g"), 0), 0, 500), 1)
    fat = round(_clamp(_number(raw.get("fat_g"), 0), 0, 500), 1)
    carbs = round(_clamp(_number(raw.get("carbs_g"), 0), 0, 500), 1)
    if calories == 0 and (protein + fat + carbs) == 0:
        raise ValueError("nutrition values missing")

    confidence = _clamp(_number(raw.get("confidence"), 0.5), 0.0, 1.0)
    portion = int(_clamp(_number(raw.get("portion_grams"), 0), 0, 3000))

    items = []
    for item in raw.get("items") or []:
        if isinstance(item, dict) and item.get("name"):
            items.append(
                {
                    "name": str(item["name"])[:80],
                    "grams": int(_clamp(_number(item.get("grams"), 0), 0, 3000)),
                }
            )

    advice = str(raw.get("advice") or "").strip()
    if not advice:
        advice = _fallback_advice(protein, carbs, fat)

    question = str(raw.get("clarifying_question") or "").strip()
    needs_clarification = confidence < 0.55 or portion == 0
    if needs_clarification and not question:
        question = "Porsiya hajmini aniqlashtira olasizmi? Taxminan necha gramm?"

    return {
        "dish_name": dish_name,
        "items": items[:10],
        "portion_grams": portion,
        "calories": calories,
        "protein_g": protein,
        "fat_g": fat,
        "carbs_g": carbs,
        "confidence": round(confidence, 2),
        "needs_clarification": needs_clarification,
        "clarifying_question": question,
        "advice": advice,
        "is_estimate": True,
    }


def analyze_food_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    encoded = base64.b64encode(image_bytes).decode("ascii")
    result = chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Bu rasmda qanday taom bor? Faqat JSON qaytar.",
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{encoded}"},
                    },
                ],
            },
        ],
        model=settings.AI_VISION_MODEL,
        temperature=0.2,
        max_tokens=700,
        response_format={"type": "json_object"},
    )

    try:
        parsed = _extract_json(result["text"])
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("AI javobi JSON formatida emas.") from exc

    normalized = normalize_result(parsed)
    normalized["provider"] = f"{settings.AI_PROVIDER}:{result['model']}"
    normalized["tokens_used"] = result["total_tokens"]
    return normalized
