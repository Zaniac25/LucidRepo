import { useCallback, useEffect, useState } from "react";
import { getErrorMessage } from "../api/errors";
import { deleteProject, listProjects } from "../api/projects";
import { useAuth } from "../auth/useAuth";
import AddProject from "../components/AddProject";
import ProjectList from "../components/ProjectList";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [projects, setProjects] = useState(null);
  const [error, setError] = useState("");

  const refresh = useCallback(
    () =>
      listProjects()
        .then((data) => {
          setProjects(data);
          setError("");
        })
        .catch((err) => setError(getErrorMessage(err))),
    [],
  );

  useEffect(() => {
    refresh();
  }, [refresh]);

  // While something is still being processed, check again every 2 seconds.
  const busy = projects?.some((p) => !["ready", "failed"].includes(p.status));

  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(refresh, 2000);
    return () => clearInterval(timer);
  }, [busy, refresh]);

  const handleDelete = async (project) => {
    if (!window.confirm(`Delete "${project.name}"?`)) return;
    try {
      await deleteProject(project.id);
      await refresh();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 px-4 py-8">
      <div className="mx-auto max-w-2xl space-y-6">
        <header className="flex items-center justify-between gap-3">
          <div className="min-w-0">
            <h1 className="text-3xl font-bold text-emerald-400">LucidRepo</h1>
            <p className="truncate text-sm text-slate-400">{user.email}</p>
          </div>
          <button
            onClick={logout}
            className="rounded bg-slate-700 px-4 py-2 text-slate-100 hover:bg-slate-600"
          >
            Log out
          </button>
        </header>

        <AddProject onAdded={refresh} />

        {error && <p className="text-red-300">{error}</p>}
        {projects ? (
          <ProjectList projects={projects} onDelete={handleDelete} />
        ) : (
          !error && <p className="text-slate-400">Loading projects...</p>
        )}
      </div>
    </div>
  );
}
