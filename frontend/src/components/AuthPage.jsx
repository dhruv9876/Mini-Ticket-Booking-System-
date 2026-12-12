import { useState } from "react";
import { useAuth } from "../AuthContext";
import { Alert, btnPrimary, inputCls, Label } from "../ui";

export default function AuthPage() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      if (mode === "login") await login(form.username, form.password);
      else await register(form.username, form.email, form.password);
    } catch (err) {
      setError(err.status === 401 ? "Invalid username or password." : err.message);
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <form
        onSubmit={submit}
        className="w-full max-w-sm space-y-4 rounded-2xl border border-white/10 bg-slate-900/80 p-8 shadow-2xl backdrop-blur"
      >
        <div className="text-center">
          <div className="text-4xl">🎟️</div>
          <h1 className="mt-2 text-2xl font-bold">TicketHub</h1>
          <p className="text-sm text-slate-400">
            {mode === "login" ? "Welcome back" : "Create your account"}
          </p>
        </div>

        <Alert>{error}</Alert>

        <Label text="Username">
          <input className={inputCls} value={form.username} onChange={set("username")} required />
        </Label>
        {mode === "register" && (
          <Label text="Email">
            <input type="email" className={inputCls} value={form.email} onChange={set("email")} required />
          </Label>
        )}
        <Label text="Password">
          <input type="password" className={inputCls} value={form.password} onChange={set("password")} required />
        </Label>

        <button className={`${btnPrimary} w-full`} disabled={loading}>
          {loading ? "Please wait…" : mode === "login" ? "Log in" : "Register"}
        </button>

        <p className="text-center text-sm text-slate-400">
          {mode === "login" ? "New here? " : "Already registered? "}
          <button
            type="button"
            className="text-indigo-300 underline"
            onClick={() => {
              setMode(mode === "login" ? "register" : "login");
              setError("");
            }}
          >
            {mode === "login" ? "Create an account" : "Log in"}
          </button>
        </p>
      </form>
    </div>
  );
}
