export function getErrorMessage(err) {
  if (!err?.response) return "Cannot reach the server";

  const detail = err.response.data?.detail;
  if (typeof detail === "string") return detail; // e.g. "Incorrect email or password"
  if (Array.isArray(detail) && detail.length) return detail[0].msg; // validation errors
  return "Something went wrong";
}
