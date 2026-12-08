import { NavLink } from "react-router-dom";
import { BarChart3, Camera, Heart, Home, User } from "lucide-react";

import { haptic } from "../services/telegram";
import { cx } from "./ui";

const ITEMS = [
  { to: "/", label: "Bosh sahifa", icon: Home, end: true },
  { to: "/reports", label: "Hisobotlar", icon: BarChart3 },
  { to: "/capture", label: "Rasm", icon: Camera, center: true },
  { to: "/tips", label: "Maslahatlar", icon: Heart },
  { to: "/profile", label: "Profil", icon: User },
];

export default function BottomNav() {
  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-0 z-50 flex justify-center">
      <nav className="pointer-events-auto w-full max-w-[520px] px-4 pb-[calc(0.75rem+env(safe-area-inset-bottom))]">
        <div className="flex items-end justify-between rounded-[26px] border border-white bg-white/95 px-2 pb-2 pt-2 shadow-nav backdrop-blur-xl">
          {ITEMS.map(({ to, label, icon: Icon, end, center }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={() => haptic("light")}
              className={({ isActive }) =>
                cx(
                  "flex flex-1 flex-col items-center gap-1 rounded-2xl px-1 py-1 text-[10px] font-semibold transition",
                  isActive ? "text-forest" : "text-muted"
                )
              }
            >
              {({ isActive }) =>
                center ? (
                  <>
                    <span
                      className={cx(
                        "grid h-12 w-12 -translate-y-3 place-items-center rounded-full text-white shadow-[0_10px_22px_-8px_rgba(22,163,74,0.85)] transition",
                        isActive
                          ? "bg-gradient-to-b from-[#25C162] to-green-dark"
                          : "bg-gradient-to-b from-[#1FB257] to-green-dark"
                      )}
                    >
                      <Icon size={22} strokeWidth={2.2} />
                    </span>
                    <span className="-mt-2 text-[10px]">{label}</span>
                  </>
                ) : (
                  <>
                    <span
                      className={cx(
                        "grid h-8 w-8 place-items-center rounded-xl transition",
                        isActive ? "bg-green-soft" : ""
                      )}
                    >
                      <Icon size={19} strokeWidth={isActive ? 2.6 : 2} />
                    </span>
                    <span>{label}</span>
                  </>
                )
              }
            </NavLink>
          ))}
        </div>
      </nav>
    </div>
  );
}
