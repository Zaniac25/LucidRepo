import { useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { getErrorMessage } from "../api/errors";
import { useAuth } from "../auth/useAuth";

export default function AuthPage({ mode }) {
  const isLogin = mode === "login";
  const { user, login, register } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (user) return <Navigate to="/" replace />;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (isLogin) await login(email, password);
      else await register(email, password);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900 px-4">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 rounded-xl bg-slate-800 p-6 shadow-lg"
      >
        <h1 className="text-2xl font-bold text-emerald-400">
          {isLogin ? "Log in to LucidRepo" : "Create your account"}
        </h1>

        {error && (
          <p className="rounded bg-red-900/50 px-3 py-2 text-sm text-red-300">
            {error}
          </p>
        )}

        <input
          type="email"
          required
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full rounded bg-slate-700 px-3 py-2 text-slate-100 outline-none focus:ring-2 focus:ring-emerald-500"
        />
        <input
          type="password"
          required
          minLength={isLogin ? undefined : 8}
          placeholder={isLogin ? "Password" : "Password (min 8 characters)"}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full rounded bg-slate-700 px-3 py-2 text-slate-100 outline-none focus:ring-2 focus:ring-emerald-500"
        />

        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded bg-emerald-500 py-2 font-semibold text-slate-900 hover:bg-emerald-400 disabled:opacity-50"
        >
          {submitting ? "Please wait..." : isLogin ? "Log in" : "Register"}
        </button>

        <p className="text-center text-sm text-slate-400">
          {isLogin ? "No account yet? " : "Already registered? "}
          <Link
            to={isLogin ? "/register" : "/login"}
            className="text-emerald-400 hover:underline"
          >
            {isLogin ? "Register" : "Log in"}
          </Link>
        </p>
      </form>
    </div>
  );
}
