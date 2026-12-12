import { useState } from "react";
import { api } from "../api";
import { formatDate, formatMoney } from "../format";
import { Alert, btnGhost, btnPrimary, inputCls, Label, Modal } from "../ui";

export default function BookModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const total = Number(event.price) * (Number(tickets) || 0);

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await api.book(event.id, Number(tickets));
      onBooked();
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  }

  return (
    <Modal title={`Book: ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <p className="text-sm text-slate-400">
          {event.venue} · {formatDate(event.starts_at)}
        </p>
        <Alert>{error}</Alert>
        <Label text={`Number of tickets (max ${event.seats_available})`}>
          <input
            type="number" min="1" max={event.seats_available} step="1"
            className={inputCls} value={tickets}
            onChange={(e) => setTickets(e.target.value)} required
          />
        </Label>
        <div className="flex items-center justify-between rounded-lg bg-white/5 px-4 py-3">
          <span className="text-sm text-slate-400">Total</span>
          <span className="text-xl font-bold">{formatMoney(total)}</span>
        </div>
        <div className="flex justify-end gap-2">
          <button type="button" className={btnGhost} onClick={onClose}>Cancel</button>
          <button className={btnPrimary} disabled={saving}>
            {saving ? "Booking…" : "Confirm booking"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
