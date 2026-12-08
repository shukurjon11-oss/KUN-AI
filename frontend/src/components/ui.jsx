import { createContext, useCallback, useContext, useMemo, useState } from "react";
import { AlertTriangle, Check, Info, Loader2, Lock, X } from "lucide-react";

import { haptic } from "../services/telegram";

export function cx(...values) {
  return values.filter(Boolean).join(" ");
}

export function Logo({ size = 34, withText = false, subtitle = null }) {
  return (
    <div className="flex items-center gap-2.5">
      <span
        className="grid shrink-0 place-items-center rounded-2xl bg-green-soft"
        style={{ width: size, height: size }}
      >
        <svg viewBox="0 0 64 64" width={size * 0.72} height={size * 0.72} aria-hidden="true">
          <path d="M32 56V30" stroke="#14532D" strokeWidth="3.4" strokeLinecap="round" />
          <path d="M32 42c-11 0-17-6.5-17-16 10.5 0 17 5.5 17 16Z" fill="#16A34A" />
          <path d="M32 32c0-10.5 6.5-17 17-17 0 10.5-6.5 17-17 17Z" fill="#22C55E" />
          <path d="M32 46c7.5 0 12 3.8 13.5 9" stroke="#16A34A" strokeWidth="3" strokeLinecap="round" />
          <path d="M47 12v8M43 16h8" stroke="#7ED957" strokeWidth="2.8" strokeLinecap="round" />
        </svg>
      </span>
      {withText && (
        <span className="leading-none">
          <span className="block text-[19px] font-extrabold tracking-tight text-forest">
            Kun AI
          </span>
          {subtitle && <span className="mt-1 block text-[11px] text-muted">{subtitle}</span>}
        </span>
      )}
    </div>
  );
}

const BUTTON_STYLES = {
  primary:
    "bg-gradient-to-b from-[#1FB257] to-green-dark text-white shadow-[0_12px_24px_-14px_rgba(22,163,74,0.9)] hover:brightness-[1.03]",
  secondary: "bg-green-soft text-forest hover:bg-green-mid",
  outline: "border border-line bg-white text-ink hover:border-green/40",
  dark: "bg-forest text-white hover:bg-[#0d3f22]",
  ghost: "text-forest hover:bg-green-soft/70",
  danger: "bg-red-50 text-red-600 border border-red-100",
  white: "bg-white text-forest shadow-soft hover:bg-cream",
};

const BUTTON_SIZES = {
  sm: "px-4 py-2.5 text-[13px] rounded-2xl gap-1.5",
  md: "px-5 py-3.5 text-[15px] rounded-2xl gap-2",
  lg: "px-6 py-4 text-[16px] rounded-3xl gap-2",
};

export function Button({
  children,
  variant = "primary",
  size = "md",
  loading = false,
  icon: Icon = null,
  className = "",
  type = "button",
  ...props
}) {
  return (
    <button
      type={type}
      className={cx(
        "tap inline-flex items-center justify-center font-bold disabled:cursor-not-allowed disabled:opacity-60",
        BUTTON_STYLES[variant] || BUTTON_STYLES.primary,
        BUTTON_SIZES[size] || BUTTON_SIZES.md,
        className
      )}
      disabled={loading || props.disabled}
      onClick={(event) => {
        haptic("light");
        props.onClick?.(event);
      }}
      {...props}
    >
      {loading ? <Loader2 size={18} className="animate-spin" /> : Icon && <Icon size={18} />}
      {children}
    </button>
  );
}

export function Card({ children, className = "", as: Tag = "section", ...props }) {
  return (
    <Tag className={cx("rounded-3xl border border-white bg-white shadow-card", className)} {...props}>
      {children}
    </Tag>
  );
}

export function SectionTitle({ title, action = null, className = "" }) {
  return (
    <div className={cx("mb-3 flex items-center justify-between", className)}>
      <h2 className="text-[17px] font-extrabold tracking-tight text-ink">{title}</h2>
      {action}
    </div>
  );
}

