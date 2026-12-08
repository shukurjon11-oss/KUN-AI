import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Camera,
  Check,
  ChevronRight,
  Image as ImageIcon,
  Info,
  Loader2,
  Pencil,
  Plus,
  RefreshCw,
  Save,
  Search,
  Sparkles,
  Trash2,
  UtensilsCrossed,
  X,
} from "lucide-react";

import {
  Button,
  Card,
  EmptyState,
  ErrorNote,
  Field,
  PageHeader,
  Pill,
  Segmented,
  SetupCard,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api, absoluteMedia } from "../services/api";
import { haptic } from "../services/telegram";
import { formatNumber, mealTypeLabel } from "../utils/format";

const MEAL_TYPES = [
  { value: "breakfast", label: "Nonushta" },
  { value: "lunch", label: "Tushlik" },
  { value: "dinner", label: "Kechki" },
  { value: "snack", label: "Gazak" },
];

function guessMealType() {
  const hour = new Date().getHours();
  if (hour < 11) return "breakfast";
  if (hour < 16) return "lunch";
  if (hour < 21) return "dinner";
  return "snack";
}

export default function Capture() {
  const navigate = useNavigate();
  const { show } = useToast();
  const cameraRef = useRef(null);
  const galleryRef = useRef(null);

  const [mealType, setMealType] = useState(guessMealType());
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({});
  const [saved, setSaved] = useState(null);
  const [mode, setMode] = useState("photo");

  const usage = useApi("/meals/usage/");
  const today = useApi("/meals/today/");

  useEffect(() => {
    if (!file) {
      setPreview(null);
      return undefined;
    }
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const pickFile = (event) => {
    const selected = event.target.files?.[0];
    if (!selected) return;
    if (selected.size > 8 * 1024 * 1024) {
      show("Rasm hajmi 8 MB dan oshmasligi kerak", "error");
      return;
    }
    setFile(selected);
    setResult(null);
    setSaved(null);
    setError(null);
    setEditing(false);
    event.target.value = "";
  };

  const analyze = async (target = file) => {
    if (!target) return;
    setBusy(true);
    setError(null);
    const data = new FormData();
    data.append("image", target);
    data.append("meal_type", mealType);
    try {
      const response = await api("/meals/analyze/", { method: "POST", form: data });
      setResult(response);
      setForm({
        name: response.analysis.dish_name,
        portion_grams: response.analysis.portion_grams || 0,
        calories: response.analysis.calories,
        protein_g: response.analysis.protein_g,
        fat_g: response.analysis.fat_g,
        carbs_g: response.analysis.carbs_g,
      });
      haptic("success");
      usage.reload();
    } catch (err) {
      setError(err);
      haptic("error");
    } finally {
      setBusy(false);
    }
  };

  const saveAnalysis = async () => {
    if (!result) return;
    setBusy(true);
    try {
      const payload = {
        analysis_id: result.analysis_id,
        meal_type: mealType,
        name: form.name,
        portion_grams: Number(form.portion_grams) || 1,
        calories: Number(form.calories) || 0,
        protein_g: Number(form.protein_g) || 0,
        fat_g: Number(form.fat_g) || 0,
        carbs_g: Number(form.carbs_g) || 0,
      };
      const response = await api("/meals/save-analysis/", { method: "POST", body: payload });
      setSaved(response.meal);
      setResult(null);
      setFile(null);
      haptic("success");
      show("Ovqat saqlandi va kaloriyaga qo‘shildi");
      today.reload();
      usage.reload();
    } catch (err) {
      show(err.message, "error");
    } finally {
      setBusy(false);
    }
  };

  const removeMeal = async (meal) => {
    try {
      await api(`/meals/entries/${meal.id}/`, { method: "DELETE" });
      show("Ovqat o‘chirildi");
      today.reload();
    } catch (err) {
      show(err.message, "error");
    }
  };

  const analysis = result?.analysis;
  const confidence = analysis ? Math.round((analysis.confidence || 0) * 100) : 0;

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Ovqatni rasmga olish"
        subtitle={`Bugungi tahlillar: ${usage.data?.usage?.used ?? 0} / ${usage.data?.usage?.limit ?? 1}`}
        back={() => navigate("/")}
        action={<Pill tone="green">{usage.data?.plan?.name || "Free"}</Pill>}
      />

      <Segmented options={MEAL_TYPES} value={mealType} onChange={setMealType} size="sm" className="mb-4" />

      <input
        ref={cameraRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        capture="environment"
        className="hidden"
        onChange={pickFile}
      />
      <input
        ref={galleryRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="hidden"
        onChange={pickFile}
      />

      {!result && !saved && (
        <Card className="mb-3">
          {preview ? (
            <div className="relative overflow-hidden rounded-3xl">
              <img src={preview} alt="Tanlangan ovqat" className="h-56 w-full object-cover" />
              <button
                type="button"
                onClick={() => {
                  setFile(null);
                  setError(null);
                }}
                className="absolute right-2 top-2 grid h-8 w-8 place-items-center rounded-full bg-white/90 text-ink shadow-soft"
                aria-label="Rasmni olib tashlash"
              >
                <X size={15} />
              </button>
            </div>
          ) : (
            <div className="flex flex-col items-center rounded-3xl border border-dashed border-green/30 bg-cream/60 px-5 py-8 text-center">
              <span className="grid h-16 w-16 place-items-center rounded-full bg-green-soft text-green-dark">
                <Camera size={28} />
              </span>
              <p className="mt-3 text-[14px] font-extrabold text-ink">Taomingizni suratga oling</p>
              <p className="mt-1 max-w-[260px] text-[11.5px] leading-relaxed text-muted">
                Rasm aniq bo‘lsa, natija shunchalik ishonchli bo‘ladi. Porsiya taxminiy hisoblanadi.
              </p>
            </div>
          )}

          <div className="mt-3 grid grid-cols-2 gap-2">
            <Button variant="secondary" icon={Camera} onClick={() => cameraRef.current?.click()}>
              Kamera
            </Button>
            <Button variant="outline" icon={ImageIcon} onClick={() => galleryRef.current?.click()}>
              Galereya
            </Button>
          </div>

          <Button
            className="mt-2 w-full"
            icon={Sparkles}
            disabled={!file || busy}
            loading={busy}
            onClick={() => analyze()}
          >
            {busy ? "Tahlil qilinmoqda..." : "AI tahlil qilish"}
          </Button>

          <p className="mt-2 text-center text-[10.5px] leading-relaxed text-muted">
            Natijalar taxminiy. AI porsiya va tarkibni aniq bilmasligi mumkin.
          </p>
        </Card>
      )}

      {busy && !result && (
        <Card className="mb-3 flex items-center gap-3">
          <Loader2 size={20} className="animate-spin text-green" />
          <div>
            <p className="text-[12.5px] font-bold text-ink">AI rasmni tahlil qilmoqda</p>
            <p className="text-[11px] text-muted">Taom, porsiya va makroelementlar aniqlanmoqda...</p>
          </div>
        </Card>
      )}

      {error && (
        <div className="mb-3 space-y-3">
          <ErrorNote>{error.message}</ErrorNote>
          {error.data?.setup_required && (
            <SetupCard steps={error.data.setup_steps || []}>
              Kalit qo‘shilgach rasm tahlili ishlaydi. Hozircha qo‘lda kiritishdan foydalanishingiz mumkin.
            </SetupCard>
          )}
          {error.status === 403 && (
            <Button className="w-full" onClick={() => navigate("/premium")}>
              Tarifni yangilash
            </Button>
          )}
          <div className="grid grid-cols-2 gap-2">
            <Button variant="outline" icon={RefreshCw} onClick={() => analyze()} disabled={!file}>
              Qayta urinish
            </Button>
            <Button variant="secondary" onClick={() => setMode("manual")}>
              Qo‘lda kiritish
            </Button>
          </div>
        </div>
      )}

      {saved && (
        <Card className="mb-3 border-green/20 bg-green-soft/60">
          <div className="flex items-start gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-green-dark">
              <Check size={18} />
            </span>
            <div className="flex-1">
              <p className="text-[13px] font-extrabold text-forest">Saqlandi!</p>
              <p className="mt-0.5 text-[11.5px] text-forest/80">
                {saved.name} — {formatNumber(saved.calories)} kcal kunlik hisobga qo‘shildi.
              </p>
              <div className="mt-3 flex gap-2">
                <Button size="sm" onClick={() => navigate("/")}>
                  Bosh sahifa
                </Button>
                <Button size="sm" variant="outline" onClick={() => setSaved(null)}>
                  Yana qo‘shish
                </Button>
              </div>
            </div>
          </div>
        </Card>
      )}

      {result && analysis && !saved && (
        <div className="space-y-3">
          <Card className="p-4">
            <div className="relative overflow-hidden rounded-3xl">
              <img
                src={absoluteMedia(result.image_url)}
                alt={analysis.dish_name}
                className="h-52 w-full object-cover"
              />
              <div className="absolute left-3 top-3 flex gap-1.5">
                <Pill tone={confidence >= 55 ? "forest" : "amber"}>
                  {confidence >= 55 ? "Aniqlangan" : "Taxminiy"}
                </Pill>
              </div>
            </div>

            <div className="mt-3 flex items-start justify-between gap-2">
              <div className="min-w-0">
                <h2 className="text-[19px] font-extrabold leading-tight text-ink">
                  {form.name || analysis.dish_name}
                </h2>
                <p className="mt-0.5 text-[11px] text-muted">
                  {analysis.portion_grams ? `${analysis.portion_grams} g · ` : ""}Ishonch: {confidence}%
                </p>
              </div>
              <div className="shrink-0 text-right">
                <p className="text-[24px] font-extrabold leading-none text-forest">
                  {formatNumber(form.calories)}
                </p>
                <p className="text-[10px] font-semibold text-muted">kcal</p>
              </div>
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2">
              {[
                { label: "Oqsil", value: form.protein_g },
                { label: "Yog‘", value: form.fat_g },
                { label: "Uglevod", value: form.carbs_g },
              ].map((macro) => (
                <div key={macro.label} className="rounded-2xl bg-canvas p-2.5 text-center">
                  <p className="text-[15px] font-extrabold text-ink">
                    {Number(macro.value || 0).toFixed(1).replace(".0", "")} g
                  </p>
                  <p className="text-[10px] text-muted">{macro.label}</p>
                </div>
              ))}
            </div>
          </Card>

          {analysis.advice && (
            <div className="flex items-start gap-2.5 rounded-3xl bg-green-soft px-4 py-3.5">
              <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full bg-white text-green-dark">
                <Info size={16} />
              </span>
              <div>
                <p className="text-[12px] font-extrabold text-forest">Maslahat</p>
                <p className="mt-0.5 text-[12px] leading-relaxed text-forest/85">{analysis.advice}</p>
              </div>
            </div>
          )}

          {analysis.needs_clarification && analysis.clarifying_question && (
            <div className="flex items-start gap-2.5 rounded-3xl bg-amber-50 px-4 py-3.5 text-amber-800">
              <Info size={16} className="mt-0.5 shrink-0" />
              <p className="text-[12px] leading-relaxed">{analysis.clarifying_question}</p>
            </div>
          )}

          {editing && (
            <Card className="space-y-3">
              <Field label="Taom nomi">
                <input
                  className="input"
                  value={form.name}
                  onChange={(event) => setForm({ ...form, name: event.target.value })}
                />
              </Field>
              <div className="grid grid-cols-2 gap-2">
                <Field label="Porsiya (g)">
                  <input
                    type="number"
                    className="input"
                    value={form.portion_grams}
                    onChange={(event) => setForm({ ...form, portion_grams: event.target.value })}
                  />
                </Field>
                <Field label="Kaloriya (kcal)">
                  <input
                    type="number"
                    className="input"
                    value={form.calories}
                    onChange={(event) => setForm({ ...form, calories: event.target.value })}
                  />
                </Field>
                <Field label="Oqsil (g)">
                  <input
                    type="number"
                    className="input"
                    value={form.protein_g}
                    onChange={(event) => setForm({ ...form, protein_g: event.target.value })}
                  />
                </Field>
                <Field label="Yog‘ (g)">
                  <input
                    type="number"
                    className="input"
                    value={form.fat_g}
                    onChange={(event) => setForm({ ...form, fat_g: event.target.value })}
                  />
                </Field>
                <Field label="Uglevod (g)">
                  <input
                    type="number"
                    className="input"
                    value={form.carbs_g}
                    onChange={(event) => setForm({ ...form, carbs_g: event.target.value })}
                  />
                </Field>
              </div>
            </Card>
          )}

          <div className="grid grid-cols-2 gap-2">
            <Button icon={Pencil} variant="outline" onClick={() => setEditing((value) => !value)}>
              {editing ? "Yopish" : "Tahrirlash"}
            </Button>
            <Button
              icon={RefreshCw}
              variant="secondary"
              onClick={() => {
                if (window.confirm("Qayta tahlil yangi limit sarflaydi. Davom etasizmi?")) analyze();
              }}
            >
              Qayta tahlil
            </Button>
          </div>
          <Button className="w-full" size="lg" icon={Save} loading={busy} onClick={saveAnalysis}>
            Saqlash
          </Button>
          <p className="text-center text-[10.5px] leading-relaxed text-muted">
            Natija taxminiy. Saqlashdan oldin porsiya va tarkibni tekshiring.
          </p>
        </div>
      )}

      {mode === "manual" && (
        <ManualEntry
          mealType={mealType}
          onSaved={() => {
            today.reload();
            setMode("photo");
            show("Ovqat qo‘shildi");
          }}
          onClose={() => setMode("photo")}
        />
      )}

      {!result && !saved && mode === "photo" && (
        <button
          type="button"
          onClick={() => setMode("manual")}
          className="tap mt-1 flex w-full items-center gap-3 rounded-3xl bg-white p-4 text-left shadow-soft"
        >
          <span className="grid h-10 w-10 place-items-center rounded-2xl bg-green-soft text-green-dark">
            <Plus size={18} />
          </span>
          <span className="flex-1">
            <span className="block text-[12.5px] font-extrabold text-ink">Qo‘lda kiritish</span>
            <span className="block text-[11px] text-muted">Bazadan taom tanlang yoki o‘zingiz kiriting</span>
          </span>
          <ChevronRight size={16} className="text-muted" />
        </button>
      )}

      <div className="mt-6">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-[16px] font-extrabold text-ink">Bugungi ovqatlar</h2>
          <span className="text-[11px] font-semibold text-muted">
            {today.data?.summary ? `${formatNumber(today.data.summary.totals.calories)} kcal` : ""}
          </span>
        </div>
        {today.loading && <Skeleton className="h-20 w-full" />}
        {!today.loading && (today.data?.meals || []).length === 0 && (
          <EmptyState
            icon={UtensilsCrossed}
            title="Bugun hali ovqat yo‘q"
            text="Rasmga oling yoki qo‘lda kiriting — kunlik kaloriya avtomatik yangilanadi."
          />
        )}
        <div className="space-y-2">
          {(today.data?.meals || []).map((meal) => (
            <div key={meal.id} className="flex items-center gap-3 rounded-2xl bg-white p-2.5 shadow-soft">
              <div className="h-12 w-12 overflow-hidden rounded-xl bg-green-soft">
                {meal.image_url ? (
                  <img src={absoluteMedia(meal.image_url)} alt={meal.name} className="h-full w-full object-cover" />
                ) : (
                  <div className="grid h-full place-items-center text-green-dark">
                    <UtensilsCrossed size={18} />
                  </div>
                )}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-[12.5px] font-bold text-ink">{meal.name}</p>
                <p className="text-[10.5px] text-muted">
                  {mealTypeLabel(meal.meal_type)} · {formatNumber(meal.calories)} kcal
                </p>
              </div>
              <button
                type="button"
                onClick={() => removeMeal(meal)}
                className="grid h-8 w-8 place-items-center rounded-full bg-rose-50 text-rose-500"
                aria-label="O‘chirish"
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function ManualEntry({ mealType, onSaved, onClose }) {
  const [query, setQuery] = useState("");
  const [foods, setFoods] = useState([]);
  const [selected, setSelected] = useState(null);
  const [grams, setGrams] = useState("150");
  const [name, setName] = useState("");
  const [calories, setCalories] = useState("");
  const [custom, setCustom] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      api(`/meals/foods/?q=${encodeURIComponent(query)}`)
        .then((data) => active && setFoods(data.foods || []))
        .catch(() => active && setFoods([]));
    }, 250);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [query]);

  const computed = selected
    ? {
        calories: Math.round((selected.calories_per_100g * Number(grams || 0)) / 100),
        protein_g: ((Number(selected.protein_per_100g) * Number(grams || 0)) / 100).toFixed(1),
        fat_g: ((Number(selected.fat_per_100g) * Number(grams || 0)) / 100).toFixed(1),
        carbs_g: ((Number(selected.carbs_per_100g) * Number(grams || 0)) / 100).toFixed(1),
      }
    : null;

  const submit = async () => {
    setError("");
    setSaving(true);
    try {
      const body = custom
        ? {
            name,
            meal_type: mealType,
            portion_grams: Number(grams) || 100,
            calories: Number(calories || 0),
          }
        : {
            food_id: selected.id,
            meal_type: mealType,
            portion_grams: Number(grams) || 100,
          };
      if (custom && (!name.trim() || calories === "")) {
        setError("Taom nomi va kaloriyani kiriting.");
        setSaving(false);
        return;
      }
      if (!custom && !selected) {
        setError("Bazadan taom tanlang.");
        setSaving(false);
        return;
      }
      await api("/meals/entries/", { method: "POST", body });
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card className="mt-3">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-[14px] font-extrabold text-ink">Qo‘lda kiritish</h3>
        <button type="button" onClick={onClose} className="text-[11px] font-bold text-muted">
          Yopish
        </button>
      </div>

      <div className="mb-3 flex rounded-full bg-canvas p-1">
        <button
          type="button"
          onClick={() => setCustom(false)}
          className={cx(
            "flex-1 rounded-full px-3 py-2 text-[11.5px] font-bold",
            !custom ? "bg-white text-forest shadow-soft" : "text-muted"
          )}
        >
          Bazadan tanlash
        </button>
        <button
          type="button"
          onClick={() => setCustom(true)}
          className={cx(
            "flex-1 rounded-full px-3 py-2 text-[11.5px] font-bold",
            custom ? "bg-white text-forest shadow-soft" : "text-muted"
          )}
        >
          O‘zim kiritaman
        </button>
      </div>

      {custom ? (
        <div className="space-y-3">
          <Field label="Taom nomi">
            <input className="input" value={name} onChange={(event) => setName(event.target.value)} placeholder="Masalan: uy oshi" />
          </Field>
          <div className="grid grid-cols-2 gap-2">
            <Field label="Porsiya (g)">
              <input type="number" className="input" value={grams} onChange={(event) => setGrams(event.target.value)} />
            </Field>
            <Field label="Kaloriya (kcal)">
              <input type="number" className="input" value={calories} onChange={(event) => setCalories(event.target.value)} />
            </Field>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="relative">
            <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-muted" />
            <input
              className="input pl-10"
              placeholder="Taom qidirish (osh, tuxum, olma...)"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </div>
          <div className="no-scrollbar max-h-56 space-y-1.5 overflow-y-auto">
            {foods.map((food) => (
              <button
                key={food.id}
                type="button"
                onClick={() => {
                  setSelected(food);
                  setGrams(String(food.default_serving_g || 100));
                }}
                className={cx(
                  "flex w-full items-center justify-between rounded-2xl border px-3 py-2.5 text-left transition",
                  selected?.id === food.id ? "border-green bg-green-soft/70" : "border-line bg-white"
                )}
              >
                <span>
                  <span className="block text-[12px] font-bold text-ink">{food.name_uz}</span>
                  <span className="block text-[10px] text-muted">{food.calories_per_100g} kcal / 100 g</span>
                </span>
                {selected?.id === food.id && <Check size={15} className="text-green-dark" />}
              </button>
            ))}
            {foods.length === 0 && (
              <p className="py-4 text-center text-[11.5px] text-muted">Taom topilmadi. O‘zingiz kiritishingiz mumkin.</p>
            )}
          </div>

          {selected && (
            <div className="rounded-2xl bg-canvas p-3">
              <div className="flex items-center justify-between">
                <span className="text-[11.5px] font-semibold text-muted">Porsiya (g)</span>
                <input
                  type="number"
                  className="w-24 rounded-xl border border-line bg-white px-3 py-2 text-right text-[13px] font-bold"
                  value={grams}
                  onChange={(event) => setGrams(event.target.value)}
                />
              </div>
              <div className="mt-2 flex items-center justify-between">
                <span className="text-[11.5px] text-muted">Hisoblangan kaloriya</span>
                <span className="text-[15px] font-extrabold text-forest">{formatNumber(computed?.calories)} kcal</span>
              </div>
              <p className="mt-1 text-[10.5px] text-muted">
                Oqsil {computed?.protein_g} g · Yog‘ {computed?.fat_g} g · Uglevod {computed?.carbs_g} g
              </p>
            </div>
          )}
        </div>
      )}

      {error && <p className="mt-2 text-[11px] font-semibold text-rose-500">{error}</p>}

      <Button className="mt-3 w-full" icon={Save} loading={saving} onClick={submit}>
        Qo‘shish
      </Button>
    </Card>
  );
}
