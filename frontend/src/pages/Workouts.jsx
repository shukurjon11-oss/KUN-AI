import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Clock, Dumbbell, Play, ShieldAlert, Square, Timer } from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  PageHeader,
  Pill,
  Segmented,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber, minutesBetween } from "../utils/format";

const CATEGORY_LABELS = {
  all: "Barchasi",
  chest: "Ko‘krak",
  abs: "Qorin",
  legs: "Oyoq",
  arms: "Qo‘l",
  shoulders: "Yelka",
  back: "Bel",
  cardio: "Kardio",
  full_body: "Umumiy tana",
};

export default function Workouts() {
  const navigate = useNavigate();
  const { show } = useToast();
  const [audience, setAudience] = useState("male");
  const [programIndex, setProgramIndex] = useState(0);
  const [category, setCategory] = useState("all");
  const [session, setSession] = useState(null);
  const [elapsed, setElapsed] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const planApi = useApi(`/workouts/plan/?audience=${audience}`);
  const catalogApi = useApi("/workouts/exercises/");

  const programs = planApi.data?.programs || [];
  const program = programs[programIndex] || programs[0];

  useEffect(() => {
    setProgramIndex(0);
  }, [audience]);

  useEffect(() => {
    if (!session) return undefined;
    const timer = setInterval(() => setElapsed(minutesBetween(session.started_at)), 15000);
    setElapsed(minutesBetween(session.started_at));
    return () => clearInterval(timer);
  }, [session]);

  const catalog = useMemo(() => {
    const items = catalogApi.data?.exercises || [];
    if (category === "all") return items.slice(0, 12);
    return items.filter((item) => item.category === category);
  }, [catalogApi.data, category]);

  const startWorkout = async () => {
    if (!program) return;
    setBusy(true);
    setError("");
    try {
      const response = await api("/workouts/sessions/", {
        method: "POST",
        body: {
          name: program.title,
          program_key: program.key,
          exercises: program.exercises.map((item) => ({
            id: item.id,
            name: item.name,
            sets: item.sets,
            reps: item.reps,
          })),
        },
      });
      setSession(response.session);
      show("Mashg‘ulot boshlandi. Omad!");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const finishWorkout = async () => {
    if (!session) return;
    setBusy(true);
    try {
      const response = await api(`/workouts/sessions/${session.id}/finish/`, { method: "POST" });
      show(`Mashg‘ulot yakunlandi: ${response.session.duration_minutes} daqiqa`);
      setSession(null);
      setElapsed(0);
    } catch (err) {
      show(err.message, "error");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Mashqlar"
        subtitle="Tayyorgarlik darajangizga mos dastur"
        back={() => navigate("/")}
        action={<Pill tone="green">{planApi.data?.level === "beginner" ? "Boshlovchi" : planApi.data?.level === "intermediate" ? "O‘rta" : "Ilg‘or"}</Pill>}
      />

      <Segmented
        value={audience}
        onChange={setAudience}
        options={[
          { value: "male", label: "Erkaklar" },
          { value: "female", label: "Ayollar" },
        ]}
        className="mb-3"
      />
      <p className="mb-4 text-center text-[10px] text-muted">
        Bu faqat tavsiya. Mashqlar jinsga qarab cheklanmaydi — maqsad va tayyorgarlik muhim.
      </p>

      {planApi.loading && <Skeleton className="h-56 w-full" />}
      {planApi.error && <ErrorNote>{planApi.error.message}</ErrorNote>}

      {program && (
        <>
          <div className="relative overflow-hidden rounded-4xl shadow-card">
            <img src={`/${program.image}`} alt={program.title} className="h-52 w-full object-cover" />
            <div className="absolute inset-0 bg-gradient-to-t from-forest/90 via-forest/30 to-transparent" />
            <div className="absolute inset-x-4 bottom-4 text-white">
              <p className="text-[10.5px] font-bold uppercase tracking-wider text-white/70">
                {program.subtitle}
              </p>
              <h2 className="mt-0.5 text-[22px] font-extrabold leading-tight">{program.title}</h2>
              <div className="mt-1 flex items-center gap-3 text-[11px] text-white/85">
                <span className="flex items-center gap-1">
                  <Clock size={12} /> {program.duration_min} daqiqa
                </span>
                <span className="flex items-center gap-1">
                  <Dumbbell size={12} /> {program.exercises.length} mashq
                </span>
              </div>
            </div>
            <button
              type="button"
              onClick={startWorkout}
              disabled={busy || Boolean(session)}
              className="tap absolute right-4 top-4 grid h-12 w-12 place-items-center rounded-full bg-white/95 text-forest shadow-lg disabled:opacity-60"
              aria-label="Mashqni boshlash"
            >
              <Play size={20} fill="currentColor" />
            </button>
          </div>

          {programs.length > 1 && (
            <div className="no-scrollbar mt-3 flex gap-2 overflow-x-auto pb-1">
              {programs.map((item, index) => (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => setProgramIndex(index)}
                  className={cx(
                    "tap shrink-0 rounded-full px-3.5 py-2 text-[11.5px] font-bold",
                    programIndex === index ? "bg-forest text-white" : "bg-white text-muted shadow-soft"
                  )}
                >
                  {item.title}
                </button>
              ))}
            </div>
          )}

          {planApi.data?.safety_notice && (
            <div className="mt-3 flex items-start gap-2 rounded-2xl border border-amber-100 bg-amber-50 px-3.5 py-3">
              <ShieldAlert size={15} className="mt-0.5 shrink-0 text-amber-500" />
              <p className="text-[11px] leading-relaxed text-amber-800">{planApi.data.safety_notice}</p>
            </div>
          )}

          <h3 className="mb-2 mt-5 text-[16px] font-extrabold text-ink">Mashqlar ro‘yxati</h3>
          <div className="space-y-2">
            {program.exercises.map((exercise, index) => (
              <div key={exercise.id} className="flex items-center gap-3 rounded-2xl bg-white p-2.5 shadow-soft">
                <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-green-soft text-[11px] font-extrabold text-forest">
                  {index + 1}
                </span>
                <div className="h-12 w-12 shrink-0 overflow-hidden rounded-xl">
                  <img src={`/${exercise.image}`} alt={exercise.name} className="h-full w-full object-cover" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-[12.5px] font-bold text-ink">{exercise.name}</p>
                  <p className="text-[10.5px] text-muted">
                    {exercise.sets} x {exercise.reps} · {exercise.rest_seconds}s dam
                  </p>
                </div>
                <span className="shrink-0 text-[10px] font-semibold text-muted">
                  {exercise.category_label}
                </span>
              </div>
            ))}
          </div>

          {session ? (
            <Card className="mt-4 border-green/20 bg-green-soft/70">
              <div className="flex items-center gap-3">
                <span className="grid h-10 w-10 place-items-center rounded-full bg-white text-green-dark">
                  <Timer size={18} />
                </span>
                <div className="flex-1">
                  <p className="text-[12.5px] font-extrabold text-forest">Mashg‘ulot davom etmoqda</p>
                  <p className="text-[11px] text-forest/75">{elapsed} daqiqa · {session.name}</p>
                </div>
                <Button size="sm" variant="danger" icon={Square} loading={busy} onClick={finishWorkout}>
                  Tugatish
                </Button>
              </div>
            </Card>
          ) : (
            <Button className="mt-4 w-full" size="lg" icon={Play} loading={busy} onClick={startWorkout}>
              Mashqlarni boshlash
            </Button>
          )}

          {error && <div className="mt-3"><ErrorNote>{error}</ErrorNote></div>}
        </>
      )}

      <div className="mt-7">
        <h3 className="mb-2 text-[16px] font-extrabold text-ink">Kategoriyalar</h3>
        <div className="no-scrollbar -mx-1 flex gap-2 overflow-x-auto px-1 pb-2">
          {Object.entries(CATEGORY_LABELS).map(([key, label]) => (
            <button
              key={key}
              type="button"
              onClick={() => setCategory(key)}
              className={cx(
                "tap shrink-0 rounded-full px-3.5 py-2 text-[11.5px] font-bold transition",
                category === key ? "bg-green text-white" : "bg-white text-muted shadow-soft"
              )}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="mt-1 space-y-2">
          {catalogApi.loading && <Skeleton className="h-16 w-full" />}
          {catalog.map((exercise) => (
            <div key={exercise.id} className="flex items-center gap-3 rounded-2xl bg-white p-2.5 shadow-soft">
              <div className="h-12 w-12 shrink-0 overflow-hidden rounded-xl">
                <img src={`/${exercise.image}`} alt={exercise.name} className="h-full w-full object-cover" />
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-[12.5px] font-bold text-ink">{exercise.name}</p>
                <p className="text-[10.5px] text-muted">
                  {exercise.sets} x {exercise.reps} · {exercise.level_label}
                </p>
                <p className="text-[10px] text-muted">
                  {exercise.duration_min} daq · {exercise.rest_seconds}s dam olish
                </p>
                <p className="mt-0.5 line-clamp-2 text-[10px] leading-relaxed text-muted/90">
                  {exercise.instructions}
                </p>
              </div>
            </div>
          ))}
          {!catalogApi.loading && catalog.length === 0 && (
            <p className="py-6 text-center text-[11.5px] text-muted">
              Bu kategoriyada mashq topilmadi.
            </p>
          )}
        </div>
      </div>

      <p className="mt-5 text-center text-[10px] leading-relaxed text-muted">
        Og‘riq sezsangiz mashqni to‘xtating. Jarohat yoki surunkali kasallik bo‘lsa, shifokor bilan
        maslahatlashing.
      </p>
    </div>
  );
}
