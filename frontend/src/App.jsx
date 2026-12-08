import { Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./layouts/AppLayout";
import { useAuth } from "./hooks/useAuth";
import AuthLanding from "./pages/AuthLanding";
import Assistant from "./pages/Assistant";
import Capture from "./pages/Capture";
import Home from "./pages/Home";
import Onboarding from "./pages/Onboarding";
import Premium from "./pages/Premium";
import Profile from "./pages/Profile";
import Reminders from "./pages/Reminders";
import Reports from "./pages/Reports";
import Sleep from "./pages/Sleep";
import Tips from "./pages/Tips";
import Water from "./pages/Water";
import Workouts from "./pages/Workouts";

function Splash() {
  return (
    <div className="shell flex min-h-screen flex-col items-center justify-center gap-4">
      <img src="/assets/logo.svg" alt="Kun AI" className="h-16 w-16 animate-pop-in rounded-2xl" />
      <p className="text-[13px] font-semibold text-muted">Kun AI yuklanmoqda...</p>
    </div>
  );
}

export default function App() {
  const { loading, user } = useAuth();

  if (loading) return <Splash />;
  if (!user) return <AuthLanding />;
  if (!user.profile?.onboarding_completed) return <Onboarding />;

  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/capture" element={<Capture />} />
        <Route path="/tips" element={<Tips />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/workouts" element={<Workouts />} />
        <Route path="/water" element={<Water />} />
        <Route path="/sleep" element={<Sleep />} />
        <Route path="/assistant" element={<Assistant />} />
        <Route path="/premium" element={<Premium />} />
        <Route path="/reminders" element={<Reminders />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppLayout>
  );
}
