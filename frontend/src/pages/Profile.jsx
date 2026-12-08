import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bell,
  BellRing,
  ChevronRight,
  Crown,
  Dumbbell,
  Droplet,
  LogOut,
  Moon,
  Save,
  Scale,
  ShieldCheck,
  Sparkles,
  UserRound,
} from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  Field,
  PageHeader,
  Pill,
  SectionTitle,
  Segmented,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import { formatDate, todayISO } from "../utils/format";

const ACTIVITIES = [
  { value: "sedentary", label: "Kam harakat" },
  { value: "light", label: "Yengil" },
  { value: "moderate", label: "O‘rtacha" },
  { value: "active", label: "Faol" },
  { value: "very_active", label: "Juda faol" },
];

const GOALS = [
  { value: "lose", label: "Ozish" },
  { value: "maintain", label: "Saqlash" },
  { value: "gain", label: "Vazn olish" },
  { value: "healthy", label: "Sog‘lom turmush" },
];

function Toggle({ label, description, checked, onChange }) {
  return (
    <label className="flex cursor-pointer items-center justify-between gap-3 py-2.5">
      <span className="min-w-0">
        <span className="block text-[12.5px] font-bold text-ink">{label}</span>
        {description && <span className="block text-[10.5px] text-muted">{description}</span>}
      </span>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={cx(
          "relative h-6 w-11 shrink-0 rounded-full transition",
          checked ? "bg-green" : "bg-line"
        )}
      >
        <span
          className={cx(
            "absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition",
            checked ? "left-[22px]" : "left-0.5"
          )}
        />
      </button>
    </label>
  );
}

