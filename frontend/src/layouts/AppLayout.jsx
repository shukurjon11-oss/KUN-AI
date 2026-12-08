import BottomNav from "../components/BottomNav";

export default function AppLayout({ children }) {
  return (
    <div className="shell relative">
      <div className="min-h-screen">{children}</div>
      <BottomNav />
    </div>
  );
}
