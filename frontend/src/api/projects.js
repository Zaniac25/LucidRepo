import api from "./client";

export const listProjects = () => api.get("/projects").then((res) => res.data);

export const addGithubProject = (githubUrl) =>
  api.post("/projects", { github_url: githubUrl });

export const uploadZipProject = (file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/projects/upload", form);
};

export const deleteProject = (id) => api.delete(`/projects/${id}`);
