import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { formatDate, formatMoney } from "../format";
import { Alert, btnDanger } from "../ui";

export default function BookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    try {
      setBookings(await api.myBookings());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function cancel(booking) {
    if (!window.confirm(`Cancel ${booking.tickets} ticket(s) for ${booking.event_name}?`)) return;
    setError("");
    setNotice("");
    try {
      await api.cancelBooking(booking.id);
      setNotice("Booking cancelled. Your tickets were returned.");
      load();
    } catch (err) {
      setError(err.message);
    }
  }

  if (loading) return <p className="py-12 text-center text-slate-400">Loading…</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">My Bookings</h1>
      <Alert tone="success">{notice}</Alert>
      <Alert>{error}</Alert>

      {bookings.length === 0 ? (
        <p className="py-12 text-center text-slate-400">You haven't booked anything yet.</p>
      ) : (
        bookings.map((b) => (
          <article
            key={b.id}
            className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-white/10 bg-white/5 p-5"
          >
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-semibold">{b.event_name}</h3>
                <span
                  className={`rounded-full px-2 py-0.5 text-xs capitalize ${
                    b.status === "confirmed"
                      ? "bg-emerald-500/20 text-emerald-300"
                      : "bg-slate-500/20 text-slate-400"
                  }`}
                >
                  {b.status}
                </span>
              </div>
              <p className="text-sm text-slate-400">
                {b.event_venue} · {formatDate(b.event_starts_at)}
              </p>
              <p className="text-xs text-slate-500">Booked {formatDate(b.booked_at)}</p>
            </div>
            <div className="flex items-center gap-5">
              <div className="text-right">
                <div className="text-sm text-slate-400">{b.tickets} ticket(s)</div>
                <div className="text-lg font-bold">{formatMoney(b.total_price)}</div>
              </div>
              {b.can_cancel && (
                <button className={btnDanger} onClick={() => cancel(b)}>Cancel</button>
              )}
            </div>
          </article>
        ))
      )}
    </div>
  );
}
