import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  BellRing,
  CheckCheck,
  ChevronRight,
  Clock,
  Droplet,
  Dumbbell,
  ExternalLink,
  Info,
  Lightbulb,
  Moon,
  PauseCircle,
  Scale,
  Send,
  ShieldCheck,
  Sparkles,
  Timer,
  UtensilsCrossed,
} from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  PageHeader,
  Pill,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { haptic } from "../services/telegram";

const ICONS = {
  water: Droplet,
  meal: UtensilsCrossed,
  workout: Dumbbell,
  sleep: Moon,
  tip: Lightbulb,
  weight: Scale,
  daily: BarChart3,
  weekly: Activity,
  broadcast: Bell,
};

const WEEKDAYS = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"];

function hhmm(value) {
  return value ? String(value).slice(0, 5) : "";
}

function relativeTime(iso, now) {
  if (!iso) return "";
  const target = new Date(iso).getTime();
  const diff = Math.round((target - now) / 60000);
  if (diff <= 0) return "hozir";
  if (diff < 60) return `${diff} daqiqadan keyin`;
  const hours = Math.floor(diff / 60);
  const minutes = diff % 60;
  if (hours < 24) return minutes ? `${hours} soat ${minutes} daqiqadan keyin` : `${hours} soatdan keyin`;
  return `${Math.round(hours / 24)} kundan keyin`;
}

function ago(iso) {
  const diff = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (diff < 1) return "hozir";
  if (diff < 60) return `${diff} daqiqa oldin`;
  if (diff < 60 * 24) return `${Math.round(diff / 60)} soat oldin`;
  return `${Math.round(diff / 1440)} kun oldin`;
}

function Switch({ checked, onChange, label }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      onClick={() => {
        haptic("light");
        onChange(!checked);
      }}
      className={cx(
        "tap relative h-[26px] w-[46px] shrink-0 rounded-full transition-colors duration-200",
        checked ? "bg-gradient-to-r from-[#22C55E] to-green-dark" : "bg-line"
      )}
    >
      <span
        className={cx(
          "absolute top-[3px] h-5 w-5 rounded-full bg-white shadow transition-all duration-200",
          checked ? "left-[23px]" : "left-[3px]"
        )}
      />
    </button>
  );
}

function ToggleRow({ icon: Icon, tone, title, subtitle, checked, onChange, children }) {
  const tones = {
    blue: "bg-sky-50 text-sky-500",
    green: "bg-green-soft text-green-dark",
    purple: "bg-violet-50 text-violet-500",
    amber: "bg-amber-50 text-amber-500",
    rose: "bg-rose-50 text-rose-500",
  };
  return (
    <div className="py-3">
      <div className="flex items-center gap-3">
        <span className={cx("grid h-10 w-10 shrink-0 place-items-center rounded-2xl", tones[tone] || tones.green)}>
          <Icon size={18} strokeWidth={2.2} />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-[13px] font-extrabold text-ink">{title}</p>
          {subtitle && <p className="text-[11px] leading-snug text-muted">{subtitle}</p>}
        </div>
        <Switch checked={checked} onChange={onChange} label={title} />
      </div>
      {checked && children && <div className="mt-3 pl-[52px]">{children}</div>}
    </div>
  );
}

function TimeField({ label, value, onChange }) {
  return (
    <label className="flex flex-1 flex-col gap-1">
      <span className="text-[10.5px] font-semibold uppercase tracking-wide text-muted">{label}</span>
      <input
        type="time"
        value={hhmm(value)}
        onChange={(event) => onChange(event.target.value)}
        className="w-full rounded-xl border border-line bg-canvas px-2.5 py-2 text-[13px] font-bold text-ink outline-none focus:border-green focus:bg-white focus:ring-4 focus:ring-green/10"
      />
    </label>
  );
}

