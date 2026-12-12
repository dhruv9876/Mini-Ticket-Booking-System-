import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { formatDate, formatMoney, toLocalInput } from "../format";
import { Alert, btnDanger, btnGhost, btnPrimary, inputCls, Label, Modal } from "../ui";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const BLANK = {
  code: "", name: "", venue: "", category: "concert",
  starts_at: "", price: "", seats_available: "",
};

function EventForm({ event, onClose, onSaved }) {
  const [form, setForm] = useState(
    event ? { ...event, starts_at: toLocalInput(event.starts_at) } : BLANK
  );
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    const payload = {
      code: form.code, name: form.name, venue: form.venue, category: form.category,
      starts_at: new Date(form.starts_at).toISOString(),
      price: form.price, seats_available: Number(form.seats_available),
    };
    try {
      if (event) await api.updateEvent(event.id, payload);
      else await api.createEvent(payload);
      onSaved();
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  }

  return (
    <Modal title={event ? "Edit event" : "Add event"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-3">
        <Alert>{error}</Alert>
        <Label text="Event code (unique)">
          <input className={inputCls} value={form.code} onChange={set("code")} required />
        </Label>
        <Label text="Name">
          <input className={inputCls} value={form.name} onChange={set("name")} required />
        </Label>
        <Label text="Venue">
          <input className={inputCls} value={form.venue} onChange={set("venue")} required />
        </Label>
        <div className="grid grid-cols-2 gap-3">
          <Label text="Category">
            <select className={inputCls} value={form.category} onChange={set("category")}>
              {CATEGORIES.map((c) => (
                <option key={c} value={c} className="bg-slate-900">{c}</option>
              ))}
            </select>
          </Label>
          <Label text="Date & time">
            <input type="datetime-local" className={inputCls} value={form.starts_at} onChange={set("starts_at")} required />
          </Label>
          <Label text="Ticket price">
            <input type="number" min="0" step="0.01" className={inputCls} value={form.price} onChange={set("price")} required />
          </Label>
          <Label text="Seats available">
            <input type="number" min="0" step="1" className={inputCls} value={form.seats_available} onChange={set("seats_available")} required />
          </Label>
        </div>
        <div className="flex justify-end gap-2 pt-2">
          <button type="button" className={btnGhost} onClick={onClose}>Cancel</button>
          <button className={btnPrimary} disabled={saving}>{saving ? "Saving…" : "Save"}</button>
        </div>
      </form>
    </Modal>
  );
}

export default function AdminPage() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null); // null = closed, {} = new, event = edit
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    try {
      setEvents(await api.searchEvents({}));
    } catch (err) {
      setError(err.message);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function run(action, message) {
    setError("");
    setNotice("");
    try {
      await action();
      setNotice(message);
      load();
    } catch (err) {
      setError(err.message);
    }
  }

  function addSeats(ev) {
    const seats = Number(window.prompt(`How many seats to add to "${ev.name}"?`));
    if (!seats) return;
    run(() => api.addSeats(ev.id, seats), `Added ${seats} seat(s) to ${ev.name}.`);
  }

  function remove(ev) {
    if (!window.confirm(`Delete "${ev.name}"? Its bookings will be deleted too.`)) return;
    run(() => api.deleteEvent(ev.id), `Deleted ${ev.name}.`);
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Manage events</h1>
        <button className={btnPrimary} onClick={() => setEditing({})}>+ Add event</button>
      </div>
      <Alert tone="success">{notice}</Alert>
      <Alert>{error}</Alert>

      <div className="overflow-x-auto rounded-2xl border border-white/10 bg-white/5">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="text-xs uppercase text-slate-400">
            <tr>
              {["Code", "Event", "When", "Price", "Seats", ""].map((h) => (
                <th key={h} className="px-4 py-3 font-medium">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {events.map((ev) => (
              <tr key={ev.id} className="border-t border-white/5">
                <td className="px-4 py-3 text-slate-400">{ev.code}</td>
                <td className="px-4 py-3">
                  <div className="font-medium">{ev.name}</div>
                  <div className="text-xs text-slate-500">{ev.venue} · {ev.category}</div>
                </td>
                <td className="px-4 py-3">{formatDate(ev.starts_at)}</td>
                <td className="px-4 py-3">{formatMoney(ev.price)}</td>
                <td className="px-4 py-3">{ev.seats_available}</td>
                <td className="flex justify-end gap-2 px-4 py-3">
                  <button className={btnGhost} onClick={() => addSeats(ev)}>+ Seats</button>
                  <button className={btnGhost} onClick={() => setEditing(ev)}>Edit</button>
                  <button className={btnDanger} onClick={() => remove(ev)}>Delete</button>
                </td>
              </tr>
            ))}
            {events.length === 0 && (
              <tr>
                <td colSpan="6" className="px-4 py-10 text-center text-slate-400">
                  No upcoming events. Add one!
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {editing && (
        <EventForm
          event={editing.id ? editing : null}
          onClose={() => setEditing(null)}
          onSaved={() => {
            setEditing(null);
            setNotice("Event saved.");
            load();
          }}
        />
      )}
    </div>
  );
}
