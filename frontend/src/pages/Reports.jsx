import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Activity,
  BarChart3,
  Droplet,
  Footprints,
  Loader2,
  Moon,
  TrendingDown,
  TrendingUp,
  UtensilsCrossed,
  Weight,
} from "lucide-react";

import {
  Button,
  Card,
  EmptyState,
  ErrorNote,
  LockedCard,
  PageHeader,
  ProgressRing,
  Segmented,
  Skeleton,
} from "../components/ui";
import { api } from "../services/api";
import { formatDecimal, formatNumber } from "../utils/format";

const TABS = [
  { value: "daily", label: "Kunlik" },
  { value: "weekly", label: "Haftalik" },
  { value: "monthly", label: "Oylik" },
];

const ENDPOINTS = {
  daily: "/reports/daily/",
  weekly: "/reports/weekly/",
  monthly: "/reports/monthly/",
};

const tooltipStyle = {
  borderRadius: 14,
  border: "1px solid #E4EFE8",
  fontSize: 11,
  boxShadow: "0 12px 30px -18px rgba(20,83,45,0.35)",
};

function StatCard({ icon: Icon, tone, label, value, hint }) {
  const tones = {
    green: "bg-green-soft text-green-dark",
    blue: "bg-sky-50 text-sky-500",
    purple: "bg-violet-50 text-violet-500",
    amber: "bg-amber-50 text-amber-500",
  };
  return (
    <Card className="p-3.5">
      <span className={`grid h-9 w-9 place-items-center rounded-xl ${tones[tone]}`}>
        <Icon size={17} />
      </span>
      <p className="mt-2 text-[17px] font-extrabold leading-none text-ink">{value}</p>
      <p className="mt-1 text-[11px] text-muted">{label}</p>
      {hint && <p className="mt-0.5 text-[10px] font-semibold text-green-dark">{hint}</p>}
    </Card>
  );
}

