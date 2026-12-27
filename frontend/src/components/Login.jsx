import { useState } from "react";
import { Headset, LogIn } from "lucide-react";
import { login } from "../services/api";

function Login({ onLogin, onRegister, notice }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const inputClass =
    "w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-100 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20";

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const tokens = await login(username, password);
      onLogin(tokens);
    } catch (err) {
      setError(err.message);
    } finally {
      setPassword("");
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 p-4 text-slate-100">

      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-8 shadow-xl">

        <div className="mb-8 text-center">

          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-600">
            <Headset size={30} />
          </div>

          <h1 className="text-3xl font-bold">
            OpsDesk
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            IT Service Management Platform
          </p>

        </div>

        <h2 className="mb-6 text-xl font-semibold">
          Sign in to your account
        </h2>

        {notice && (
          <div className="mb-5 rounded-xl border border-slate-700 bg-slate-800 p-3 text-sm text-slate-200">
            {notice}
          </div>
        )}

        {error && (
          <div className="mb-5 rounded-xl border border-red-900 bg-red-950 p-3 text-sm text-red-300">
            {error}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="space-y-5"
        >

          <div>
            <label className="mb-2 block text-sm font-medium">
              Username
            </label>

            <input
              className={inputClass}
              type="text"
              placeholder="Enter your username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              required
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">
              Password
            </label>

            <input
              className={inputClass}
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 py-3 font-medium text-white transition hover:bg-blue-700 disabled:opacity-50"
          >
            <LogIn size={18} />

            {loading ? "Signing in..." : "Sign In"}
          </button>

        </form>

        <div className="mt-6 border-t border-slate-800 pt-6 text-center">

          <p className="text-sm text-slate-400">
            Don't have an account?{" "}

            <button
              type="button"
              onClick={onRegister}
              disabled={loading}
              className="font-medium text-blue-400 hover:text-blue-300 disabled:opacity-50"
            >
              Create account
            </button>
          </p>

        </div>

      </div>

    </div>
  );
}

export default Login;