export default function Reminders() {
  const navigate = useNavigate();
  const { show } = useToast();
  const { data, loading, error, reload } = useApi("/notifications/overview/");
  const [local, setLocal] = useState(null);
  const [busy, setBusy] = useState("");
  const [now, setNow] = useState(Date.now());

  useEffect(() => {
    if (data?.settings) setLocal(data.settings);
  }, [data]);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 30000);
    return () => window.clearInterval(timer);
  }, []);

  const patch = async (key, value) => {
    setLocal((prev) => ({ ...prev, [key]: value }));
    try {
      const updated = await api("/notifications/settings/", {
        method: "PATCH",
        body: { [key]: value },
      });
      setLocal(updated);
    } catch (err) {
      show(err.message, "error");
      reload();
    }
  };

  const runTest = async () => {
    setBusy("test");
    try {
      const result = await api("/notifications/test/", { method: "POST" });
      haptic("success");
      show(result.detail);
    } catch (err) {
      show(err.message, "error");
    } finally {
      setBusy("");
    }
  };

  const snooze = async (minutes) => {
    setBusy("snooze");
    try {
      const result = await api("/notifications/snooze/", { method: "POST", body: { minutes } });
      show(result.detail);
      reload();
    } catch (err) {
      show(err.message, "error");
    } finally {
      setBusy("");
    }
  };

  const markRead = async () => {
    try {
      await api("/notifications/inbox/read/", { method: "POST" });
      reload();
    } catch (err) {
      show(err.message, "error");
    }
  };

  const next = data?.next;
  const timeline = data?.timeline || [];
  const recent = data?.recent || [];
  const botLink = data?.bot_username ? `https://t.me/${data.bot_username}` : null;

  const heroStats = useMemo(
    () => [
      {
        label: "Keyingi eslatma",
        value: next ? next.time : "—",
        note: next ? relativeTime(next.at, now) : "Jadval bo‘sh",
      },
      {
        label: "Tinch soatlar",
        value: local?.quiet_hours_enabled ? `${hhmm(local.quiet_start)}–${hhmm(local.quiet_end)}` : "O‘chiq",
        note: local?.smart_enabled ? "Aqlli rejim yoqilgan" : "Oddiy rejim",
      },
      {
        label: "Bugun",
        value: data?.today ? `${data.today.water_ml}/${data.today.goal_ml}` : "—",
        note: "ml suv",
      },
    ],
    [next, now, local?.quiet_hours_enabled, local?.quiet_start, local?.quiet_end, local?.smart_enabled, data?.today]
  );

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Eslatmalar markazi"
        subtitle="Hamma narsa aynan vaqtida"
        back={() => navigate("/")}
        action={
          <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-forest shadow-soft">
            <BellRing size={18} />
          </span>
        }
      />

      {loading && !data && (
        <div className="space-y-3">
          <Skeleton className="h-44 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      )}

      {error && !data && <ErrorNote>{error.message}</ErrorNote>}

      {data && local && (
        <div className="space-y-4">
          {/* Holat kartasi */}
          <div className="relative overflow-hidden rounded-[28px] bg-gradient-to-br from-forest via-[#0F4A29] to-[#0A3A1F] p-5 text-white shadow-card">
            <div className="pointer-events-none absolute -right-10 -top-12 h-40 w-40 rounded-full bg-green/20 blur-2xl" />
            <div className="pointer-events-none absolute -bottom-16 -left-10 h-40 w-40 rounded-full bg-[#22C55E]/20 blur-2xl" />
            <div className="relative flex items-start gap-3">
              <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-white/12 ring-1 ring-white/20">
                <BellRing size={22} />
              </span>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span
                    className={cx(
                      "h-2 w-2 rounded-full",
                      data.telegram_connected ? "animate-pulse-soft bg-[#7ED957]" : "bg-amber-400"
                    )}
                  />
                  <p className="text-[11px] font-bold uppercase tracking-wider text-white/70">
                    {data.telegram_connected ? "Telegram ulangan" : "Telegram ulanmagan"}
                  </p>
                </div>
                <p className="mt-1 text-[17px] font-extrabold leading-snug">
                  {data.telegram_connected
                    ? "Eslatmalar to‘g‘ridan-to‘g‘ri Telegramga keladi"
                    : "Botni ulash uchun @KunAIuz_bot ni oching"}
                </p>
                <p className="mt-1 text-[11.5px] leading-relaxed text-white/65">
                  {data.telegram_connected
                    ? `Suv, ovqat, mashq, uyqu va hisobotlar — ${local.smart_enabled ? "aqlli rejimda" : "jadval bo‘yicha"}.`
                    : "Ro‘yxatdan o‘tganingizdan so‘ng barcha eslatmalar avtomatik faollashadi."}
                </p>
              </div>
            </div>

            <div className="relative mt-4 grid grid-cols-3 divide-x divide-white/10 rounded-2xl bg-white/8 py-3 ring-1 ring-white/10">
              {heroStats.map((stat) => (
                <div key={stat.label} className="px-2 text-center">
                  <p className="text-[13px] font-extrabold">{stat.value}</p>
                  <p className="mt-0.5 text-[9.5px] font-semibold text-white/60">{stat.label}</p>
                  <p className="mt-0.5 truncate text-[9px] text-white/40">{stat.note}</p>
                </div>
              ))}
            </div>

            <div className="relative mt-3 flex gap-2">
              {botLink ? (
                <a
                  href={botLink}
                  target="_blank"
                  rel="noreferrer"
                  className="tap flex flex-1 items-center justify-center gap-1.5 rounded-2xl bg-white py-2.5 text-[12px] font-extrabold text-forest"
                >
                  <Send size={14} /> Botni ochish <ExternalLink size={12} className="opacity-60" />
                </a>
              ) : null}
              <button
                type="button"
                onClick={runTest}
                disabled={busy === "test"}
                className="tap flex flex-1 items-center justify-center gap-1.5 rounded-2xl bg-white/12 py-2.5 text-[12px] font-extrabold text-white ring-1 ring-white/20 disabled:opacity-60"
              >
                <Bell size={14} /> {busy === "test" ? "Yuborilmoqda..." : "Sinov xabari"}
              </button>
            </div>
          </div>

          {!data.telegram_connected && (
            <div className="flex items-start gap-2.5 rounded-3xl border border-amber-100 bg-amber-50/80 px-4 py-3.5">
              <Info size={16} className="mt-0.5 shrink-0 text-amber-600" />
              <p className="text-[11.5px] leading-relaxed text-amber-800">
                Telegram akkauntini ulash uchun{" "}
                {botLink ? (
                  <a href={botLink} target="_blank" rel="noreferrer" className="font-extrabold underline">
                    @{data.bot_username}
                  </a>
                ) : (
                  "botni"
                )}{" "}
                ochib <b>/start</b> yuboring. Mini App orqali kirgan foydalanuvchida bu avtomatik bo‘ladi.
              </p>
            </div>
          )}

          {/* Keyingi eslatma */}
          {next && (
            <Card className="flex items-center gap-3.5">
              <span className="grid h-14 w-14 shrink-0 place-items-center rounded-3xl bg-green-soft text-green-dark">
                <Timer size={24} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-[10.5px] font-bold uppercase tracking-wider text-muted">Keyingi eslatma</p>
                <div className="mt-0.5 flex items-baseline gap-2">
                  <p className="text-[20px] font-extrabold leading-none text-ink">{next.time}</p>
                  <p className="truncate text-[12.5px] font-bold text-forest">{next.title}</p>
                </div>
                <p className="mt-1 text-[11px] text-muted">{relativeTime(next.at, now)}</p>
              </div>
              <button
                type="button"
                onClick={() => snooze(60)}
                disabled={busy === "snooze"}
                className="tap flex flex-col items-center gap-1 rounded-2xl bg-canvas px-3 py-2 text-[9.5px] font-bold text-muted"
              >
                <PauseCircle size={16} />
                1 soat
              </button>
            </Card>
          )}

          {data.quiet && (
            <div className="flex items-center gap-2 rounded-2xl bg-violet-50 px-4 py-2.5 text-[11.5px] font-semibold text-violet-600">
              <Moon size={14} /> Hozir tinch soatlar — faqat shoshilinch bo‘lmagan xabarlar kechiktirilmoqda.
            </div>
          )}

          {/* Bugungi jadval */}
          <div>
            <div className="mb-2 flex items-center justify-between">
              <h2 className="text-[16px] font-extrabold text-ink">Bugungi jadval</h2>
              <Pill tone="muted">{timeline.length} ta eslatma</Pill>
            </div>
            <Card className="p-4">
              {timeline.length === 0 ? (
                <p className="py-2 text-center text-[12px] text-muted">Barcha eslatmalar o‘chirilgan.</p>
              ) : (
                <ol className="relative space-y-3 before:absolute before:bottom-2 before:left-[19px] before:top-2 before:w-px before:bg-line">
                  {timeline.map((item, index) => {
                    const Icon = ICONS[item.icon] || Bell;
                    const isNext = index === 0;
                    return (
                      <li key={item.key} className="relative flex items-center gap-3">
                        <span
                          className={cx(
                            "relative z-10 grid h-10 w-10 shrink-0 place-items-center rounded-2xl ring-4 ring-white",
                            isNext ? "bg-forest text-white" : "bg-green-soft text-green-dark"
                          )}
                        >
                          <Icon size={17} />
                        </span>
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-[12.5px] font-bold text-ink">{item.title}</p>
                          <p className="truncate text-[10.5px] text-muted">{item.detail}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-[12.5px] font-extrabold text-forest">{item.time}</p>
                          {isNext && <p className="text-[9.5px] font-bold text-amber-500">keyingi</p>}
                        </div>
                      </li>
                    );
                  })}
                </ol>
              )}
            </Card>
          </div>

          {/* Suv */}
          <div>
            <h2 className="mb-2 text-[16px] font-extrabold text-ink">Bo‘limlar</h2>
            <Card className="divide-y divide-line/60 px-4 py-1">
              <ToggleRow
                icon={Droplet}
                tone="blue"
                title="Suv"
                subtitle={`Har ${local.water_interval_minutes} daqiqada, ${hhmm(local.water_start)}–${hhmm(local.water_end)}`}
                checked={local.water_enabled}
                onChange={(value) => patch("water_enabled", value)}
              >
                <div className="space-y-2.5">
                  <div className="flex gap-2">
                    <TimeField label="Boshlanish" value={local.water_start} onChange={(v) => patch("water_start", v)} />
                    <TimeField label="Tugash" value={local.water_end} onChange={(v) => patch("water_end", v)} />
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {[
                      { value: 60, label: "1 soat" },
                      { value: 90, label: "1,5 soat" },
                      { value: 120, label: "2 soat" },
                      { value: 180, label: "3 soat" },
                      { value: 240, label: "4 soat" },
                    ].map((option) => (
                      <button
                        key={option.value}
                        type="button"
                        onClick={() => patch("water_interval_minutes", option.value)}
                        className={cx(
                          "tap rounded-full px-3 py-1.5 text-[10.5px] font-bold",
                          local.water_interval_minutes === option.value
                            ? "bg-forest text-white"
                            : "bg-canvas text-muted"
                        )}
                      >
                        {option.label}
                      </button>
                    ))}
                  </div>
                </div>
              </ToggleRow>

              <ToggleRow
                icon={UtensilsCrossed}
                tone="amber"
                title="Ovqatlanish"
                subtitle="Nonushta, tushlik va kechki ovqat"
                checked={local.meals_enabled}
                onChange={(value) => patch("meals_enabled", value)}
              >
                <div className="flex gap-2">
                  <TimeField label="Nonushta" value={local.breakfast_time} onChange={(v) => patch("breakfast_time", v)} />
                  <TimeField label="Tushlik" value={local.lunch_time} onChange={(v) => patch("lunch_time", v)} />
                  <TimeField label="Kechki" value={local.dinner_time} onChange={(v) => patch("dinner_time", v)} />
                </div>
              </ToggleRow>

              <ToggleRow
                icon={Dumbbell}
                tone="green"
                title="Mashq"
                subtitle="Har kuni harakat vaqti"
                checked={local.workout_enabled}
                onChange={(value) => patch("workout_enabled", value)}
              >
                <TimeField label="Mashq vaqti" value={local.workout_time} onChange={(v) => patch("workout_time", v)} />
              </ToggleRow>

              <ToggleRow
                icon={Moon}
                tone="purple"
                title="Uyqu"
                subtitle="Uxlashdan oldin tayyorgarlik"
                checked={local.sleep_enabled}
                onChange={(value) => patch("sleep_enabled", value)}
              >
                <TimeField label="Uxlash vaqti" value={local.sleep_time} onChange={(v) => patch("sleep_time", v)} />
              </ToggleRow>

              <ToggleRow
                icon={Lightbulb}
                tone="amber"
                title="Kunlik maslahat"
                subtitle="Foydali odat haqida qisqa eslatma"
                checked={local.tips_enabled}
                onChange={(value) => patch("tips_enabled", value)}
              >
                <TimeField label="Vaqt" value={local.tip_time} onChange={(v) => patch("tip_time", v)} />
              </ToggleRow>

              <ToggleRow
                icon={Scale}
                tone="rose"
                title="Vazn o‘lchovi"
                subtitle="Haftada bir marta, bir xil sharoitda"
                checked={local.weight_enabled}
                onChange={(value) => patch("weight_enabled", value)}
              >
                <div className="flex gap-2">
                  <label className="flex flex-1 flex-col gap-1">
                    <span className="text-[10.5px] font-semibold uppercase tracking-wide text-muted">Kun</span>
                    <select
                      className="w-full rounded-xl border border-line bg-canvas px-2.5 py-2 text-[13px] font-bold text-ink outline-none focus:border-green focus:bg-white"
                      value={local.weight_day}
                      onChange={(event) => patch("weight_day", Number(event.target.value))}
                    >
                      {WEEKDAYS.map((day, index) => (
                        <option key={day} value={index}>
                          {day}
                        </option>
                      ))}
                    </select>
                  </label>
                  <TimeField label="Vaqt" value={local.weight_time} onChange={(v) => patch("weight_time", v)} />
                </div>
              </ToggleRow>
            </Card>
          </div>

          {/* Hisobotlar */}
          <div>
            <h2 className="mb-2 text-[16px] font-extrabold text-ink">Hisobotlar</h2>
            <Card className="divide-y divide-line/60 px-4 py-1">
              <ToggleRow
                icon={BarChart3}
                tone="green"
                title="Kunlik hisobot"
                subtitle="Kaloriya, suv, qadam va uyqu yakuni"
                checked={local.daily_report_enabled}
                onChange={(value) => patch("daily_report_enabled", value)}
              >
                <TimeField label="Yuborish vaqti" value={local.daily_report_time} onChange={(v) => patch("daily_report_time", v)} />
              </ToggleRow>
              <ToggleRow
                icon={Activity}
                tone="blue"
                title="Haftalik hisobot"
                subtitle="Haftalik dinamika va o‘rtacha natija"
                checked={local.weekly_report_enabled}
                onChange={(value) => patch("weekly_report_enabled", value)}
              >
                <div className="flex gap-2">
                  <label className="flex flex-1 flex-col gap-1">
                    <span className="text-[10.5px] font-semibold uppercase tracking-wide text-muted">Kun</span>
                    <select
                      className="w-full rounded-xl border border-line bg-canvas px-2.5 py-2 text-[13px] font-bold text-ink outline-none focus:border-green focus:bg-white"
                      value={local.weekly_report_day}
                      onChange={(event) => patch("weekly_report_day", Number(event.target.value))}
                    >
                      {WEEKDAYS.map((day, index) => (
                        <option key={day} value={index}>
                          {day}
                        </option>
                      ))}
                    </select>
                  </label>
                  <TimeField label="Vaqt" value={local.weekly_report_time} onChange={(v) => patch("weekly_report_time", v)} />
                </div>
              </ToggleRow>
            </Card>
          </div>

          {/* Aqlli rejim va tinch soatlar */}
          <div>
            <h2 className="mb-2 text-[16px] font-extrabold text-ink">Aqlli sozlamalar</h2>
            <Card className="divide-y divide-line/60 px-4 py-1">
              <ToggleRow
                icon={Sparkles}
                tone="green"
                title="Aqlli rejim"
                subtitle="Orqada qolsangiz qo‘shimcha turtki, oldinda bo‘lsangiz jimlik"
                checked={local.smart_enabled}
                onChange={(value) => patch("smart_enabled", value)}
              />
              <ToggleRow
                icon={Moon}
                tone="purple"
                title="Tinch soatlar"
                subtitle="Bu vaqtda suv, ovqat va mashq eslatilmaydi"
                checked={local.quiet_hours_enabled}
                onChange={(value) => patch("quiet_hours_enabled", value)}
              >
                <div className="flex gap-2">
                  <TimeField label="Boshlanish" value={local.quiet_start} onChange={(v) => patch("quiet_start", v)} />
                  <TimeField label="Tugash" value={local.quiet_end} onChange={(v) => patch("quiet_end", v)} />
                </div>
              </ToggleRow>
            </Card>
          </div>

          {/* Jim turish */}
          <Card>
            <div className="flex items-center gap-2.5">
              <span className="grid h-9 w-9 place-items-center rounded-xl bg-canvas text-muted">
                <Clock size={17} />
              </span>
              <div className="flex-1">
                <p className="text-[12.5px] font-extrabold text-ink">Hozir jim turish</p>
                <p className="text-[10.5px] text-muted">Muhim ishingiz bo‘lsa, eslatmalarni to‘xtatib turing</p>
              </div>
            </div>
            <div className="mt-3 grid grid-cols-3 gap-2">
              {[
                { minutes: 30, label: "30 daqiqa" },
                { minutes: 60, label: "1 soat" },
                { minutes: 180, label: "3 soat" },
              ].map((option) => (
                <button
                  key={option.minutes}
                  type="button"
                  disabled={busy === "snooze"}
                  onClick={() => snooze(option.minutes)}
                  className="tap rounded-2xl bg-green-soft py-2.5 text-[11.5px] font-bold text-forest disabled:opacity-60"
                >
                  {option.label}
                </button>
              ))}
            </div>
            {data.snoozed_until && (
              <p className="mt-2 flex items-center gap-1.5 text-[10.5px] font-semibold text-amber-600">
                <PauseCircle size={12} /> Jim turish{" "}
                {new Date(data.snoozed_until).toLocaleTimeString("uz-UZ", {
                  hour: "2-digit",
                  minute: "2-digit",
                })}{" "}
                gacha davom etadi
              </p>
            )}
          </Card>

          {/* Bildirishnomalar tarixi */}
          <div>
            <div className="mb-2 flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-[16px] font-extrabold text-ink">
                Yuborilgan xabarlar
                {data.unread > 0 && (
                  <span className="grid h-5 min-w-5 place-items-center rounded-full bg-green px-1.5 text-[10px] font-extrabold text-white">
                    {data.unread}
                  </span>
                )}
              </h2>
              {data.unread > 0 && (
                <button
                  type="button"
                  onClick={markRead}
                  className="flex items-center gap-1 text-[11.5px] font-bold text-green-dark"
                >
                  <CheckCheck size={14} /> O‘qilgan
                </button>
              )}
            </div>
            {recent.length === 0 ? (
              <Card className="flex items-center gap-3 py-4">
                <span className="grid h-10 w-10 place-items-center rounded-2xl bg-canvas text-muted">
                  <Bell size={18} />
                </span>
                <div>
                  <p className="text-[12.5px] font-bold text-ink">Hali xabar yuborilmagan</p>
                  <p className="text-[10.5px] text-muted">Birinchi eslatma jadval bo‘yicha keladi.</p>
                </div>
              </Card>
            ) : (
              <Card className="divide-y divide-line/60 px-4 py-1">
                {recent.slice(0, 8).map((item) => {
                  const Icon = ICONS[item.kind] || Bell;
                  return (
                    <div key={item.id} className="flex items-start gap-3 py-3">
                      <span
                        className={cx(
                          "mt-0.5 grid h-9 w-9 shrink-0 place-items-center rounded-xl",
                          item.kind === "water"
                            ? "bg-sky-50 text-sky-500"
                            : item.kind === "weight"
                            ? "bg-rose-50 text-rose-500"
                            : "bg-green-soft text-green-dark"
                        )}
                      >
                        <Icon size={16} />
                      </span>
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2">
                          <p className="truncate text-[12px] font-extrabold text-ink">{item.title}</p>
                          {!item.is_read && <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-green" />}
                        </div>
                        <p className="mt-0.5 line-clamp-2 text-[10.5px] leading-relaxed text-muted">{item.body}</p>
                        <p className="mt-0.5 text-[9.5px] text-muted/70">{ago(item.sent_at)}</p>
                      </div>
                    </div>
                  );
                })}
              </Card>
            )}
          </div>

          <div className="flex items-start gap-2 rounded-3xl bg-green-soft/70 px-4 py-3">
            <ShieldCheck size={16} className="mt-0.5 shrink-0 text-green-dark" />
            <p className="text-[11px] leading-relaxed text-forest">
              Eslatmalar serverda tekshiriladi va faqat sizning Telegram ID'ingizga yuboriladi.
              Tinch soatlar, kunlik limit va takrorlanmaslik qoidalari avtomatik qo‘llanadi.
            </p>
          </div>

          <Button variant="secondary" className="w-full" icon={Send} onClick={runTest} loading={busy === "test"}>
            Telegramga sinov xabari yuborish
          </Button>
          <button
            type="button"
            onClick={() => navigate("/profile")}
            className="tap flex w-full items-center justify-center gap-1 pb-2 text-[11.5px] font-semibold text-muted"
          >
            Profil sozlamalari <ChevronRight size={13} />
          </button>
        </div>
      )}
    </div>
  );
}
