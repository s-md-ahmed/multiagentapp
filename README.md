# AI Repo Analyzer (Multi-Agent Code Reviewer)

A full-stack multi-agent code review system powered by LangGraph and Groq. It clones a public GitHub repository, filters and prioritizes source files, runs parallel security and bug-hunting agents, synthesizes a structured Markdown engineering report, and evaluates review output quality with structural checks and an inline LLM judge.

**Live Demo:** [https://multiagentapp-7zwv.onrender.com/](https://multiagentapp-7zwv.onrender.com/)  
*(Note: Hosted on a free-tier instance; please allow a few seconds for the server to spin up on an initial request.)*

---

## Why Multi-Agent Code Review?

Scanning an entire codebase in a single prompt can mix security risks, logic bugs, and high-level architecture notes together. This project splits the workflow into focused stages using LangGraph:

- **Context Preparation (`loader`):** Clones the target repository with shallow depth (`depth=1`) into an isolated temporary directory, guards against path traversal, filters for common code and markup extensions while skipping `.git`, `node_modules`, `.venv`, `build`, and `dist`, prioritizes core files (backend ahead of frontend, HTML, and other files), and enforces a `10,000`-character context budget to stay within free-tier rate limits and keep latency predictable.
- **Parallel Specialist Audits (`security` & `bug_hunter`):** Runs a cybersecurity specialist scan and a QA bug-hunter scan concurrently from the shared state, treating repository content inside `<untrusted_repo_code>` boundaries strictly as untrusted data rather than instructions.
- **Executive Synthesis (`architect`):** Combines the repository context along with the security and bug findings into a structured Markdown review covering architecture overview, strengths, security table, bug table, and prioritized recommendations.
- **Inline Quality Evaluation:** Computes a structural compliance score (headers or Markdown tables) and runs an inline LLM quality judge (`1` to `5`) on the generated review before returning results to the UI.

---

## Tech Stack & Observability

- **Backend & API:** Python 3.11, FastAPI, Uvicorn, Pydantic, GitPython, `python-dotenv`
- **Agent Orchestration & LLM:** LangGraph, LangChain Groq (`ChatGroq`): `openai/gpt-oss-20b` for the agents, `qwen/qwen3.8-27b` for the judge
- **Tracing & Error Monitoring:** LangSmith (via `LANGCHAIN_TRACING_V2` / `LANGCHAIN_PROJECT`) and Sentry (`sentry-sdk`)
- **Frontend:** Vanilla HTML5, CSS3, JavaScript (`Fetch API`), Marked.js, DOMPurify
- **Containerization & CI/CD:** Docker (`python:3.11-slim`), GitHub Actions, Render

---

## System Architecture & State Workflow

The graph starts at `loader`, fans out to `security` and `bug_hunter` in parallel, merges into `architect`, and finishes at `END`.

<img width="420" height="692" alt="Screenshot 2026-10-14 141841" src="https://github.com/user-attachments/assets/7028a388-5139-4d97-a88b-5b55b24abc69" />

---

## LangSmith Observability & Tracing

LangSmith traces node execution across the graph run, showing `security` and `bug_hunter` executing concurrently after `loader` before `architect` synthesizes the final report.

<img width="862" height="908" alt="Screenshot 2026-10-14 143152" src="https://github.com/user-attachments/assets/04a4ef84-e1df-4270-9752-20cea6d61f49" />

---

## Sentry Exception & Performance Monitoring

Sentry is initialized in FastAPI to capture runtime exceptions and trace requests alongside backend error handling.

<img width="1024" height="480" alt="image" src="https://github.com/user-attachments/assets/1304339a-ff7b-49cc-86df-8c0dcc62f6be" />

---

## Demo Video

**[Watch the Live Walkthrough](https://drive.google.com/file/d/1U1Z6Ouu9RoYLLLwqx_h2-mbjB0jaZAD3/view?usp=sharing)**

A complete end-to-end walkthrough of the deployed application analyzing a live GitHub repository—covering BYOK API key authentication, parallel multi-agent execution, inline quality evaluation metrics, and the synthesized Markdown engineering report.

---

## Run Locally

Requires Python 3.11, Git and a Groq API key.

```bash
git clone https://github.com/s-md-ahmed/multiagentapp
cd multiagentapp
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --port 8000
```

Open `http://localhost:8000`, paste your Groq key and a public GitHub repository URL.

---

## Testing & Verification

End-to-end test runs and verification screenshots are documented in [`TESTING.md`](./TESTING.md), covering standard repository analysis, adversarial/prompt-injection defense, invalid input error handling, and multi-file full-stack repository analysis.

---

## Key Features

- **Bring Your Own Key (BYOK):** Requires a user-supplied Groq API key with each request (`groq_api_key` in the UI/API). The app code does not save it.
- **Parallel LangGraph Execution:** Runs `security` and `bug_hunter` concurrently before `architect` generates the final report.
- **Untrusted Repository Guardrails:** Clones with `depth=1` into temporary directories with path-traversal checks, prioritizes high-impact files within a `10,000`-character budget, and wraps untrusted code and review outputs in boundary tags with system-level anti-injection rules.
- **Inline Evaluation Banner:** Displays structural compliance and an LLM quality judge score right above the rendered Markdown review in the web UI.
- **Automated CI/CD Pipeline:** Validates Python dependencies and syntax (`python -m compileall`) and builds the Docker image on pushes and pull requests to `main`.

---

## Trade-Offs & Limitations

- **Bounded Context vs. Full-Repo Coverage:** The `10,000`-character cap and priority ordering keep free-tier token usage and response times predictable, which means large repositories truncate lower-priority or peripheral files.
- **Prompt Boundaries Are Probabilistic:** XML boundary tags and system instructions reduce prompt-injection risk in untrusted repositories, though no prompt-level defense is a hard security guarantee.
- **LLM Judge Is Indicative Only:** The judge sees only the first 5,000 characters of code and 6,000 of the review. Verify findings manually.
- **Free-Tier Hosting:** Render free instances can experience cold-start delays on initial requests after idle periods.