export function IconTile({ icon: Icon, tone = "green", size = "md" }) {
  const tones = {
    green: "bg-green-soft text-green-dark",
    blue: "bg-sky-50 text-sky-500",
    purple: "bg-violet-50 text-violet-500",
    amber: "bg-amber-50 text-amber-500",
    rose: "bg-rose-50 text-rose-500",
    forest: "bg-forest text-white",
  };
  const sizes = { sm: "h-8 w-8 rounded-xl", md: "h-11 w-11 rounded-2xl", lg: "h-12 w-12 rounded-2xl" };
  const iconSizes = { sm: 15, md: 20, lg: 22 };
  return (
    <span className={cx("grid shrink-0 place-items-center", tones[tone], sizes[size])}>
      <Icon size={iconSizes[size]} strokeWidth={2.2} />
    </span>
  );
}

export function ProgressRing({
  value = 0,
  max = 1,
  size = 152,
  stroke = 12,
  children,
  color = "#16A34A",
  track = "#E8F5E9",
  className = "",
}) {
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const ratio = max > 0 ? Math.min(1, Math.max(0, value / max)) : 0;
  const gradientId = useMemo(() => `ring-${Math.random().toString(36).slice(2)}`, []);

  return (
    <div className={cx("relative shrink-0", className)} style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <defs>
          <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#22C55E" />
            <stop offset="100%" stopColor="#15803D" />
          </linearGradient>
        </defs>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={track}
          strokeWidth={stroke}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color === "#16A34A" ? `url(#${gradientId})` : color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - ratio)}
          className="transition-all duration-700 ease-out"
        />
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center">{children}</div>
    </div>
  );
}

export function Field({ label, hint, children, className = "" }) {
  return (
    <label className={cx("block", className)}>
      {label && <span className="label">{label}</span>}
      {children}
      {hint && <span className="mt-1.5 block text-[11px] leading-snug text-muted">{hint}</span>}
    </label>
  );
}

