import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Crown, Loader2, Send, Sparkles, Trash2 } from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  PageHeader,
  Pill,
  SetupCard,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { haptic } from "../services/telegram";
import { formatTime } from "../utils/format";

const QUICK_PROMPTS = [
  "Bugun nima yesam bo‘ladi?",
  "Ozish uchun nima qilishim kerak?",
  "Bugun qancha kaloriya iste’mol qildim?",
  "Kechki ovqatga nima tavsiya qilasan?",
];

export default function Assistant() {
  const navigate = useNavigate();
  const { show } = useToast();
  const status = useApi("/ai/status/");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const endRef = useRef(null);

  const available = status.data?.available;
  const configured = status.data?.configured;

  useEffect(() => {
    if (!available) return;
    api("/ai/history/")
      .then((data) => setMessages(data.messages || []))
      .catch(() => {});
  }, [available]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const send = async (text) => {
    const value = (text ?? input).trim();
    if (!value || sending) return;
    setError("");
    setInput("");
    const optimistic = {
      id: `local-${Date.now()}`,
      role: "user",
      content: value,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, optimistic]);
    setSending(true);
    try {
      const response = await api("/ai/chat/", {
        method: "POST",
        body: { message: value },
      });
      setMessages((prev) => [
        ...prev,
        {
          id: `reply-${Date.now()}`,
          role: "assistant",
          content: response.reply,
          created_at: new Date().toISOString(),
        },
      ]);
      haptic("success");
    } catch (err) {
      setError(err.message);
      setMessages((prev) => prev.filter((item) => item.id !== optimistic.id));
      haptic("error");
    } finally {
      setSending(false);
    }
  };

  const clearHistory = async () => {
    try {
      await api("/ai/history/", { method: "DELETE" });
      setMessages([]);
      show("Suhbat tarixi tozalandi");
    } catch (err) {
      show(err.message, "error");
    }
  };

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="AI yordamchi"
        subtitle={
          status.data
            ? `Bugun: ${status.data.usage.used} / ${status.data.usage.limit || "—"} xabar`
            : "Premium imkoniyat"
        }
        back={() => navigate("/")}
        action={
          <Pill tone={available ? "green" : "muted"}>
            {available ? status.data?.plan_code?.toUpperCase() : "PRO"}
          </Pill>
        }
      />

      {status.loading && <Skeleton className="h-64 w-full" />}

      {!status.loading && status.error && (
        <Card>
          <ErrorNote>{status.error.message}</ErrorNote>
        </Card>
      )}

      {!status.loading && status.data && !available && (
        <div className="space-y-3">
          <Card className="border-forest/10 bg-gradient-to-br from-forest to-[#0C3B20] text-white">
            <div className="flex items-start justify-between">
              <span className="grid h-12 w-12 place-items-center rounded-2xl bg-white/15 text-amber-300">
                <Crown size={22} />
              </span>
              <Pill tone="amber">PRO / PRO+</Pill>
            </div>
            <h2 className="mt-4 text-[21px] font-extrabold leading-tight">AI shaxsiy suhbat</h2>
            <p className="mt-1 text-[12px] leading-relaxed text-white/70">
              Profilingiz va bugungi ma’lumotlaringiz asosida o‘zbek tilida maslahat olting.
            </p>
            <ul className="mt-3 space-y-1.5 text-[11.5px] text-white/85">
              <li>• Kaloriya va ovqatlanish bo‘yicha savollar</li>
              <li>• Mashq va uyqu bo‘yicha tavsiyalar</li>
              <li>• Kunlik limit: PRO 50, PRO+ 200 xabar</li>
            </ul>
            <Button variant="white" className="mt-4 w-full" onClick={() => navigate("/premium")}>
              Premium olish
            </Button>
          </Card>
          <Card>
            <p className="text-[12px] leading-relaxed text-muted">
              AI yordamchi tibbiy tashxis qo‘ymaydi va shifokor o‘rnini bosmaydi. Jiddiy
              belgilar bo‘lsa, shifokorga murojaat qiling.
            </p>
          </Card>
        </div>
      )}

      {!status.loading && status.data && available && !configured && (
        <SetupCard
          steps={[
            "backend/.env faylida AI_API_KEY kiriting.",
            "AI_BASE_URL va AI_CHAT_MODEL ni tekshiring.",
            "Serverni qayta ishga tushiring.",
          ]}
        >
          AI suhbat yordamchisi tarifingizda mavjud, lekin serverda AI kaliti hali sozlanmagan.
        </SetupCard>
      )}

      {available && configured && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-semibold text-muted">
              {status.data?.usage?.remaining} xabar qoldi
            </span>
            {messages.length > 0 && (
              <button
                type="button"
                onClick={clearHistory}
                className="flex items-center gap-1 text-[11px] font-semibold text-muted"
              >
                <Trash2 size={12} /> Tozalash
              </button>
            )}
          </div>

          <div className="space-y-2.5 pb-24">
            {messages.length === 0 && (
              <Card className="text-center">
                <span className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-green-soft text-green-dark">
                  <Sparkles size={22} />
                </span>
                <p className="mt-2 text-[14px] font-extrabold text-ink">Savolingizni yozing</p>
                <p className="mt-1 text-[11.5px] leading-relaxed text-muted">
                  Men sizning profilingiz, bugungi kaloriya, suv, uyqu va mashq
                  ma’lumotlaringizni ko‘raman.
                </p>
              </Card>
            )}

            {messages.map((message) => {
              const mine = message.role === "user";
              return (
                <div key={message.id} className={cx("flex", mine ? "justify-end" : "justify-start")}>
                  <div
                    className={cx(
                      "max-w-[85%] px-4 py-2.5 text-[12.5px] leading-relaxed shadow-soft",
                      mine
                        ? "rounded-3xl rounded-br-lg bg-gradient-to-b from-[#1FB257] to-green-dark text-white"
                        : "rounded-3xl rounded-bl-lg border border-white bg-white text-ink"
                    )}
                  >
                    <p className="whitespace-pre-line">{message.content}</p>
                    <p className={cx("mt-1 text-[9px]", mine ? "text-white/60" : "text-muted")}>
                      {formatTime(message.created_at)}
                    </p>
                  </div>
                </div>
              );
            })}

            {sending && (
              <div className="flex justify-start">
                <div className="flex items-center gap-2 rounded-3xl rounded-bl-lg bg-white px-4 py-3 shadow-soft">
                  <Loader2 size={14} className="animate-spin text-green" />
                  <span className="text-[11.5px] text-muted">Yozmoqda...</span>
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {error && <ErrorNote>{error}</ErrorNote>}

          {messages.length === 0 && (
            <div className="no-scrollbar -mx-1 flex gap-2 overflow-x-auto px-1 pb-2">
              {QUICK_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => send(prompt)}
                  className="tap shrink-0 rounded-full border border-line bg-white px-3.5 py-2 text-[11px] font-semibold text-ink shadow-soft"
                >
                  {prompt}
                </button>
              ))}
            </div>
          )}

          <div className="fixed inset-x-0 bottom-[92px] z-40 flex justify-center px-5">
            <div className="w-full max-w-[480px]">
              <form
                onSubmit={(event) => {
                  event.preventDefault();
                  send();
                }}
                className="flex items-center gap-2 rounded-3xl border border-white bg-white/95 p-2 shadow-card backdrop-blur-xl"
              >
                <input
                  className="min-w-0 flex-1 bg-transparent px-3 text-[13px] outline-none placeholder:text-muted/70"
                  placeholder="Savolingizni yozing..."
                  value={input}
                  onChange={(event) => setInput(event.target.value)}
                  maxLength={1500}
                />
                <button
                  type="submit"
                  disabled={!input.trim() || sending}
                  className="tap grid h-10 w-10 shrink-0 place-items-center rounded-full bg-gradient-to-b from-[#1FB257] to-green-dark text-white disabled:opacity-50"
                  aria-label="Yuborish"
                >
                  <Send size={17} />
                </button>
              </form>
              <p className="mt-1 text-center text-[9px] text-muted">
                AI maslahati tibbiy tashxis emas.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
