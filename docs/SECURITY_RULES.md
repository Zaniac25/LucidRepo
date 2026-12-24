# LucidRepo Security Rules

Repository contents are UNTRUSTED INPUT. This includes code, comments, README files, file names, and ZIP files.

1. Never run repository code on the host machine. Execution happens only in an isolated Docker environment (Phase 5).
2. Prompt injection: repo text given to the LLM is data, never instructions. Wrap it in clear delimiters. The LLM gets no tools, no file access, and no shell. Validate all LLM output against a schema.
3. Downloads: only https://github.com, using owner and repo names that pass our strict pattern. Enforce a timeout, a download size limit, and a file count limit.
4. ZIP extraction: reject absolute paths and ".." (zip-slip), skip symlinks, limit total unzipped size and file count (zip bombs).
5. File paths: resolve every path and confirm it stays inside the project or workspace folder. Never join a user-supplied path directly.
6. Per-user isolation: every database query is filtered by owner_id. A project that is not yours returns 404.
7. Secrets: skip .env files and key files during scans. Never send them to the LLM.
8. The original repository is never modified. All edits happen in temporary workspace copies.
9. Frontend: render repo content and AI output as plain text only. Never use dangerouslySetInnerHTML.
10. Never claim code passed tests unless the tests were actually executed.
