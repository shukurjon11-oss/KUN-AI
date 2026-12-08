import { useState } from "react";
import { ArrowRight, RefreshCw, ShieldCheck, Smartphone } from "lucide-react";

import { Button, Card, ErrorNote, Logo } from "../components/ui";
import { useAuth } from "../hooks/useAuth";

export default function AuthLanding() {
  const { error, authenticate, devMode } = useAuth();
  const [loading, setLoading] = useState(false);

  const handleRetry = async () => {
    setLoading(true);
    await authenticate();
    setLoading(false);
  };

  return (
    <div className="shell flex min-h-screen flex-col px-5 pb-10 pt-8">
      <div className="flex items-center justify-between">
        <Logo size={42} withText subtitle="Sog‘lom hayot — baxtli hayot!" />
        {devMode && (
          <span className="chip bg-amber-50 text-amber-600">Demo rejim</span>
        )}
      </div>

      <div className="relative mt-6 overflow-hidden rounded-4xl shadow-card">
        <img
          src="/assets/images/hero-jogging.jpg"
          alt="Tonggi yugurish"
          className="h-[300px] w-full object-cover"
          loading="eager"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-forest/70 via-forest/10 to-transparent" />
        <div className="absolute bottom-4 left-4 right-4 text-white">
          <p className="text-[12px] font-semibold uppercase tracking-wider text-white/70">
            Kun AI bilan
          </p>
          <h1 className="mt-1 text-[26px] font-extrabold leading-tight">
            Har kuni bir qadam — sog‘lom hayot sari
          </h1>
        </div>
      </div>

      <div className="mt-6 flex-1">
        <h2 className="text-[19px] font-extrabold text-ink">Kun AI nima qiladi?</h2>
        <p className="mt-1 text-[13px] leading-relaxed text-muted">
          Ovqatingizni rasmga oling, kaloriya va makroelementlarni bilib oling, suv va
          uyquni nazorat qiling.
        </p>

        <div className="mt-4 grid gap-2.5">
          <div className="flex items-start gap-3 rounded-3xl bg-white p-4 shadow-soft">
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl bg-green-soft text-forest">
              <Smartphone size={18} />
            </span>
            <p className="text-[12px] leading-relaxed text-ink/80">
              <b className="text-ink">Telegram orqali kirish.</b> Botda bir marta ro‘yxatdan
              o‘ting — Mini App sizni avtomatik taniydi.
            </p>
          </div>
          <div className="flex items-start gap-3 rounded-3xl bg-white p-4 shadow-soft">
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl bg-green-soft text-forest">
              <ShieldCheck size={18} />
            </span>
            <p className="text-[12px] leading-relaxed text-ink/80">
              <b className="text-ink">Ma’lumotlaringiz himoyalangan.</b> Faqat o‘zingiz
              ko‘rasiz, natijalar taxminiy ekani ochiq ko‘rsatiladi.
            </p>
          </div>
        </div>

        {error && (
          <div className="mt-4">
            <ErrorNote>{error}</ErrorNote>
          </div>
        )}
      </div>

      <div className="mt-6 space-y-2.5">
        <Button size="lg" className="w-full" icon={ArrowRight} loading={loading} onClick={handleRetry}>
          Qayta urinish
        </Button>
        <Button variant="outline" className="w-full" icon={RefreshCw} onClick={authenticate}>
          Kirishni yangilash
        </Button>
        <p className="pt-1 text-center text-[11px] text-muted">
          Ilova Telegram Mini App sifatida ishlaydi. Brauzerdagi ochilish faqat ishlab chiqish
          uchun.
        </p>
      </div>
    </div>
  );
}
