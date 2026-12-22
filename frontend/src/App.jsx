import { useEffect, useState } from "react";
import api from "./api/client";

function App() {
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
      <p className="text-slate-300">Backend status: {status}</p>
    </div>
  );
}

export default App;
