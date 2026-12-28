const STATUS_STYLES = {
  ready: "bg-emerald-900/60 text-emerald-300",
  failed: "bg-red-900/60 text-red-300",
};

export default function ProjectList({ projects, onDelete }) {
  if (projects.length === 0) {
    return <p className="text-slate-400">No projects yet. Add one above.</p>;
  }

  return (
    <ul className="space-y-2">
      {projects.map((project) => (
        <li
          key={project.id}
          className="flex items-start justify-between gap-3 rounded-xl bg-slate-800 p-4"
        >
          <div className="min-w-0">
            <p className="truncate font-semibold text-slate-100">
              {project.name}
            </p>
            <p className="truncate text-sm text-slate-400">
              {project.source_url ?? "ZIP upload"}
            </p>
            {project.error_message && (
              <p className="text-sm text-red-300">{project.error_message}</p>
            )}
          </div>

          <div className="flex shrink-0 items-center gap-2">
            <span
              className={`rounded px-2 py-1 text-xs ${
                STATUS_STYLES[project.status] ?? "bg-amber-900/60 text-amber-300"
              }`}
            >
              {project.status}
            </span>
            <button
              onClick={() => onDelete(project)}
              className="rounded bg-slate-700 px-3 py-1 text-sm text-slate-100 hover:bg-red-800"
            >
              Delete
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
}
