import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Check, Moon, Save, Trash2 } from "lucide-react";

import {
  Button,
  Card,
  ErrorNote,
  Field,
  PageHeader,
  Pill,
  Skeleton,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatDecimal, formatDate, toDateTimeLocal } from "../utils/format";

const WEEKDAY_SHORT = ["Ya", "Du", "Se", "Ch", "Pa", "Ju", "Sh"];

export default function Sleep() {
  const navigate = useNavigate();
  const { show } = useToast();
  const stats = useApi("/sleep/logs/?days=7");
  const recommendation = useApi("/sleep/recommendation/");

  const [bedtime, setBedtime] = useState("");
  const [wakeTime, setWakeTime] = useState("");
  const [quality, setQuality] = useState(4);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const now = new Date();
    const bed = new Date(now);
    bed.setHours(22, 30, 0, 0);
    if (bed > now) bed.setDate(bed.getDate() - 1);
    const wake = new Date(bed);
    wake.setHours(6, 30, 0, 0);
    wake.setDate(wake.getDate() + 1);
    if (wake > now) wake.setTime(now.getTime());
    setBedtime(toDateTimeLocal(bed));
    setWakeTime(toDateTimeLocal(wake));
  }, []);

  const save = async () => {
    setSaving(true);
    setError("");
    try {
      await api("/sleep/logs/", {
        method: "POST",
        body: {
          bedtime: new Date(bedtime).toISOString(),
          wake_time: new Date(wakeTime).toISOString(),
          quality: Number(quality),
        },
      });
      stats.reload();
      show("Uyqu yozuvi saqlandi");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const remove = async (id) => {
    try {
      await api(`/sleep/logs/${id}/`, { method: "DELETE" });
      stats.reload();
      show("O‘chirildi");
    } catch (err) {
      show(err.message, "error");
    }
  };

  const series = (stats.data?.series || []).map((item) => ({
    ...item,
    label: WEEKDAY_SHORT[new Date(`${item.date}T00:00:00`).getDay()],
  }));

  const latest = stats.data?.latest;

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Uyqu nazorati"
        subtitle="Uyqu davomiyligi va sifati"
        back={() => navigate("/")}
        action={<Pill tone="purple">7 kun</Pill>}
      />

      {stats.loading && <Skeleton className="h-64 w-full" />}
      {stats.error && <ErrorNote>{stats.error.message}</ErrorNote>}

      {stats.data && (
        <>
          <Card className="bg-gradient-to-br from-violet-50 to-white">
            <div className="flex items-center gap-3">
              <span className="grid h-12 w-12 place-items-center rounded-2xl bg-violet-100 text-violet-500">
                <Moon size={22} />
              </span>
              <div>
                <p className="text-[12px] font-semibold text-muted">Tavsiya etilgan uyqu</p>
                <p className="text-[20px] font-extrabold text-ink">
                  {recommendation.data?.recommended_min || stats.data.recommended_min}–
                  {recommendation.data?.recommended_max || stats.data.recommended_max} soat
                </p>
              </div>
            </div>
            <div className="mt-3 grid grid-cols-3 gap-2 text-center">
              <div className="rounded-2xl bg-white p-2.5">
                <p className="text-[16px] font-extrabold text-ink">{formatDecimal(stats.data.average_hours)}</p>
                <p className="text-[10px] text-muted">O‘rtacha soat</p>
              </div>
              <div className="rounded-2xl bg-white p-2.5">
                <p className="text-[16px] font-extrabold text-ink">{stats.data.nights_recorded}</p>
                <p className="text-[10px] text-muted">Qayd etilgan</p>
              </div>
              <div className="rounded-2xl bg-white p-2.5">
                <p className="text-[16px] font-extrabold text-ink">
                  {latest ? formatDecimal(latest.duration_hours) : "—"}
                </p>
                <p className="text-[10px] text-muted">Oxirgi uyqu</p>
              </div>
            </div>
          </Card>

          <Card className="mt-3 space-y-3">
            <h3 className="text-[14px] font-extrabold text-ink">Uyquni qayd etish</h3>
            <div className="grid grid-cols-2 gap-2">
              <Field label="Qachon uxladingiz">
                <input
                  type="datetime-local"
                  className="input px-3 text-[12px]"
                  value={bedtime}
                  onChange={(event) => setBedtime(event.target.value)}
                />
              </Field>
              <Field label="Qachon uyg‘ondingiz">
                <input
                  type="datetime-local"
                  className="input px-3 text-[12px]"
                  value={wakeTime}
                  onChange={(event) => setWakeTime(event.target.value)}
                />
              </Field>
            </div>
            <div>
              <span className="label">Uyqu sifati</span>
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5].map((value) => (
                  <button
                    key={value}
                    type="button"
                    onClick={() => setQuality(value)}
                    className={`tap flex-1 rounded-2xl py-2.5 text-[12px] font-bold ${
                      quality === value ? "bg-violet-500 text-white" : "bg-canvas text-muted"
                    }`}
                  >
                    {value}
                  </button>
                ))}
              </div>
            </div>
            {error && <ErrorNote>{error}</ErrorNote>}
            <Button className="w-full" icon={Save} loading={saving} onClick={save}>
              Saqlash
            </Button>
            {latest && (
              <button
                type="button"
                onClick={() => remove(latest.id)}
                className="flex w-full items-center justify-center gap-1.5 text-[11px] font-semibold text-rose-500"
              >
                <Trash2 size={13} /> Oxirgi yozuvni o‘chirish
              </button>
            )}
          </Card>

          <Card className="mt-3">
            <h3 className="text-[14px] font-extrabold text-ink">Haftalik dinamika</h3>
            <p className="mb-2 text-[11px] text-muted">Soatlarda ifodalangan uyqu</p>
            <div className="h-[190px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={series} margin={{ top: 8, right: 6, left: -24, bottom: 0 }}>
                  <CartesianGrid vertical={false} stroke="#EDF5F0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <YAxis domain={[0, 12]} tick={{ fontSize: 10, fill: "#6B7F76" }} axisLine={false} tickLine={false} />
                  <Tooltip
                    contentStyle={{ borderRadius: 14, border: "1px solid #E4EFE8", fontSize: 11 }}
                    formatter={(value) => [`${formatDecimal(value)} soat`, "Uyqu"]}
                  />
                  <ReferenceLine y={stats.data.recommended_min} stroke="#94A3B8" strokeDasharray="4 4" />
                  <Bar dataKey="hours" fill="#8B5CF6" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-2 space-y-1.5">
              {latest && (
                <div className="flex items-center justify-between rounded-2xl bg-canvas px-3 py-2">
                  <span className="text-[11px] text-muted">
                    {formatDate(latest.date)} · sifat {latest.quality_label}
                  </span>
                  <span className="flex items-center gap-1 text-[11.5px] font-bold text-ink">
                    <Check size={13} className="text-green-dark" /> {formatDecimal(latest.duration_hours)} soat
                  </span>
                </div>
              )}
            </div>
          </Card>

          <div className="mt-4 rounded-3xl bg-violet-50 px-4 py-4">
            <p className="text-[12px] font-extrabold text-violet-900">Yaxshi uyqu uchun maslahatlar</p>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-relaxed text-violet-900/80">
              {(recommendation.data?.tips || [
                "Uxlashdan 1 soat oldin og‘ir ovqat va kofe ichmang.",
                "Xonani salqin va qorong‘i saqlang.",
              ]).map((tip) => (
                <li key={tip}>• {tip}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}
