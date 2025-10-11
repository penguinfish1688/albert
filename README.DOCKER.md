Quick Docker guide

Build the image locally:

```bash
# from the repository root
docker build -t albert-agent .
```

Run the container (pass your OpenAI key as an env var):

```bash
docker run --rm -e OPENAI_API_KEY="$OPENAI_API_KEY" albert-agent
```

Or use docker-compose for development (mounts the project so edits are live):

```bash
# create a .env file with OPENAI_API_KEY or export it in your shell
docker compose up --build
```

Notes & suggestions
- The Dockerfile runs `python test.py` by default. Change the `CMD` in the Dockerfile or the `command:` in `docker-compose.yml` to run a different entrypoint (for example `python -m albert.coding_agent`).
- If you keep secrets (like `.env`) out of the repo, mount them or pass env vars at runtime.
- To remove sensitive files from repository history, consider using `git filter-repo` or BFG; careful with rewriting shared history.
