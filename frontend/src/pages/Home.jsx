import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Bell,
  Camera,
  CheckCircle2,
  Crown,
  Droplet,
  Flame,
  Footprints,
  Lightbulb,
  Moon,
  Plus,
  Sparkles,
  UtensilsCrossed,
} from "lucide-react";

import {
  Button,
  Card,
  EmptyState,
  IconTile,
  Logo,
  Pill,
  ProgressRing,
  SectionTitle,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { api, absoluteMedia } from "../services/api";
import { haptic } from "../services/telegram";
import { formatDecimal, formatNumber, mealTypeLabel } from "../utils/format";

const PLAN_ICONS = { sunrise: UtensilsCrossed, droplet: Droplet, activity: Activity, moon: Moon };
const PLAN_LINKS = { breakfast: "/tips", water: "/water", workout: "/workouts", sleep: "/sleep" };

function StatPill({ icon, tone, value, label }) {
  return (
    <div className="flex items-center gap-2 rounded-2xl border border-line bg-white px-2.5 py-2 shadow-soft">
      <IconTile icon={icon} tone={tone} size="sm" />
      <div className="min-w-0 leading-tight">
        <p className="truncate text-[12px] font-extrabold text-ink">{value}</p>
        <p className="truncate text-[10px] text-muted">{label}</p>
      </div>
    </div>
  );
}

export default function Home() {
  const navigate = useNavigate();
  const { user, devMode } = useAuth();
  const { show } = useToast();
  const { data, loading, error, reload } = useApi("/reports/dashboard/");
  const [adding, setAdding] = useState(false);

  const addWater = async () => {
    setAdding(true);
    try {
      await api("/hydration/logs/", { method: "POST", body: { amount_ml: 250 } });
      haptic("success");
      show("250 ml suv qo‘shildi");
      reload();
    } catch (err) {
      show(err.message, "error");
    } finally {
      setAdding(false);
    }
  };

  if (loading && !data) {
    return (
      <div className="page space-y-4">
        <Skeleton className="h-14 w-40" />
        <Skeleton className="h-52 w-full" />
        <Skeleton className="h-20 w-full" />
        <Skeleton className="h-32 w-full" />
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="page">
        <EmptyState
          icon={Activity}
          title="Ma’lumotlarni yuklab bo‘lmadi"
          text={error.message}
          action={<Button onClick={reload}>Qayta urinish</Button>}
        />
      </div>
    );
  }

  const plan = data?.plan;
  const totals = data?.totals || {};
  const targets = data?.targets || {};
  const water = data?.water || {};
  const activity = data?.activity || {};
  const sleep = data?.sleep || {};
  const meals = data?.meals || [];
  const firstName = data?.user?.first_name || user?.first_name || "do‘stim";
  const isFree = data?.subscription?.plan?.code === "free";

  return (
    <div className="page animate-fade-up">
      <header className="mb-5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Logo size={36} withText />
          {devMode && <span className="chip bg-amber-50 text-amber-600">Demo</span>}
        </div>
        <button
          type="button"
          onClick={() => navigate("/reminders")}
          className="tap relative grid h-10 w-10 place-items-center rounded-full bg-white text-ink shadow-soft"
          aria-label="Eslatmalar"
        >
          <Bell size={18} />
          {(data?.notifications?.unread || 0) > 0 ? (
            <span className="absolute -right-1 -top-1 grid h-[18px] min-w-[18px] place-items-center rounded-full bg-green px-1 text-[9px] font-extrabold text-white ring-2 ring-mint">
              {data.notifications.unread > 9 ? "9+" : data.notifications.unread}
            </span>
          ) : (
            <span className="absolute right-2.5 top-2.5 h-1.5 w-1.5 rounded-full bg-green" />
          )}
        </button>
      </header>

      <div className="mb-4">
        <h1 className="text-[23px] font-extrabold leading-tight tracking-tight text-ink">
          Salom, {firstName}! 👋
        </h1>
        <p className="mt-0.5 text-[12.5px] text-muted">Bugungi sog‘lom kuningiz boshlandi!</p>
      </div>

      <div className="flex gap-2.5">
        <Card className="flex flex-1 items-center justify-center p-3.5">
          <ProgressRing value={totals.calories} max={targets.calories} size={138} stroke={11}>
            <div className="pt-1">
              <Flame size={20} className="mx-auto mb-0.5 text-amber-500" fill="#FBBF24" />
              <p className="text-[26px] font-extrabold leading-none text-ink">
                {formatNumber(totals.calories)}
              </p>
              <p className="mt-1 text-[10px] font-semibold text-muted">
                / {formatNumber(targets.calories)} kcal
              </p>
            </div>
          </ProgressRing>
        </Card>

        <div className="flex w-[132px] flex-col gap-2">
          <StatPill
            icon={Droplet}
            tone="blue"
            value={`${formatDecimal((water.total_ml || 0) / 1000)} / ${formatDecimal(
              (water.goal_ml || 0) / 1000
            )} L`}
            label="Suv"
          />
          <StatPill
            icon={Footprints}
            tone="green"
            value={`${formatNumber(activity.steps)}`}
            label="qadam"
          />
          <StatPill
            icon={Moon}
            tone="purple"
            value={`${formatDecimal(sleep.hours)} soat`}
            label="Uyqu"
          />
        </div>
      </div>

      <div className="mt-3 flex items-start gap-2.5 rounded-3xl bg-green-soft px-4 py-3.5">
        <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full bg-white text-amber-500">
          <Lightbulb size={16} />
        </span>
        <p className="text-[12px] font-medium leading-relaxed text-forest">{plan?.tip}</p>
      </div>

      <div className="mt-4 grid grid-cols-[1fr_auto] items-center gap-2">
        <Button icon={Camera} onClick={() => navigate("/capture")} className="w-full">
          Ovqatni rasmga olish
        </Button>
        <Button
          variant="secondary"
          onClick={addWater}
          loading={adding}
          icon={Droplet}
          className="!px-4"
          aria-label="Suv qo‘shish"
        >
          +250
        </Button>
      </div>

      <div className="mt-6">
        <SectionTitle
          title="Bugungi ovqatlanish"
          action={
            <button
              type="button"
              onClick={() => navigate("/capture")}
              className="text-[12px] font-bold text-green-dark"
            >
              Barchasi
            </button>
          }
        />
        {meals.length === 0 ? (
          <EmptyState
            icon={UtensilsCrossed}
            title="Hali ovqat qo‘shilmagan"
            text="Birinchi taomingizni rasmga oling — kaloriya avtomatik hisoblanadi."
            action={
              <Button icon={Camera} size="sm" className="w-full" onClick={() => navigate("/capture")}>
                Rasmga olish
              </Button>
            }
          />
        ) : (
          <div className="no-scrollbar -mx-1 flex gap-2.5 overflow-x-auto px-1 pb-1">
            {meals.map((meal) => (
              <div key={meal.id} className="w-[112px] shrink-0">
                <div className="relative h-[76px] overflow-hidden rounded-2xl bg-green-soft">
                  {meal.image_url ? (
                    <img
                      src={absoluteMedia(meal.image_url)}
                      alt={meal.name}
                      className="h-full w-full object-cover"
                      loading="lazy"
                    />
                  ) : (
                    <div className="grid h-full place-items-center text-green-dark">
                      <UtensilsCrossed size={22} />
                    </div>
                  )}
                </div>
                <p className="mt-1.5 truncate text-[11px] font-semibold text-ink">{meal.name}</p>
                <p className="text-[10px] text-muted">
                  {mealTypeLabel(meal.meal_type)} · {formatNumber(meal.calories)} kcal
                </p>
              </div>
            ))}
            <button
              type="button"
              onClick={() => navigate("/capture")}
              className="tap flex h-[76px] w-[96px] shrink-0 flex-col items-center justify-center gap-1 rounded-2xl border border-dashed border-green/30 bg-white/60 text-green-dark"
            >
              <Plus size={18} />
              <span className="text-[10px] font-bold">Qo‘shish</span>
            </button>
          </div>
        )}
      </div>

      <div className="mt-6">
        <SectionTitle
          title="Bugungi reja"
          action={<Pill tone="green">{targets.goal_label}</Pill>}
        />
        <Card className="divide-y divide-line/70 p-2">
          {plan?.items?.map((item) => {
            const Icon = PLAN_ICONS[item.icon] || Activity;
            return (
              <button
                key={item.key}
                type="button"
                onClick={() => navigate(PLAN_LINKS[item.key] || "/tips")}
                className="flex w-full items-center gap-3 rounded-2xl px-2 py-3 text-left transition hover:bg-cream"
              >
                <IconTile icon={Icon} tone={item.key === "water" ? "blue" : item.key === "sleep" ? "purple" : "green"} />
                <div className="min-w-0 flex-1">
                  <p className="text-[13px] font-extrabold text-ink">{item.title}</p>
                  <p className="truncate text-[11.5px] text-muted">{item.text}</p>
                </div>
                <ArrowRight size={15} className="shrink-0 text-muted" />
              </button>
            );
          })}
        </Card>
      </div>

      <div className="mt-6">
        <SectionTitle
          title="Haftalik rivoj"
          action={
            <Pill tone="forest">
              <Flame size={12} /> {data?.streak?.current || 0} kun
            </Pill>
          }
        />
        <Card className="p-4">
          <div className="flex items-end justify-between">
            <div>
              <p className="text-[11px] font-semibold text-muted">Bugungi natijangiz</p>
              <p className="text-[26px] font-extrabold leading-none text-forest">{data?.score || 0}%</p>
            </div>
            <div className="text-right">
              <p className="text-[10.5px] text-muted">Rekord</p>
              <p className="text-[13px] font-extrabold text-ink">{data?.streak?.best || 0} kun</p>
            </div>
          </div>

          <div className="mt-4 flex items-end gap-1.5">
            {(data?.week || []).map((day) => (
              <div key={day.date} className="flex flex-1 flex-col items-center gap-1.5">
                <div className="flex h-14 w-full items-end">
                  <div
                    className={cx(
                      "w-full rounded-t-xl transition-all duration-700",
                      day.is_today
                        ? "bg-gradient-to-t from-green-dark to-[#22C55E]"
                        : day.score > 0
                        ? "bg-green-mid"
                        : "bg-canvas"
                    )}
                    style={{ height: `${Math.max(8, day.score)}%` }}
                  />
                </div>
                <span
                  className={cx(
                    "text-[10px] font-bold",
                    day.is_today ? "text-forest" : "text-muted"
                  )}
                >
                  {day.label}
                </span>
              </div>
            ))}
          </div>
          <p className="mt-3 text-[10.5px] leading-relaxed text-muted">
            Har bir ustun — kunlik maqsadlarning bajarilish foizi. Ma’lumot faqat sizning
            yozuvlaringiz asosida hisoblanadi.
          </p>
        </Card>
      </div>

      {data?.insight && (
        <div
          className={cx(
            "mt-3 flex items-start gap-3 rounded-3xl px-4 py-3.5",
            data.insight.tone === "amber"
              ? "bg-amber-50"
              : data.insight.tone === "blue"
              ? "bg-sky-50"
              : "bg-green-soft"
          )}
        >
          <span
            className={cx(
              "mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full bg-white",
              data.insight.tone === "amber"
                ? "text-amber-500"
                : data.insight.tone === "blue"
                ? "text-sky-500"
                : "text-green-dark"
            )}
          >
            {data.insight.icon === "flame" ? (
              <Flame size={16} />
            ) : data.insight.icon === "water" ? (
              <Droplet size={16} />
            ) : data.insight.icon === "meal" ? (
              <UtensilsCrossed size={16} />
            ) : data.insight.icon === "steps" ? (
              <Footprints size={16} />
            ) : data.insight.icon === "check" ? (
              <CheckCircle2 size={16} />
            ) : (
              <Sparkles size={16} />
            )}
          </span>
          <div className="min-w-0">
            <p className="text-[12px] font-extrabold text-ink">{data.insight.title}</p>
            <p className="mt-0.5 text-[11px] leading-relaxed text-muted">{data.insight.text}</p>
          </div>
        </div>
      )}

      <button
        type="button"
        onClick={() => navigate("/reminders")}
        className="tap mt-3 flex w-full items-center gap-3 rounded-3xl border border-white bg-white p-4 text-left shadow-card"
      >
        <span className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl bg-green-soft text-green-dark">
          <Bell size={18} />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-[12.5px] font-extrabold text-ink">Eslatmalar markazi</p>
          <p className="truncate text-[10.5px] text-muted">
            Suv, ovqat, mashq, uyqu va hisobotlar vaqtida
          </p>
        </div>
        <ArrowRight size={16} className="shrink-0 text-muted" />
      </button>

      {isFree && (
        <button
          type="button"
          onClick={() => navigate("/premium")}
          className="tap mt-4 flex w-full items-center gap-3 rounded-3xl bg-gradient-to-r from-forest to-[#0C3B20] p-4 text-left text-white shadow-card"
        >
          <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-white/15">
            <Crown size={20} className="text-amber-300" />
          </span>
          <div className="flex-1">
            <p className="text-[13px] font-extrabold">Kun AI Premium</p>
            <p className="text-[11px] text-white/70">Ko‘proq tahlil, AI yordamchi va batafsil hisobotlar</p>
          </div>
          <ArrowRight size={17} />
        </button>
      )}
    </div>
  );
}