export function Segmented({ options, value, onChange, className = "", size = "md" }) {
  return (
    <div className={cx("flex rounded-full bg-white p-1 shadow-soft", className)}>
      {options.map((option) => {
        const active = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            onClick={() => {
              haptic("light");
              onChange(option.value);
            }}
            className={cx(
              "tap flex-1 rounded-full font-bold transition",
              size === "sm" ? "px-3 py-2 text-[12px]" : "px-4 py-2.5 text-[13px]",
              active ? "bg-gradient-to-b from-[#1FB257] to-green-dark text-white shadow-soft" : "text-muted"
            )}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}

export function Pill({ children, tone = "green", className = "" }) {
  const tones = {
    green: "bg-green-soft text-green-dark",
    forest: "bg-forest text-white",
    amber: "bg-amber-50 text-amber-600",
    rose: "bg-rose-50 text-rose-600",
    blue: "bg-sky-50 text-sky-600",
    muted: "bg-canvas text-muted",
  };
  return <span className={cx("chip", tones[tone], className)}>{children}</span>;
}

export function PageHeader({ title, subtitle = null, back = null, action = null }) {
  return (
    <header className="mb-5 flex items-center gap-3">
      {back && (
        <button
          type="button"
          onClick={back}
          aria-label="Orqaga"
          className="tap grid h-10 w-10 place-items-center rounded-full bg-white text-ink shadow-soft"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
            <path d="M15 18l-6-6 6-6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      )}
      <div className="min-w-0 flex-1">
        <h1 className="truncate text-[16px] font-extrabold text-ink">{title}</h1>
        {subtitle && <p className="truncate text-[11px] text-muted">{subtitle}</p>}
      </div>
      {action}
    </header>
  );
}

export function Skeleton({ className = "" }) {
  return <div className={cx("animate-pulse rounded-2xl bg-green-soft/70", className)} />;
}

export function EmptyState({ icon: Icon, title, text, action = null }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-3xl border border-dashed border-green/25 bg-white/70 px-6 py-8 text-center">
      {Icon && (
        <span className="mb-3 grid h-14 w-14 place-items-center rounded-2xl bg-green-soft text-green-dark">
          <Icon size={24} />
        </span>
      )}
      <p className="text-[15px] font-bold text-ink">{title}</p>
      {text && <p className="mt-1 max-w-[260px] text-[12px] leading-relaxed text-muted">{text}</p>}
      {action && <div className="mt-4 w-full">{action}</div>}
    </div>
  );
}

export function LockedCard({ title, description, onUpgrade }) {
  return (
    <Card className="bg-gradient-to-br from-forest to-[#0C3B20] text-white">
      <div className="flex items-start gap-3">
        <span className="grid h-11 w-11 place-items-center rounded-2xl bg-white/15">
          <Lock size={20} />
        </span>
        <div className="flex-1">
          <h3 className="text-[16px] font-extrabold">{title}</h3>
          <p className="mt-1 text-[12px] leading-relaxed text-white/75">{description}</p>
          <button
            type="button"
            onClick={onUpgrade}
            className="tap mt-3 rounded-full bg-white px-4 py-2 text-[12px] font-extrabold text-forest"
          >
            Premium olish
          </button>
        </div>
      </div>
    </Card>
  );
}

export function ErrorNote({ children, tone = "error" }) {
  if (!children) return null;
  const Icon = tone === "info" ? Info : AlertTriangle;
  const styles =
    tone === "info"
      ? "bg-sky-50 text-sky-700 border-sky-100"
      : "bg-rose-50 text-rose-600 border-rose-100";
  return (
    <div className={cx("flex items-start gap-2 rounded-2xl border px-3.5 py-3 text-[12px] leading-relaxed", styles)}>
      <Icon size={16} className="mt-0.5 shrink-0" />
      <span>{children}</span>
    </div>
  );
}

export function SetupCard({ steps = [], children }) {
  return (
    <Card className="border-amber-100 bg-amber-50/70">
      <div className="flex items-start gap-3">
        <span className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl bg-amber-100 text-amber-600">
          <Info size={18} />
        </span>
        <div className="flex-1">
          <p className="text-[14px] font-extrabold text-amber-900">AI sozlanmagan</p>
          <p className="mt-1 text-[12px] leading-relaxed text-amber-800/90">{children}</p>
          {steps.length > 0 && (
            <ol className="mt-2 space-y-1 text-[11px] text-amber-800/90">
              {steps.map((step, index) => (
                <li key={step} className="flex gap-1.5">
                  <span className="font-bold">{index + 1}.</span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
    </Card>
  );
}

const ToastContext = createContext(null);

export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null);

  const show = useCallback((message, tone = "success") => {
    setToast({ message, tone, id: Date.now() });
    window.setTimeout(() => {
      setToast((current) => (current && current.message === message ? null : current));
    }, 3200);
  }, []);

  const value = useMemo(() => ({ show }), [show]);

  const tones = {
    success: "bg-forest text-white",
    error: "bg-rose-600 text-white",
    info: "bg-white text-forest border border-line",
  };

  return (
    <ToastContext.Provider value={value}>
      {children}
      {toast && (
        <div className="pointer-events-none fixed inset-x-0 bottom-28 z-[60] flex justify-center px-6">
          <div
            className={cx(
              "animate-fade-up flex max-w-[420px] items-center gap-2 rounded-2xl px-4 py-3 text-[13px] font-semibold shadow-lg",
              tones[toast.tone] || tones.success
            )}
          >
            {toast.tone === "error" ? <AlertTriangle size={16} /> : <Check size={16} />}
            <span>{toast.message}</span>
          </div>
        </div>
      )}
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) throw new Error("useToast ToastProvider ichida ishlatilishi kerak");
  return context;
}

export function Sheet({ open, onClose, title, children }) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[70] flex items-end justify-center bg-forest/40 backdrop-blur-[2px]">
      <button type="button" aria-label="Yopish" className="absolute inset-0" onClick={onClose} />
      <div className="animate-fade-up relative w-full max-w-[520px] rounded-t-4xl bg-white px-5 pb-8 pt-4 shadow-2xl">
        <div className="mx-auto mb-4 h-1.5 w-12 rounded-full bg-line" />
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-[17px] font-extrabold text-ink">{title}</h3>
          <button
            type="button"
            onClick={onClose}
            className="grid h-9 w-9 place-items-center rounded-full bg-canvas text-muted"
            aria-label="Yopish"
          >
            <X size={17} />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