export default function Profile() {
  const navigate = useNavigate();
  const { user, refreshUser, logout, devMode } = useAuth();
  const { show } = useToast();
  const profileApi = useApi("/accounts/profile/");
  const subApi = useApi("/subscriptions/me/");
  const remindersApi = useApi("/notifications/settings/");

  const [form, setForm] = useState(null);
  const [reminders, setReminders] = useState(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [weight, setWeight] = useState("");
  const [weightBusy, setWeightBusy] = useState(false);

  useEffect(() => {
    if (profileApi.data) {
      setForm({
        first_name: profileApi.data.first_name || "",
        last_name: profileApi.data.last_name || "",
        phone: user?.phone || "",
        age: profileApi.data.profile.age ?? "",
        gender: profileApi.data.profile.gender || "male",
        height_cm: profileApi.data.profile.height_cm ?? "",
        current_weight_kg: profileApi.data.profile.current_weight_kg ?? "",
        target_weight_kg: profileApi.data.profile.target_weight_kg ?? "",
        activity_level: profileApi.data.profile.activity_level || "light",
        goal: profileApi.data.profile.goal || "healthy",
        has_medical_condition: profileApi.data.profile.has_medical_condition,
        is_pregnant: profileApi.data.profile.is_pregnant,
        has_injury: profileApi.data.profile.has_injury,
        health_notes: profileApi.data.profile.health_notes || "",
      });
      setWeight(profileApi.data.profile.current_weight_kg ?? "");
    }
  }, [profileApi.data, user?.phone]);

  useEffect(() => {
    if (remindersApi.data) setReminders(remindersApi.data);
  }, [remindersApi.data]);

  const update = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const save = async () => {
    setSaving(true);
    setError("");
    try {
      await api("/accounts/profile/", {
        method: "PATCH",
        body: {
          first_name: form.first_name,
          last_name: form.last_name,
          age: Number(form.age),
          gender: form.gender,
          height_cm: Number(form.height_cm),
          current_weight_kg: Number(form.current_weight_kg),
          target_weight_kg: Number(form.target_weight_kg),
          activity_level: form.activity_level,
          goal: form.goal,
          has_medical_condition: form.has_medical_condition,
          is_pregnant: form.is_pregnant,
          has_injury: form.has_injury,
          health_notes: form.health_notes,
        },
      });
      await api("/accounts/me/", {
        method: "PATCH",
        body: { phone: form.phone, first_name: form.first_name, last_name: form.last_name },
      });
      await refreshUser();
      profileApi.reload();
      show("Profil saqlandi");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const toggleReminder = async (key, value) => {
    setReminders((prev) => ({ ...prev, [key]: value }));
    try {
      const updated = await api("/notifications/settings/", {
        method: "PATCH",
        body: { [key]: value },
      });
      setReminders(updated);
      show(value ? "Eslatma yoqildi" : "Eslatma o‘chirildi");
    } catch (err) {
      show(err.message, "error");
      remindersApi.reload();
    }
  };

  const saveWeight = async () => {
    if (!weight) return;
    setWeightBusy(true);
    try {
      await api("/accounts/weight/", {
        method: "POST",
        body: { weight_kg: Number(weight), measured_at: todayISO() },
      });
      await api("/accounts/profile/", {
        method: "PATCH",
        body: { current_weight_kg: Number(weight) },
      });
      profileApi.reload();
      show("Vazn saqlandi");
    } catch (err) {
      show(err.message, "error");
    } finally {
      setWeightBusy(false);
    }
  };

  const initials = `${user?.first_name?.[0] || "K"}${user?.last_name?.[0] || "A"}`.toUpperCase();
  const plan = subApi.data?.plan;
  const targets = profileApi.data?.targets;

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Profil"
        subtitle="Shaxsiy ma’lumotlaringiz"
        action={
          <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-forest shadow-soft">
            <UserRound size={18} />
          </span>
        }
      />

      <div className="mb-4 flex flex-col items-center">
        <div className="grid h-24 w-24 place-items-center rounded-full bg-gradient-to-br from-green-soft to-green-mid text-[28px] font-extrabold text-forest ring-4 ring-white">
          {initials}
        </div>
        <p className="mt-2.5 text-[18px] font-extrabold text-ink">
          {user?.first_name} {user?.last_name}
        </p>
        <div className="mt-1 flex items-center gap-1.5">
          <Pill tone={plan?.code === "free" ? "muted" : "forest"}>
            {plan?.code === "free" ? "Free tarif" : plan?.name}
          </Pill>
          {devMode && <Pill tone="amber">Demo rejim</Pill>}
        </div>
      </div>

      {!form && profileApi.loading && <Skeleton className="h-72 w-full" />}

      {form && (
        <div className="space-y-4">
          <SectionTitle title="Shaxsiy ma’lumotlarim" />
          <Card className="space-y-3">
            <Field label="Ism">
              <input className="input" value={form.first_name} onChange={(e) => update("first_name", e.target.value)} />
            </Field>
            <Field label="Familiya">
              <input className="input" value={form.last_name} onChange={(e) => update("last_name", e.target.value)} />
            </Field>
            <div className="grid grid-cols-2 gap-3">
              <Field label="Yosh">
                <input
                  type="number"
                  className="input"
                  value={form.age}
                  onChange={(e) => update("age", e.target.value)}
                />
              </Field>
              <Field label="Telefon">
                <input
                  className="input"
                  value={form.phone}
                  onChange={(e) => update("phone", e.target.value)}
                  placeholder="+998"
                />
              </Field>
            </div>
            <div>
              <span className="label">Jins</span>
              <Segmented
                value={form.gender}
                onChange={(value) => update("gender", value)}
                options={[
                  { value: "male", label: "Erkak" },
                  { value: "female", label: "Ayol" },
                ]}
              />
            </div>
          </Card>

          <SectionTitle title="Tana ko‘rsatkichlari" />
          <Card className="space-y-3">
            <div className="grid grid-cols-3 gap-2">
              <Field label="Bo‘y (sm)">
                <input
                  type="number"
                  className="input px-3 text-center"
                  value={form.height_cm}
                  onChange={(e) => update("height_cm", e.target.value)}
                />
              </Field>
              <Field label="Vazn (kg)">
                <input
                  type="number"
                  className="input px-3 text-center"
                  value={form.current_weight_kg}
                  onChange={(e) => update("current_weight_kg", e.target.value)}
                />
              </Field>
              <Field label="Maqsad (kg)">
                <input
                  type="number"
                  className="input px-3 text-center"
                  value={form.target_weight_kg}
                  onChange={(e) => update("target_weight_kg", e.target.value)}
                />
              </Field>
            </div>
            {targets && (
              <div className="flex items-center justify-between rounded-2xl bg-canvas px-3 py-2.5">
                <span className="text-[11px] text-muted">Tana massasi indeksi</span>
                <span className="text-[12px] font-extrabold text-forest">
                  {targets.bmi} · {targets.bmi_label}
                </span>
              </div>
            )}
            <div>
              <span className="label">Faollik darajasi</span>
              <div className="flex flex-wrap gap-2">
                {ACTIVITIES.map((activity) => (
                  <button
                    key={activity.value}
                    type="button"
                    onClick={() => update("activity_level", activity.value)}
                    className={cx(
                      "tap rounded-full px-3 py-2 text-[11.5px] font-bold",
                      form.activity_level === activity.value
                        ? "bg-green text-white"
                        : "bg-canvas text-muted"
                    )}
                  >
                    {activity.label}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <span className="label">Maqsad</span>
              <div className="grid grid-cols-2 gap-2">
                {GOALS.map((goal) => (
                  <button
                    key={goal.value}
                    type="button"
                    onClick={() => update("goal", goal.value)}
                    className={cx(
                      "tap rounded-2xl border px-3 py-2.5 text-[11.5px] font-bold",
                      form.goal === goal.value
                        ? "border-green bg-green-soft text-forest"
                        : "border-line bg-white text-muted"
                    )}
                  >
                    {goal.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="rounded-2xl bg-canvas p-3">
              <p className="mb-2 text-[11px] font-bold text-ink">Xavfsizlik</p>
              <label className="flex items-center gap-2 text-[11.5px] text-ink">
                <input
                  type="checkbox"
                  className="h-4 w-4 accent-green"
                  checked={form.has_medical_condition}
                  onChange={(e) => update("has_medical_condition", e.target.checked)}
                />
                Tibbiy holatim bor
              </label>
              <label className="mt-2 flex items-center gap-2 text-[11.5px] text-ink">
                <input
                  type="checkbox"
                  className="h-4 w-4 accent-green"
                  checked={form.has_injury}
                  onChange={(e) => update("has_injury", e.target.checked)}
                />
                Jarohatim bor
              </label>
              {form.gender === "female" && (
                <label className="mt-2 flex items-center gap-2 text-[11.5px] text-ink">
                  <input
                    type="checkbox"
                    className="h-4 w-4 accent-green"
                    checked={form.is_pregnant}
                    onChange={(e) => update("is_pregnant", e.target.checked)}
                  />
                  Homiladorman
                </label>
              )}
              {form.has_medical_condition && (
                <textarea
                  className="input mt-2 min-h-[70px] resize-none"
                  placeholder="Tibbiy holat haqida qisqa izoh"
                  value={form.health_notes}
                  onChange={(e) => update("health_notes", e.target.value)}
                />
              )}
            </div>
          </Card>

          <Card>
            <div className="flex items-center gap-2.5">
              <span className="grid h-9 w-9 place-items-center rounded-xl bg-green-soft text-green-dark">
                <Scale size={17} />
              </span>
              <div className="flex-1">
                <p className="text-[12.5px] font-extrabold text-ink">Bugungi vaznni qayd etish</p>
                <p className="text-[10.5px] text-muted">Haqiqiy o‘lchov asosida</p>
              </div>
            </div>
            <div className="mt-2.5 flex gap-2">
              <input
                type="number"
                inputMode="decimal"
                className="input"
                placeholder="kg"
                value={weight}
                onChange={(e) => setWeight(e.target.value)}
              />
              <Button variant="secondary" loading={weightBusy} onClick={saveWeight}>
                Saqlash
              </Button>
            </div>
          </Card>

          {error && <ErrorNote>{error}</ErrorNote>}
          <Button className="w-full" size="lg" icon={Save} loading={saving} onClick={save}>
            O‘zgarishlarni saqlash
          </Button>

          <SectionTitle title="Eslatmalar" />
          <button
            type="button"
            onClick={() => navigate("/reminders")}
            className="tap flex w-full items-center gap-3 rounded-3xl border border-white bg-gradient-to-br from-forest to-[#0C3B20] p-4 text-left text-white shadow-card"
          >
            <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-white/15">
              <BellRing size={20} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-extrabold">Eslatmalar markazi</p>
              <p className="text-[10.5px] leading-snug text-white/70">
                Aniq vaqtlar, tinch soatlar, aqlli rejim va yuborilgan xabarlar tarixi
              </p>
            </div>
            <ChevronRight size={17} className="shrink-0 text-white/70" />
          </button>

          <Card className="flex items-center justify-between p-4">
            <div className="flex items-center gap-2.5">
              <span className="grid h-9 w-9 place-items-center rounded-xl bg-green-soft text-green-dark">
                <Bell size={17} />
              </span>
              <div>
                <p className="text-[12.5px] font-extrabold text-ink">Telegram eslatmalari</p>
                <p className="text-[10.5px] text-muted">Suv, ovqat, mashq va uyqu</p>
              </div>
            </div>
            <button
              type="button"
              onClick={async () => {
                try {
                  const res = await api("/notifications/test/", { method: "POST" });
                  show(res.detail);
                } catch (err) {
                  show(err.message, "error");
                }
              }}
              className="rounded-full bg-green-soft px-3 py-2 text-[10.5px] font-bold text-forest"
            >
              Sinov
            </button>
          </Card>

          {reminders && (
            <Card className="divide-y divide-line/70 p-4">
              <Toggle label="Suv eslatmalari" description="Kun davomida muntazam" checked={reminders.water_enabled} onChange={(v) => toggleReminder("water_enabled", v)} />
              <Toggle label="Ovqatlanish" description="Nonushta, tushlik, kechki ovqat" checked={reminders.meals_enabled} onChange={(v) => toggleReminder("meals_enabled", v)} />
              <Toggle label="Mashq" description="Har kuni mashq vaqti" checked={reminders.workout_enabled} onChange={(v) => toggleReminder("workout_enabled", v)} />
              <Toggle label="Uyqu" description="Uxlashdan oldin" checked={reminders.sleep_enabled} onChange={(v) => toggleReminder("sleep_enabled", v)} />
              <Toggle label="Kunlik hisobot" description="Har kuni 21:30" checked={reminders.daily_report_enabled} onChange={(v) => toggleReminder("daily_report_enabled", v)} />
              <Toggle label="Haftalik hisobot" description="Yakshanba 20:00" checked={reminders.weekly_report_enabled} onChange={(v) => toggleReminder("weekly_report_enabled", v)} />
              <div className="pt-3">
                <Field label="Suv eslatmasi oralig‘i">
                  <select
                    className="input"
                    value={reminders.water_interval_minutes}
                    onChange={(e) => {
                      setReminders({ ...reminders, water_interval_minutes: Number(e.target.value) });
                      api("/notifications/settings/", {
                        method: "PATCH",
                        body: { water_interval_minutes: Number(e.target.value) },
                      }).catch(() => remindersApi.reload());
                    }}
                  >
                    <option value={60}>Har 1 soat</option>
                    <option value={90}>Har 1,5 soat</option>
                    <option value={120}>Har 2 soat</option>
                    <option value={180}>Har 3 soat</option>
                  </select>
                </Field>
              </div>
            </Card>
          )}

          <SectionTitle title="Obuna" />
          <Card>
            <div className="flex items-center gap-3">
              <span className="grid h-11 w-11 place-items-center rounded-2xl bg-forest text-amber-300">
                <Crown size={20} />
              </span>
              <div className="flex-1">
                <p className="text-[13px] font-extrabold text-ink">{plan?.name || "Free"} tarif</p>
                <p className="text-[11px] text-muted">
                  {subApi.data?.expires_at
                    ? `${formatDate(subApi.data.expires_at.slice(0, 10))} gacha amal qiladi`
                    : `Kuniga ${plan?.daily_analysis_limit || 1} ta rasm tahlili`}
                </p>
              </div>
              <button
                type="button"
                onClick={() => navigate("/premium")}
                className="rounded-full bg-green-soft px-3 py-2 text-[10.5px] font-bold text-forest"
              >
                {plan?.code === "free" ? "Yangilash" : "Boshqarish"}
              </button>
            </div>
          </Card>

          <div className="grid grid-cols-2 gap-2">
            {[
              { to: "/water", label: "Suv nazorati", icon: Droplet, tone: "text-sky-500 bg-sky-50" },
              { to: "/sleep", label: "Uyqu", icon: Moon, tone: "text-violet-500 bg-violet-50" },
              { to: "/workouts", label: "Mashqlar", icon: Dumbbell, tone: "text-green-dark bg-green-soft" },
              { to: "/assistant", label: "AI yordamchi", icon: Sparkles, tone: "text-amber-500 bg-amber-50" },
            ].map(({ to, label, icon: Icon, tone }) => (
              <button
                key={to}
                type="button"
                onClick={() => navigate(to)}
                className="tap flex items-center gap-2 rounded-2xl bg-white p-3 text-left shadow-soft"
              >
                <span className={cx("grid h-9 w-9 place-items-center rounded-xl", tone)}>
                  <Icon size={16} />
                </span>
                <span className="flex-1 text-[11.5px] font-bold text-ink">{label}</span>
                <ChevronRight size={14} className="text-muted" />
              </button>
            ))}
          </div>

          <div className="flex items-start gap-2 rounded-3xl bg-green-soft/70 px-4 py-3">
            <ShieldCheck size={16} className="mt-0.5 shrink-0 text-green-dark" />
            <p className="text-[11px] leading-relaxed text-forest">
              Ma’lumotlaringiz faqat sizga ko‘rinadi. Telegram bot tokeni va AI kalitlari faqat
              serverda saqlanadi.
            </p>
          </div>

          <Button variant="danger" className="w-full" icon={LogOut} onClick={logout}>
            Chiqish
          </Button>
          <p className="pb-2 text-center text-[10px] text-muted">Kun AI · 1.0.0</p>
        </div>
      )}
    </div>
  );
}
