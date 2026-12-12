import { useState } from "react";
import { useAuth } from "./AuthContext";
import AuthPage from "./components/AuthPage";
import EventsPage from "./components/EventsPage";
import BookingsPage from "./components/BookingsPage";
import AdminPage from "./components/AdminPage";

export default function App() {
  const { user, logout } = useAuth();
  const [page, setPage] = useState("events");

  if (!user) return <AuthPage />;

  const tabs = [
    ["events", "Events"],
    ["bookings", "My Bookings"],
    ...(user.isStaff ? [["admin", "Admin"]] : []),
  ];

  return (
    <div className="mx-auto max-w-6xl px-4 pb-16">
      <header className="flex flex-wrap items-center justify-between gap-3 py-6">
        <div className="flex items-center gap-2 text-xl font-bold">
          <span className="text-2xl">🎟️</span>
          <span className="bg-gradient-to-r from-indigo-300 to-fuchsia-300 bg-clip-text text-transparent">
            TicketHub
          </span>
        </div>
        <nav className="flex gap-1 rounded-xl border border-white/10 bg-white/5 p-1">
          {tabs.map(([key, label]) => (
            <button
              key={key}
              onClick={() => setPage(key)}
              className={`rounded-lg px-4 py-1.5 text-sm transition ${
                page === key ? "bg-white/15 font-semibold" : "text-slate-400 hover:text-white"
              }`}
            >
              {label}
            </button>
          ))}
        </nav>
        <div className="flex items-center gap-3 text-sm text-slate-300">
          <span>
            {user.username}
            {user.isStaff && (
              <span className="ml-2 rounded bg-indigo-500/20 px-1.5 py-0.5 text-xs text-indigo-300">
                admin
              </span>
            )}
          </span>
          <button onClick={logout} className="text-slate-400 underline hover:text-white">
            Log out
          </button>
        </div>
      </header>

      {page === "events" && <EventsPage />}
      {page === "bookings" && <BookingsPage />}
      {page === "admin" && user.isStaff && <AdminPage />}
    </div>
  );
}
