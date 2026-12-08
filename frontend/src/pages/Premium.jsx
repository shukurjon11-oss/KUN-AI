import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, Check, Crown, Loader2, Sparkles, X } from "lucide-react";

import {
  Button,
  ErrorNote,
  Pill,
  Segmented,
  Sheet,
  Skeleton,
  cx,
  useToast,
} from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber } from "../utils/format";

const PLAN_THEMES = {
  free: {
    card: "bg-white text-ink",
    feature: "text-ink/75",
    check: "text-green-dark",
    title: "text-ink",
    price: "text-ink",
    button: "secondary",
  },
  pro: {
    card: "bg-gradient-to-br from-[#1FB257] to-[#12813D] text-white",
    feature: "text-white/85",
    check: "text-white",
    title: "text-white",
    price: "text-white",
    button: "white",
  },
  pro_plus: {
    card: "bg-gradient-to-br from-[#0B3D22] to-[#062A16] text-white ring-1 ring-amber-300/40",
    feature: "text-white/80",
    check: "text-amber-300",
    title: "text-amber-200",
    price: "text-white",
    button: "white",
  },
};

export default function Premium() {
  const navigate = useNavigate();
  const { show } = useToast();
  const plansApi = useApi("/subscriptions/plans/");
  const currentApi = useApi("/subscriptions/me/");

  const [period, setPeriod] = useState("month");
  const [busyPlan, setBusyPlan] = useState(null);
  const [error, setError] = useState("");
  const [sheet, setSheet] = useState(null);

  const currentCode = currentApi.data?.plan?.code || "free";
  const plans = plansApi.data?.plans || [];

  const checkout = async (plan) => {
    setBusyPlan(plan.code);
    setError("");
    try {
      const response = await api("/subscriptions/checkout/", {
        method: "POST",
        body: { plan_code: plan.code, period },
      });
      if (response.payment?.status === "paid") {
        show("Obuna faollashtirildi!");
        currentApi.reload();
        setSheet({
          title: "To‘lov muvaffaqiyatli",
          message: response.provider?.instruction,
          success: true,
        });
      } else {
        setSheet({
          title: "To‘lovni yakunlang",
          message: response.provider?.instruction,
          url: response.provider?.checkout_url,
          success: false,
        });
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyPlan(null);
    }
  };

  const displayPrice = (plan) =>
    period === "year" ? plan.yearly_price_uzs : plan.price_uzs;

  return (
    <div className="-mt-4 min-h-screen bg-gradient-to-b from-[#14532D] via-[#0F4A29] to-[#08301C] px-5 pb-32 pt-4">
      <div className="animate-fade-up">
        <div className="flex items-center justify-between">
          <button
            type="button"
            onClick={() => navigate(-1)}
            className="grid h-10 w-10 place-items-center rounded-full bg-white/10 text-white"
            aria-label="Orqaga"
          >
            <ArrowLeft size={18} />
          </button>
          <Pill tone="amber">
            <Sparkles size={11} /> Premium
          </Pill>
        </div>

        <div className="mt-6 text-center text-white">
          <div className="mx-auto grid h-16 w-16 place-items-center rounded-3xl bg-white/10">
            <Crown size={30} className="text-amber-300" />
          </div>
          <h1 className="mt-3 text-[26px] font-extrabold leading-tight">Kun AI Premium</h1>
          <p className="mx-auto mt-1.5 max-w-[280px] text-[12px] leading-relaxed text-white/70">
            Yana ko‘proq imkoniyatlar va shaxsiy yondashuv!
          </p>
        </div>

        <Segmented
          value={period}
          onChange={setPeriod}
          options={[
            { value: "month", label: "Oy" },
            { value: "year", label: "Yil" },
          ]}
          className="mx-auto mt-5 max-w-[220px] !bg-white/10"
        />
        {period === "year" && (
          <p className="mt-2 text-center text-[10.5px] font-semibold text-amber-300">
            Yillik to‘lovda 2 oy sovg‘a 🎁
          </p>
        )}

        <div className="mt-5 space-y-2.5">
          {plansApi.loading && (
            <>
              <Skeleton className="h-28 w-full !bg-white/10" />
              <Skeleton className="h-52 w-full !bg-white/10" />
              <Skeleton className="h-52 w-full !bg-white/10" />
            </>
          )}

          {plans.map((plan) => {
            const theme = PLAN_THEMES[plan.code] || PLAN_THEMES.free;
            const isCurrent = currentCode === plan.code;
            const price = displayPrice(plan);
            return (
              <div
                key={plan.code}
                className={cx("rounded-3xl p-4 shadow-card", theme.card)}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center gap-1.5">
                      <h2 className={cx("text-[16px] font-extrabold", theme.title)}>{plan.name}</h2>
                      {plan.code === "pro" && (
                        <span className="rounded-full bg-white/20 px-2 py-0.5 text-[9px] font-bold uppercase tracking-wide">
                          Ommabop
                        </span>
                      )}
                    </div>
                    <p className={cx("text-[10.5px]", plan.code === "free" ? "text-muted" : "text-white/70")}>
                      {plan.tagline}
                    </p>
                  </div>
                  {isCurrent && <Pill tone="green">Joriy</Pill>}
                </div>

                <div className="mt-3 flex items-end gap-1">
                  {plan.code === "free" ? (
                    <p className={cx("text-[22px] font-extrabold leading-none", theme.price)}>Bepul</p>
                  ) : (
                    <>
                      <p className={cx("text-[24px] font-extrabold leading-none", theme.price)}>
                        {formatNumber(price)}
                      </p>
                      <span className={cx("text-[11px] font-semibold", theme.feature)}>
                        so‘m/{period === "year" ? "yil" : "oy"}
                      </span>
                    </>
                  )}
                </div>

                <ul className="mt-3 space-y-1.5">
                  {plan.features.map((feature) => (
                    <li key={feature} className={cx("flex items-start gap-1.5 text-[11px]", theme.feature)}>
                      <Check size={13} className={cx("mt-0.5 shrink-0", theme.check)} strokeWidth={3} />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>

                {plan.code === "free" ? (
                  <div className="mt-3 rounded-2xl bg-canvas px-3 py-2.5 text-center text-[11px] font-semibold text-muted">
                    Barcha yangi foydalanuvchilar uchun avtomatik
                  </div>
                ) : (
                  <Button
                    variant={theme.button}
                    className="mt-3 w-full"
                    loading={busyPlan === plan.code}
                    disabled={isCurrent}
                    onClick={() => checkout(plan)}
                  >
                    {isCurrent ? "Joriy tarif" : "Premium olish"}
                  </Button>
                )}
              </div>
            );
          })}
        </div>

        {error && (
          <div className="mt-3">
            <ErrorNote>{error}</ErrorNote>
          </div>
        )}

        <p className="mt-4 text-center text-[10px] leading-relaxed text-white/50">
          Obuna muddati tugagach tarif avtomatik Free holatiga qaytadi. To‘lov Click, Payme yoki
          boshqa mahalliy tizimlar orqali amalga oshiriladi. Tarif va limitlar serverda tekshiriladi.
        </p>
      </div>

      <Sheet open={Boolean(sheet)} onClose={() => setSheet(null)} title={sheet?.title || ""}>
        {sheet?.success ? (
          <div className="text-center">
            <span className="mx-auto grid h-14 w-14 place-items-center rounded-full bg-green-soft text-green-dark">
              <Check size={26} />
            </span>
            <p className="mt-3 text-[13px] font-bold text-ink">Obuna faollashtirildi</p>
            <p className="mt-1 text-[11.5px] leading-relaxed text-muted">{sheet.message}</p>
            <Button className="mt-4 w-full" onClick={() => navigate("/")}>
              Bosh sahifaga
            </Button>
          </div>
        ) : (
          <div>
            <p className="text-[12px] leading-relaxed text-muted">{sheet?.message}</p>
            {sheet?.url && (
              <Button
                className="mt-3 w-full"
                onClick={() => {
                  const app = window.Telegram?.WebApp;
                  if (app?.openLink) app.openLink(sheet.url);
                  else window.open(sheet.url, "_blank");
                }}
              >
                To‘lov sahifasini ochish
              </Button>
            )}
            <button
              type="button"
              onClick={() => setSheet(null)}
              className="mt-2 flex w-full items-center justify-center gap-1 text-[11px] font-semibold text-muted"
            >
              <X size={12} /> Yopish
            </button>
          </div>
        )}
      </Sheet>

      {busyPlan && (
        <div className="fixed inset-0 z-[65] grid place-items-center bg-forest/30 backdrop-blur-[2px]">
          <div className="flex items-center gap-2 rounded-2xl bg-white px-4 py-3 text-[12px] font-semibold shadow-lg">
            <Loader2 size={16} className="animate-spin text-green" /> To‘lov yaratilmoqda...
          </div>
        </div>
      )}
    </div>
  );
}
