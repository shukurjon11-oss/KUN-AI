import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Crown,
  Droplet,
  Dumbbell,
  Moon,
  ShieldAlert,
  Sparkles,
  Sun,
  UtensilsCrossed,
} from "lucide-react";

import {
  Button,
  Card,
  IconTile,
  PageHeader,
  Pill,
  SectionTitle,
  Skeleton,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { formatDecimal } from "../utils/format";

const FRUIT_EMOJI = { Olma: "🍎", Banan: "🍌", Apelsin: "🍊" };
const VEG_EMOJI = { Bodring: "🥒", Pomidor: "🍅", Ismaloq: "🥬" };
const PLAN_ICONS = { sunrise: UtensilsCrossed, droplet: Droplet, activity: Activity, moon: Moon };
const PLAN_LINKS = { breakfast: "/capture", water: "/water", workout: "/workouts", sleep: "/sleep" };

export default function Tips() {
  const navigate = useNavigate();
  const { data, loading, error } = useApi("/nutrition/recommendations/");

  const plan = data?.plan;
  const targets = data?.targets;

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Maslahatlar"
        subtitle="Sizga moslashtirilgan sog‘lom turmush rejasi"
        action={
          <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-forest shadow-soft">
            <Sparkles size={18} />
          </span>
        }
      />

      {loading && (
        <div className="space-y-3">
          <Skeleton className="h-44 w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      )}

      {!loading && error && (
        <Card>
          <p className="text-[12px] text-rose-500">{error.message}</p>
        </Card>
      )}

      {!loading && plan && (
        <div className="space-y-4">
          <div className="relative overflow-hidden rounded-4xl">
            <img
              src="/assets/images/fruits-vegetables.jpg"
              alt="Meva va sabzavotlar"
              className="h-44 w-full object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-r from-forest/80 via-forest/40 to-transparent" />
            <div className="absolute inset-0 flex flex-col justify-center px-5 text-white">
              <span className="text-[11px] font-bold uppercase tracking-wider text-white/70">
                Shaxsiy reja
              </span>
              <h2 className="mt-1 max-w-[230px] text-[21px] font-extrabold leading-tight">
                {plan.greeting}
              </h2>
              <p className="mt-1 max-w-[240px] text-[11.5px] text-white/85">{plan.focus}</p>
            </div>
          </div>

          <Card className="divide-y divide-line/70 p-2">
            {plan.items.map((item) => {
              const Icon = PLAN_ICONS[item.icon] || Activity;
              return (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => navigate(PLAN_LINKS[item.key] || "/capture")}
                  className="flex w-full items-center gap-3 rounded-2xl px-2 py-3 text-left"
                >
                  <IconTile
                    icon={Icon}
                    tone={item.key === "water" ? "blue" : item.key === "sleep" ? "purple" : "green"}
                  />
                  <div className="min-w-0 flex-1">
                    <p className="text-[13px] font-extrabold text-ink">{item.title}</p>
                    <p className="text-[11.5px] leading-relaxed text-muted">{item.text}</p>
                  </div>
                  <ArrowRight size={15} className="shrink-0 text-muted" />
                </button>
              );
            })}
          </Card>

          <div className="flex items-start gap-2.5 rounded-3xl bg-green-soft px-4 py-3.5">
            <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full bg-white text-amber-500">
              <Sun size={16} />
            </span>
            <p className="text-[12px] font-medium leading-relaxed text-forest">{plan.tip}</p>
          </div>

          {plan.safety_notice && (
            <div className="flex items-start gap-2.5 rounded-3xl border border-amber-100 bg-amber-50 px-4 py-3.5">
              <ShieldAlert size={17} className="mt-0.5 shrink-0 text-amber-500" />
              <p className="text-[11.5px] leading-relaxed text-amber-800">{plan.safety_notice}</p>
            </div>
          )}

          <div>
            <SectionTitle title="Meva tavsiyasi" action={<Pill tone="green">Kuniga 2–3 porsiya</Pill>} />
            <div className="grid grid-cols-3 gap-2.5">
              {plan.fruits.map((fruit) => (
                <div key={fruit.name} className="rounded-2xl bg-white p-2.5 text-center shadow-soft">
                  <div className="grid h-16 place-items-center rounded-xl bg-green-soft/60 text-[30px]">
                    {FRUIT_EMOJI[fruit.name] || "🍏"}
                  </div>
                  <p className="mt-1.5 text-[11.5px] font-extrabold text-ink">{fruit.name}</p>
                  <p className="text-[9.5px] leading-tight text-muted">{fruit.note}</p>
                </div>
              ))}
            </div>
          </div>

          <div>
            <SectionTitle title="Sabzavot tavsiyasi" />
            <div className="grid grid-cols-3 gap-2.5">
              {plan.vegetables.map((veg) => (
                <div key={veg.name} className="rounded-2xl bg-white p-2.5 text-center shadow-soft">
                  <div className="grid h-16 place-items-center rounded-xl bg-green-soft/60 text-[30px]">
                    {VEG_EMOJI[veg.name] || "🥗"}
                  </div>
                  <p className="mt-1.5 text-[11.5px] font-extrabold text-ink">{veg.name}</p>
                  <p className="text-[9.5px] leading-tight text-muted">{veg.note}</p>
                </div>
              ))}
            </div>
          </div>

          <div>
            <SectionTitle title="Kunlik maqsadlaringiz" />
            <Card className="grid grid-cols-2 gap-3">
              <div className="rounded-2xl bg-canvas p-3">
                <p className="text-[11px] text-muted">Kaloriya</p>
                <p className="text-[16px] font-extrabold text-ink">{targets.calories} kcal</p>
              </div>
              <div className="rounded-2xl bg-canvas p-3">
                <p className="text-[11px] text-muted">Suv</p>
                <p className="text-[16px] font-extrabold text-ink">
                  {formatDecimal(targets.water_ml / 1000)} L
                </p>
              </div>
              <div className="rounded-2xl bg-canvas p-3">
                <p className="text-[11px] text-muted">Oqsil</p>
                <p className="text-[16px] font-extrabold text-ink">{targets.protein_g} g</p>
              </div>
              <div className="rounded-2xl bg-canvas p-3">
                <p className="text-[11px] text-muted">Uyqu</p>
                <p className="text-[16px] font-extrabold text-ink">
                  {targets.sleep_hours_min}–{targets.sleep_hours_max} soat
                </p>
              </div>
            </Card>
          </div>

          <div className="grid gap-2.5">
            <button
              type="button"
              onClick={() => navigate("/workouts")}
              className="tap flex items-center gap-3 rounded-3xl bg-white p-3 shadow-soft"
            >
              <div className="h-16 w-16 shrink-0 overflow-hidden rounded-2xl">
                <img src="/assets/images/workout.jpg" alt="Mashqlar" className="h-full w-full object-cover" />
              </div>
              <div className="flex-1 text-left">
                <p className="text-[13px] font-extrabold text-ink">Bugungi mashqlar</p>
                <p className="text-[11px] text-muted">Tayyorgarligingizga mos mashq dasturi</p>
              </div>
              <span className="grid h-9 w-9 place-items-center rounded-full bg-green-soft text-forest">
                <Dumbbell size={16} />
              </span>
            </button>

            <button
              type="button"
              onClick={() => navigate("/sleep")}
              className="tap flex items-center gap-3 rounded-3xl bg-white p-3 shadow-soft"
            >
              <div className="h-16 w-16 shrink-0 overflow-hidden rounded-2xl">
                <img src="/assets/images/sleep.jpg" alt="Uyqu" className="h-full w-full object-cover" />
              </div>
              <div className="flex-1 text-left">
                <p className="text-[13px] font-extrabold text-ink">Uyqu rejasi</p>
                <p className="text-[11px] text-muted">
                  {targets.sleep_hours_min}–{targets.sleep_hours_max} soat tavsiya etiladi
                </p>
              </div>
              <span className="grid h-9 w-9 place-items-center rounded-full bg-violet-50 text-violet-500">
                <Moon size={16} />
              </span>
            </button>
          </div>

          <Card className="border-forest/10 bg-gradient-to-br from-forest to-[#0C3B20] text-white">
            <div className="flex items-start gap-3">
              <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-white/15">
                <Crown size={20} className="text-amber-300" />
              </span>
              <div className="flex-1">
                <p className="text-[14px] font-extrabold">AI shaxsiy yordamchi</p>
                <p className="mt-0.5 text-[11px] leading-relaxed text-white/70">
                  “Bugun nima yesam bo‘ladi?” — profilingizga qarab javob beradi. PRO va PRO+
                  tariflarida.
                </p>
                <Button variant="white" size="sm" className="mt-2.5" onClick={() => navigate("/assistant")}>
                  Suhbatni ochish
                </Button>
              </div>
            </div>
          </Card>

          <p className="px-2 text-center text-[10.5px] leading-relaxed text-muted">
            Tavsiyalar ma’lumot uchun. Tibbiy tashxis emas. Salomatlik bo‘yicha shubha bo‘lsa,
            shifokorga murojaat qiling.
          </p>
        </div>
      )}
    </div>
  );
}
