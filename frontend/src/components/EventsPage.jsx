import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { formatDate, formatMoney, hasStarted } from "../format";
import { Alert, btnGhost, btnPrimary, inputCls, Label } from "../ui";
import BookModal from "./BookModal";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const EMPTY = {
  name: "", venue: "", category: "",
  date_from: "", date_to: "", min_price: "", max_price: "",
};
const BADGE = {
  concert: "bg-fuchsia-500/20 text-fuchsia-300",
  conference: "bg-sky-500/20 text-sky-300",
  sports: "bg-emerald-500/20 text-emerald-300",
  theatre: "bg-amber-500/20 text-amber-300",
};

export default function EventsPage() {
  const [filters, setFilters] = useState(EMPTY);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [selected, setSelected] = useState(null);

  const load = useCallback(async (params) => {
    setLoading(true);
    setError("");
    try {
      setEvents(await api.searchEvents(params));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load(EMPTY);
  }, [load]);

  const set = (key) => (e) => setFilters({ ...filters, [key]: e.target.value });

  return (
    <div className="space-y-6">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          load(filters);
        }}
        className="grid gap-3 rounded-2xl border border-white/10 bg-white/5 p-4 sm:grid-cols-2 lg:grid-cols-4"
      >
        <Label text="Name">
          <input className={inputCls} value={filters.name} onChange={set("name")} placeholder="e.g. Coldplay" />
        </Label>
        <Label text="Venue">
          <input className={inputCls} value={filters.venue} onChange={set("venue")} placeholder="e.g. Arena" />
        </Label>
        <Label text="Category">
          <select className={inputCls} value={filters.category} onChange={set("category")}>
            <option value="" className="bg-slate-900">All categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c} className="bg-slate-900">{c}</option>
            ))}
          </select>
        </Label>
        <div className="grid grid-cols-2 gap-2">
          <Label text="Min price">
            <input type="number" min="0" className={inputCls} value={filters.min_price} onChange={set("min_price")} />
          </Label>
          <Label text="Max price">
            <input type="number" min="0" className={inputCls} value={filters.max_price} onChange={set("max_price")} />
          </Label>
        </div>
        <Label text="From date">
          <input type="date" className={inputCls} value={filters.date_from} onChange={set("date_from")} />
        </Label>
        <Label text="To date">
          <input type="date" className={inputCls} value={filters.date_to} onChange={set("date_to")} />
        </Label>
        <div className="flex items-end gap-2 sm:col-span-2">
          <button className={btnPrimary}>Search</button>
          <button
            type="button"
            className={btnGhost}
            onClick={() => {
              setFilters(EMPTY);
              load(EMPTY);
            }}
          >
            Reset
          </button>
        </div>
      </form>

      <Alert tone="success">{notice}</Alert>
      <Alert>{error}</Alert>

      {loading ? (
        <p className="py-12 text-center text-slate-400">Loading events…</p>
      ) : events.length === 0 ? (
        <p className="py-12 text-center text-slate-400">No upcoming events match your search.</p>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {events.map((ev) => {
            const started = hasStarted(ev.starts_at);
            const soldOut = ev.seats_available === 0;
            const label = started ? "Started" : soldOut ? "Sold out" : "Book tickets";
            return (
              <article
                key={ev.id}
                className="flex flex-col rounded-2xl border border-white/10 bg-white/5 p-5 transition hover:-translate-y-0.5 hover:border-indigo-400/40"
              >
                <div className="mb-3 flex items-center justify-between">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${BADGE[ev.category]}`}>
                    {ev.category}
                  </span>
                  <span className="text-xs text-slate-500">{ev.code}</span>
                </div>
                <h3 className="text-lg font-semibold">{ev.name}</h3>
                <p className="mt-1 text-sm text-slate-400">📍 {ev.venue}</p>
                <p className="text-sm text-slate-400">🗓 {formatDate(ev.starts_at)}</p>
                <div className="mt-4 flex items-end justify-between">
                  <div>
                    <div className="text-2xl font-bold">{formatMoney(ev.price)}</div>
                    <div className={`text-xs ${ev.seats_available <= 10 ? "text-amber-300" : "text-slate-400"}`}>
                      {soldOut ? "No seats left" : `${ev.seats_available} seats left`}
                    </div>
                  </div>
                  <button
                    className={btnPrimary}
                    disabled={started || soldOut}
                    onClick={() => {
                      setNotice("");
                      setSelected(ev);
                    }}
                  >
                    {label}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}

      {selected && (
        <BookModal
          event={selected}
          onClose={() => setSelected(null)}
          onBooked={() => {
            setSelected(null);
            setNotice("Booking confirmed! Find it under My Bookings.");
            load(filters);
          }}
        />
      )}
    </div>
  );
}