function MacroBars({ totals, targets }) {
  const data = [
    { name: "Oqsil", value: totals.protein_g, target: targets.protein_g },
    { name: "Yog‘", value: totals.fat_g, target: targets.fat_g },
    { name: "Uglevod", value: totals.carbs_g, target: targets.carbs_g },
  ];
  return (
    <div className="h-[190px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 4, left: -18, bottom: 0 }} barGap={4}>
          <CartesianGrid vertical={false} stroke="#EDF5F0" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
          <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [`${Math.round(value)} g`, name === "value" ? "Iste’mol" : "Maqsad"]} />
          <Bar dataKey="target" fill="#E8F5E9" radius={[6, 6, 0, 0]} />
          <Bar dataKey="value" fill="#16A34A" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function Reports() {
  const navigate = useNavigate();
  const [tab, setTab] = useState("daily");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    api(ENDPOINTS[tab])
      .then((result) => {
        if (active) setData(result);
      })
      .catch((err) => {
        if (active) {
          setError(err);
          setData(null);
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [tab]);

  const locked = error?.status === 403;
  const series = data?.series || [];
  const targets = data?.targets || {};
  const summary = data?.summary || {};

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Hisobotlar"
        subtitle="Kaloriya, suv, mashq va uyqu tahlili"
        action={
          <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-forest shadow-soft">
            <BarChart3 size={18} />
          </span>
        }
      />

      <Segmented options={TABS} value={tab} onChange={setTab} className="mb-4" />

      {loading && (
        <div className="space-y-3">
          <Skeleton className="h-32 w-full" />
          <Skeleton className="h-48 w-full" />
        </div>
      )}

      {!loading && locked && (
        <div className="space-y-3">
          <LockedCard
            title="Haftalik va oylik hisobotlar PRO tarifida"
            description="Batafsil grafiklar, o‘rtacha ko‘rsatkichlar va vazn o‘zgarishini ko‘rish uchun tarifni yangilang."
            onUpgrade={() => navigate("/premium")}
          />
          <Card className="bg-white/70">
            <p className="text-[12px] leading-relaxed text-muted">
              Kunlik hisobot barcha foydalanuvchilar uchun bepul. Har kuni kaloriya, suv va
              uyqu ma’lumotlaringizni ko‘rishingiz mumkin.
            </p>
            <Button variant="secondary" size="sm" className="mt-3" onClick={() => setTab("daily")}>
              Kunlik hisobotni ochish
            </Button>
          </Card>
        </div>
      )}

      {!loading && error && !locked && (
        <div className="space-y-3">
          <ErrorNote>{error.message}</ErrorNote>
          <Button onClick={() => setTab(tab)}>Qayta urinish</Button>
        </div>
      )}

      {!loading && !error && data && tab === "daily" && (
        <div className="space-y-3">
          <Card className="flex items-center gap-4">
            <ProgressRing value={data.totals.calories} max={targets.calories} size={116} stroke={10}>
              <div>
                <p className="text-[21px] font-extrabold leading-none">{formatNumber(data.totals.calories)}</p>
                <p className="text-[9px] font-semibold text-muted">/ {formatNumber(targets.calories)} kcal</p>
              </div>
            </ProgressRing>
            <div className="flex-1">
              <p className="text-[12px] font-semibold text-muted">Bugungi natija</p>
              <p className="text-[26px] font-extrabold leading-tight text-forest">{data.score}%</p>
              <p className="mt-1 text-[11px] leading-relaxed text-muted">
                {data.remaining_calories > 0
                  ? `${formatNumber(data.remaining_calories)} kcal qoldi`
                  : "Kunlik maqsadga yetdingiz"}
              </p>
            </div>
          </Card>

          <div className="grid grid-cols-2 gap-2.5">
            <StatCard
              icon={Droplet}
              tone="blue"
              label="Suv"
              value={`${formatDecimal((data.water.total_ml || 0) / 1000)} L`}
              hint={`Maqsad ${formatDecimal((data.water.goal_ml || 0) / 1000)} L`}
            />
            <StatCard
              icon={Footprints}
              tone="green"
              label="Qadamlar"
              value={formatNumber(data.activity.steps)}
              hint={`${data.activity.workout_minutes} daqiqa mashq`}
            />
            <StatCard
              icon={Moon}
              tone="purple"
              label="Uyqu"
              value={`${formatDecimal(data.sleep.hours)} soat`}
              hint={`${data.sleep.recommended_min}–${data.sleep.recommended_max} soat`}
            />
            <StatCard
              icon={Weight}
              tone="amber"
              label="Vazn"
              value={data.weight.today ? `${formatDecimal(data.weight.today)} kg` : "—"}
              hint={
                data.weight.change_7d !== null && data.weight.change_7d !== undefined
                  ? `7 kunda ${data.weight.change_7d > 0 ? "+" : ""}${formatDecimal(data.weight.change_7d)} kg`
                  : "O‘lchov qo‘shing"
              }
            />
          </div>

          <Card>
            <h3 className="mb-1 text-[14px] font-extrabold text-ink">Makroelementlar</h3>
            <p className="mb-2 text-[11px] text-muted">Bugungi iste’mol va maqsad</p>
            <MacroBars totals={data.totals} targets={targets} />
          </Card>

          <Card>
            <h3 className="mb-3 text-[14px] font-extrabold text-ink">Bugungi ovqatlar</h3>
            {data.meals.length === 0 ? (
              <EmptyState
                icon={UtensilsCrossed}
                title="Yozuvlar yo‘q"
                text="Ovqatni rasmga olib, kaloriyani hisoblang."
                action={
                  <Button size="sm" className="w-full" onClick={() => navigate("/capture")}>
                    Rasmga olish
                  </Button>
                }
              />
            ) : (
              <div className="divide-y divide-line/70">
                {data.meals.map((meal) => (
                  <div key={meal.id} className="flex items-center justify-between py-2.5">
                    <div className="min-w-0">
                      <p className="truncate text-[12.5px] font-semibold text-ink">{meal.name}</p>
                      <p className="text-[10.5px] text-muted">
                        {meal.meal_type_label}
                        {meal.portion_grams ? ` · ${meal.portion_grams} g` : ""}
                      </p>
                    </div>
                    <p className="shrink-0 text-[12.5px] font-extrabold text-forest">
                      {formatNumber(meal.calories)} kcal
                    </p>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </div>
      )}

      {!loading && !error && data && tab === "weekly" && (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2.5">
            <StatCard
              icon={Activity}
              tone="green"
              label="O‘rtacha kaloriya"
              value={formatNumber(summary.average_calories)}
              hint={`Maqsad ${formatNumber(targets.calories)}`}
            />
            <StatCard
              icon={UtensilsCrossed}
              tone="amber"
              label="Kunlar qayd etilgan"
              value={`${summary.days_recorded} / 7`}
            />
            <StatCard
              icon={Droplet}
              tone="blue"
              label="Jami suv"
              value={`${formatDecimal((summary.water_ml || 0) / 1000)} L`}
              hint={`Kuniga ${formatDecimal((summary.average_water_ml || 0) / 1000)} L`}
            />
            <StatCard
              icon={Footprints}
              tone="purple"
              label="Jami qadam"
              value={formatNumber(summary.steps)}
              hint={`${summary.workouts} mashg‘ulot`}
            />
          </div>

          <Card>
            <h3 className="text-[14px] font-extrabold text-ink">Kaloriya dinamikasi</h3>
            <p className="mb-2 text-[11px] text-muted">Oxirgi 7 kun</p>
            <div className="h-[200px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={series} margin={{ top: 8, right: 6, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="calorieFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#22C55E" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="#22C55E" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid vertical={false} stroke="#EDF5F0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${formatNumber(value)} kcal`, "Kaloriya"]} />
                  <ReferenceLine y={targets.calories} stroke="#94A3B8" strokeDasharray="4 4" />
                  <Area type="monotone" dataKey="calories" stroke="#16A34A" strokeWidth={2.5} fill="url(#calorieFill)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card>
            <h3 className="text-[14px] font-extrabold text-ink">Qadamlar va suv</h3>
            <p className="mb-2 text-[11px] text-muted">Kunlik faollik</p>
            <div className="h-[190px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={series} margin={{ top: 8, right: 6, left: -20, bottom: 0 }}>
                  <CartesianGrid vertical={false} stroke="#EDF5F0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Bar dataKey="steps" fill="#16A34A" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="water_ml" fill="#7DD3FC" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card>
            <h3 className="text-[14px] font-extrabold text-ink">Uyqu</h3>
            <p className="mb-2 text-[11px] text-muted">
              O‘rtacha {formatDecimal(summary.average_sleep_hours)} soat · Tavsiya {targets.sleep_hours_min}–
              {targets.sleep_hours_max} soat
            </p>
            <div className="h-[160px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={series} margin={{ top: 8, right: 6, left: -22, bottom: 0 }}>
                  <CartesianGrid vertical={false} stroke="#EDF5F0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <YAxis domain={[0, 12]} tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${value} soat`, "Uyqu"]} />
                  <ReferenceLine y={targets.sleep_hours_min} stroke="#94A3B8" strokeDasharray="4 4" />
                  <Line type="monotone" dataKey="sleep_hours" stroke="#8B5CF6" strokeWidth={2.5} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card className="flex items-center gap-3">
            {summary.weight_change?.change > 0 ? (
              <TrendingUp size={20} className="text-rose-500" />
            ) : (
              <TrendingDown size={20} className="text-green-dark" />
            )}
            <div>
              <p className="text-[12px] font-extrabold text-ink">Vazn o‘zgarishi</p>
              <p className="text-[11px] text-muted">
                {summary.weight_change?.change === null || summary.weight_change?.change === undefined
                  ? "Hafta davomida kamida 2 ta o‘lchov kiriting"
                  : `${formatDecimal(summary.weight_change.start)} → ${formatDecimal(summary.weight_change.end)} kg (${summary.weight_change.change > 0 ? "+" : ""}${formatDecimal(summary.weight_change.change)} kg)`}
              </p>
            </div>
          </Card>
        </div>
      )}

      {!loading && !error && data && tab === "monthly" && (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2.5">
            <StatCard icon={Activity} tone="green" label="O‘rtacha kaloriya" value={formatNumber(summary.average_calories)} />
            <StatCard icon={UtensilsCrossed} tone="amber" label="Qayd etilgan kunlar" value={`${summary.days_recorded} / 30`} />
            <StatCard icon={Footprints} tone="purple" label="Jami qadam" value={formatNumber(summary.steps)} />
            <StatCard icon={Droplet} tone="blue" label="Jami suv" value={`${formatDecimal((summary.water_ml || 0) / 1000)} L`} />
          </div>

          <Card>
            <h3 className="text-[14px] font-extrabold text-ink">Oylik kaloriya</h3>
            <p className="mb-2 text-[11px] text-muted">Oxirgi 30 kun</p>
            <div className="h-[220px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={series} margin={{ top: 8, right: 6, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="monthFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#15803D" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="#15803D" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid vertical={false} stroke="#EDF5F0" />
                  <XAxis dataKey="day_number" tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} interval={4} />
                  <YAxis tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={tooltipStyle} labelFormatter={(label) => `${label}-kun`} formatter={(value) => [`${formatNumber(value)} kcal`, "Kaloriya"]} />
                  <ReferenceLine y={targets.calories} stroke="#94A3B8" strokeDasharray="4 4" />
                  <Area type="monotone" dataKey="calories" stroke="#15803D" strokeWidth={2.2} fill="url(#monthFill)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div className="rounded-2xl bg-canvas p-2.5">
                <p className="text-[15px] font-extrabold text-ink">{formatNumber(summary.protein_g)}</p>
                <p className="text-[10px] text-muted">Oqsil, g</p>
              </div>
              <div className="rounded-2xl bg-canvas p-2.5">
                <p className="text-[15px] font-extrabold text-ink">{formatNumber(summary.fat_g)}</p>
                <p className="text-[10px] text-muted">Yog‘, g</p>
              </div>
              <div className="rounded-2xl bg-canvas p-2.5">
                <p className="text-[15px] font-extrabold text-ink">{formatNumber(summary.carbs_g)}</p>
                <p className="text-[10px] text-muted">Uglevod, g</p>
              </div>
            </div>
            <p className="mt-3 text-[11px] leading-relaxed text-muted">
              Vazn o‘zgarishi faqat haqiqiy o‘lchovlar asosida hisoblanadi. Ovqat rasmidan kelajakdagi
              vazn bashorat qilinmaydi.
            </p>
          </Card>
        </div>
      )}
    </div>
  );
}
