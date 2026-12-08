import { useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  Heart,
  Lock,
  Minus,
  ShieldAlert,
  TrendingDown,
  TrendingUp,
} from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  Field,
  Logo,
  Segmented,
  cx,
  useToast,
} from "../components/ui";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import { haptic } from "../services/telegram";

const GOALS = [
  { value: "lose", label: "Ozish", icon: TrendingDown },
  { value: "maintain", label: "Vaznni saqlash", icon: Minus },
  { value: "gain", label: "Vazn olish", icon: TrendingUp },
  { value: "healthy", label: "Sog‘lom turmush", icon: Heart },
];

const ACTIVITIES = [
  { value: "sedentary", label: "Kam harakat" },
  { value: "light", label: "Yengil" },
  { value: "moderate", label: "O‘rtacha" },
  { value: "active", label: "Faol" },
  { value: "very_active", label: "Juda faol" },
];

export default function Onboarding() {
  const { user, refreshUser } = useAuth();
  const { show } = useToast();
  const [step, setStep] = useState("welcome");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    first_name: user?.first_name || "",
    last_name: user?.last_name || "",
    age: "",
    gender: "male",
    height_cm: "",
    current_weight_kg: "",
    target_weight_kg: "",
    activity_level: "light",
    goal: "healthy",
    health_notes: "",
    has_medical_condition: false,
    is_pregnant: false,
    has_injury: false,
  });

  const update = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    if (!form.first_name.trim() || !form.last_name.trim()) {
      setError("Ism va familiyani kiriting.");
      return;
    }
    if (!form.age || !form.height_cm || !form.current_weight_kg || !form.target_weight_kg) {
      setError("Yosh, bo‘y va vazn ma’lumotlarini to‘liq kiriting.");
      return;
    }
    setSaving(true);
    try {
      await api("/accounts/onboarding/", {
        method: "POST",
        body: {
          ...form,
          age: Number(form.age),
          height_cm: Number(form.height_cm),
          current_weight_kg: Number(form.current_weight_kg),
          target_weight_kg: Number(form.target_weight_kg),
        },
      });
      haptic("success");
      show("Profil tayyor! Kun AI rejangiz shakllantirildi.");
      await refreshUser();
    } catch (err) {
      setError(err.message || "Ma’lumotlarni saqlashda xatolik.");
    } finally {
      setSaving(false);
    }
  };

  if (step === "welcome") {
    return (
      <div className="shell flex min-h-screen flex-col px-5 pb-8 pt-8">
        <div className="flex justify-center">
          <Logo size={52} withText subtitle="Sog‘lom hayot — baxtli hayot!" />
        </div>

        <div className="relative mt-7 overflow-hidden rounded-4xl">
          <img
            src="/assets/images/hero-jogging.jpg"
            alt="Sog‘lom turmush tarzi"
            className="h-[330px] w-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-forest/60 via-transparent to-transparent" />
        </div>

        <div className="mt-7 text-center">
          <h1 className="text-[28px] font-extrabold leading-tight text-forest">
            Kun AI — sog‘lom hayot sari birinchi qadamingiz!
          </h1>
          <p className="mx-auto mt-2 max-w-[300px] text-[13px] leading-relaxed text-muted">
            Bir necha savolga javob bering — sizga mos kaloriya, suv, mashq va uyqu rejasi
            tayyorlanadi.
          </p>
        </div>

        <div className="mt-auto pt-8">
          <Button size="lg" className="w-full" icon={ArrowRight} onClick={() => setStep("form")}>
            Boshlash
          </Button>
          <p className="mt-3 flex items-center justify-center gap-1.5 text-[11px] text-muted">
            <Lock size={12} /> Ma’lumotlaringiz xavfsiz saqlanadi
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="shell min-h-screen px-5 pb-10 pt-5">
      <div className="mb-5 flex items-center gap-3">
        <button
          type="button"
          onClick={() => setStep("welcome")}
          className="tap grid h-10 w-10 place-items-center rounded-full bg-white shadow-soft"
          aria-label="Orqaga"
        >
          <ArrowLeft size={18} />
        </button>
        <div>
          <h1 className="text-[17px] font-extrabold text-ink">Shaxsiy ma’lumotlarim</h1>
          <p className="text-[11px] text-muted">2-qadam / 2</p>
        </div>
      </div>

      <form onSubmit={submit} className="space-y-4">
        <Card>
          <p className="text-[12px] font-semibold text-muted">Salom, {form.first_name || "do‘stim"}! 👋</p>
          <div className="mt-3 space-y-3">
            <Field label="Ism">
              <input
                className="input"
                value={form.first_name}
                onChange={(event) => update("first_name", event.target.value)}
                placeholder="Ismingiz"
                autoComplete="given-name"
              />
            </Field>
            <Field label="Familiya">
              <input
                className="input"
                value={form.last_name}
                onChange={(event) => update("last_name", event.target.value)}
                placeholder="Familiyangiz"
                autoComplete="family-name"
              />
            </Field>
          </div>
        </Card>

        <Card className="space-y-4">
          <div>
            <span className="label">Yosh</span>
            <div className="flex items-center gap-3">
              <input
                type="number"
                inputMode="numeric"
                className="input"
                value={form.age}
                onChange={(event) => update("age", event.target.value)}
                placeholder="25"
                min="12"
                max="100"
              />
              <span className="text-[13px] font-semibold text-muted">yosh</span>
            </div>
          </div>

          <div>
            <span className="label">Jins</span>
            <Segmented
              value={form.gender}
              onChange={(value) => update("gender", value)}
              options={[
                { value: "male", label: "👨 Erkak" },
                { value: "female", label: "👩 Ayol" },
              ]}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Field label="Bo‘y (sm)">
              <input
                type="number"
                inputMode="decimal"
                className="input"
                value={form.height_cm}
                onChange={(event) => update("height_cm", event.target.value)}
                placeholder="175"
              />
            </Field>
            <Field label="Hozirgi vazn (kg)">
              <input
                type="number"
                inputMode="decimal"
                className="input"
                value={form.current_weight_kg}
                onChange={(event) => update("current_weight_kg", event.target.value)}
                placeholder="78"
              />
            </Field>
          </div>

          <Field label="Maqsad vazn (kg)">
            <input
              type="number"
              inputMode="decimal"
              className="input"
              value={form.target_weight_kg}
              onChange={(event) => update("target_weight_kg", event.target.value)}
              placeholder="70"
            />
          </Field>

          <div>
            <span className="label">Faollik darajasi</span>
            <div className="flex flex-wrap gap-2">
              {ACTIVITIES.map((activity) => (
                <button
                  key={activity.value}
                  type="button"
                  onClick={() => update("activity_level", activity.value)}
                  className={cx(
                    "tap rounded-full px-3.5 py-2 text-[12px] font-bold transition",
                    form.activity_level === activity.value
                      ? "bg-gradient-to-b from-[#1FB257] to-green-dark text-white shadow-soft"
                      : "bg-canvas text-muted"
                  )}
                >
                  {activity.label}
                </button>
              ))}
            </div>
          </div>
        </Card>

        <Card>
          <span className="label">Maqsadingiz</span>
          <div className="grid grid-cols-2 gap-2.5">
            {GOALS.map(({ value, label, icon: Icon }) => {
              const active = form.goal === value;
              return (
                <button
                  key={value}
                  type="button"
                  onClick={() => update("goal", value)}
                  className={cx(
                    "tap flex flex-col items-start gap-2 rounded-2xl border p-3 text-left transition",
                    active
                      ? "border-green bg-green-soft/80"
                      : "border-line bg-white hover:border-green/30"
                  )}
                >
                  <Icon size={18} className={active ? "text-green-dark" : "text-muted"} />
                  <span className={cx("text-[12px] font-bold", active ? "text-forest" : "text-ink")}>
                    {label}
                  </span>
                </button>
              );
            })}
          </div>
        </Card>

        <Card>
          <div className="flex items-start gap-2.5">
            <ShieldAlert size={18} className="mt-0.5 shrink-0 text-amber-500" />
            <div className="flex-1 space-y-3">
              <p className="text-[12px] leading-relaxed text-muted">
                Xavfsizlik uchun tibbiy holat, homiladorlik yoki jarohat haqida belgilang. Bu
                tavsiyalarni yumshoqroq qilishga yordam beradi.
              </p>
              <label className="flex items-center gap-2.5 text-[12px] font-semibold text-ink">
                <input
                  type="checkbox"
                  className="h-4 w-4 rounded accent-green"
                  checked={form.has_medical_condition}
                  onChange={(event) => update("has_medical_condition", event.target.checked)}
                />
                Tibbiy holatim bor
              </label>
              {form.has_medical_condition && (
                <textarea
                  className="input min-h-[80px] resize-none"
                  placeholder="Qisqa izoh (masalan: qandli diabet)"
                  value={form.health_notes}
                  onChange={(event) => update("health_notes", event.target.value)}
                />
              )}
              <label className="flex items-center gap-2.5 text-[12px] font-semibold text-ink">
                <input
                  type="checkbox"
                  className="h-4 w-4 rounded accent-green"
                  checked={form.has_injury}
                  onChange={(event) => update("has_injury", event.target.checked)}
                />
                Jarohatim bor
              </label>
              {form.gender === "female" && (
                <label className="flex items-center gap-2.5 text-[12px] font-semibold text-ink">
                  <input
                    type="checkbox"
                    className="h-4 w-4 rounded accent-green"
                    checked={form.is_pregnant}
                    onChange={(event) => update("is_pregnant", event.target.checked)}
                  />
                  Homiladorman
                </label>
              )}
            </div>
          </div>
        </Card>

        {error && <ErrorNote>{error}</ErrorNote>}

        <Button type="submit" size="lg" className="w-full" loading={saving} icon={ArrowRight}>
          Davom etish
        </Button>
        <p className="flex items-center justify-center gap-1.5 text-[11px] text-muted">
          <Lock size={12} /> Ma’lumotlaringiz xavfsiz
        </p>
      </form>
    </div>
  );
}
