import { useState } from "react";
import { getErrorMessage } from "../api/errors";
import { addGithubProject, uploadZipProject } from "../api/projects";

export default function AddProject({ onAdded }) {
  const [url, setUrl] = useState("");
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (event, request) => {
    event.preventDefault();
    const form = event.target;
    setError("");
    setBusy(true);
    try {
      await request();
      form.reset();
      setUrl("");
      setFile(null);
      onAdded();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const button =
    "rounded bg-emerald-500 px-4 py-2 font-semibold text-slate-900 hover:bg-emerald-400 disabled:opacity-50";

  return (
    <section className="space-y-3 rounded-xl bg-slate-800 p-5">
      <h2 className="text-lg font-semibold text-slate-100">Add a project</h2>

      {error && (
        <p className="rounded bg-red-900/50 px-3 py-2 text-sm text-red-300">
          {error}
        </p>
      )}

      <form
        onSubmit={(e) => submit(e, () => addGithubProject(url))}
        className="flex flex-col gap-2 sm:flex-row"
      >
        <input
          type="url"
          required
          placeholder="https://github.com/owner/repo"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          className="flex-1 rounded bg-slate-700 px-3 py-2 text-slate-100 outline-none focus:ring-2 focus:ring-emerald-500"
        />
        <button type="submit" disabled={busy} className={button}>
          Add from GitHub
        </button>
      </form>

      <form
        onSubmit={(e) => submit(e, () => uploadZipProject(file))}
        className="flex flex-col gap-2 sm:flex-row sm:items-center"
      >
        <input
          type="file"
          required
          accept=".zip"
          onChange={(e) => setFile(e.target.files[0] ?? null)}
          className="flex-1 text-sm text-slate-300 file:mr-3 file:rounded file:border-0 file:bg-slate-700 file:px-3 file:py-2 file:text-slate-100"
        />
        <button type="submit" disabled={busy} className={button}>
          Upload ZIP
        </button>
      </form>
    </section>
  );
}
