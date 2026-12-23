import { useEffect, useState } from "react";
import api from "../api/client";
import { useAuth } from "../auth/useAuth";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    api
      .get("/health")
      .then((res) => setStatus(`${res.data.status} (${res.data.service})`))
      .catch(() => setStatus("backend unreachable"));
  }, []);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-3 bg-slate-900">
      <h1 className="text-4xl font-bold text-emerald-400">LucidRepo</h1>
      <p className="text-slate-300">Logged in as {user.email}</p>
      <p className="text-slate-400">Backend status: {status}</p>
      <button
        onClick={logout}
        className="mt-2 rounded bg-slate-700 px-4 py-2 text-slate-100 hover:bg-slate-600"
      >
        Log out
      </button>
    </div>
  );
}
