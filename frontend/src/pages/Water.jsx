import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Check, Droplet, GlassWater, Minus, Plus, Trash2 } from "lucide-react";

import {
  Button,
  Card,
  EmptyState,
  ErrorNote,
  PageHeader,
  Pill,
  ProgressRing,
  Skeleton,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatDecimal, formatNumber, formatTime } from "../utils/format";

export default function Water() {
  const navigate = useNavigate();
  const { show } = useToast();
  const { data, loading, error, reload } = useApi("/hydration/today/");
  const [busy, setBusy] = useState(false);

  const add = async (amount) => {
    setBusy(true);
    try {
      await api("/hydration/logs/", { method: "POST", body: { amount_ml: amount } });
      reload();
      show(`${amount} ml suv qayd etildi`);
    } catch (err) {
      show(err.message, "error");
    } finally {
      setBusy(false);
    }
  };

  const remove = async (log) => {
    try {
      await api(`/hydration/logs/${log.id}/`, { method: "DELETE" });
      reload();
    } catch (err) {
      show(err.message, "error");
    }
  };

  const remaining = data ? data.remaining_ml : 0;

  return (
    <div className="page animate-fade-up">
      <PageHeader
        title="Suv nazorati"
        subtitle="Sizning normangiz — shaxsiy hisoblanadi"
        back={() => navigate("/")}
        action={<Pill tone="blue">Bugun</Pill>}
      />

      {loading && <Skeleton className="h-64 w-full" />}
      {error && <ErrorNote>{error.message}</ErrorNote>}

      {data && (
        <>
          <Card className="flex flex-col items-center pb-5 pt-6">
            <ProgressRing value={data.total_ml} max={data.goal_ml} size={190} stroke={14} color="#0EA5E9">
              <div>
                <span className="mx-auto mb-1 grid h-9 w-9 place-items-center rounded-full bg-sky-50">
                  <Droplet size={18} className="text-sky-500" fill="#BAE6FD" />
                </span>
                <p className="text-[30px] font-extrabold leading-none text-ink">
                  {formatDecimal(data.total_ml / 1000)}
                  <span className="text-[15px] font-bold text-muted"> L</span>
                </p>
                <p className="mt-1 text-[11px] font-semibold text-muted">
                  maqsad {formatDecimal(data.goal_ml / 1000)} L
                </p>
              </div>
            </ProgressRing>

            <p className="mt-3 text-center text-[12px] text-muted">
              {remaining > 0 ? (
                <>
                  Yana <b className="text-ink">{formatNumber(remaining)} ml</b> ichish kerak
                </>
              ) : (
                <span className="font-bold text-green-dark">Bugungi maqsad bajarildi! 🎉</span>
              )}
            </p>

            <div className="mt-4 grid w-full grid-cols-2 gap-2">
              <Button icon={Plus} loading={busy} onClick={() => add(250)}>
                + 250 ml
              </Button>
              <Button variant="secondary" icon={Plus} loading={busy} onClick={() => add(500)}>
                + 500 ml
              </Button>
            </div>
            <Button
              variant="dark"
              className="mt-2 w-full"
              icon={Check}
              loading={busy}
              onClick={() => add(250)}
            >
              Ichdim
            </Button>
            <button
              type="button"
              onClick={() => show("Eslatma 30 daqiqadan keyin qayta yuboriladi", "info")}
              className="mt-2 text-[11px] font-semibold text-muted underline-offset-2 hover:underline"
            >
              Hozir icholmayman
            </button>
          </Card>

          <div className="mt-3 grid grid-cols-3 gap-2">
            {[250, 300, 500].map((amount) => (
              <button
                key={amount}
                type="button"
                onClick={() => add(amount)}
                className="tap flex flex-col items-center gap-1 rounded-2xl bg-white py-3 shadow-soft"
              >
                <GlassWater size={20} className="text-sky-500" />
                <span className="text-[11.5px] font-bold text-ink">{amount} ml</span>
              </button>
            ))}
          </div>

          <div className="mt-5">
            <h3 className="mb-2 text-[15px] font-extrabold text-ink">Bugungi yozuvlar</h3>
            {data.logs.length === 0 ? (
              <EmptyState
                icon={Droplet}
                title="Hali suv qayd etilmagan"
                text="Yuqoridagi tugmalar orqali birinchi stakanni qo‘shing."
              />
            ) : (
              <div className="space-y-2">
                {data.logs.map((log) => (
                  <div key={log.id} className="flex items-center gap-3 rounded-2xl bg-white p-2.5 shadow-soft">
                    <span className="grid h-9 w-9 place-items-center rounded-xl bg-sky-50 text-sky-500">
                      <Droplet size={15} />
                    </span>
                    <div className="flex-1">
                      <p className="text-[12.5px] font-bold text-ink">{log.amount_ml} ml</p>
                      <p className="text-[10.5px] text-muted">{formatTime(log.logged_at)}</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => remove(log)}
                      className="grid h-8 w-8 place-items-center rounded-full bg-rose-50 text-rose-500"
                      aria-label="O‘chirish"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="mt-4 flex items-start gap-2.5 rounded-3xl bg-green-soft px-4 py-3.5">
            <Minus size={16} className="mt-0.5 shrink-0 text-green-dark" />
            <p className="text-[11.5px] leading-relaxed text-forest">
              Norma vazningiz va faolligingizga qarab hisoblanadi. Haddan ziyod suv ichish ham
              zararli — belgilangan miqdorga rioya qiling.
            </p>
          </div>
        </>
      )}
    </div>
  );
}
