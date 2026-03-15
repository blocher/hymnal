# Hymnal Recording Library - Agent Engineering Conventions

This file documents the core engineering conventions for the Hymnal Recording Library project, to be followed by all contributors and future coding agents.

## 1. Local Setup and Contributor Workflow
- The project is a monorepo containing an `/api` folder for the Django backend and an `/app` folder for the Vue.js frontend.
- When committing changes, run `pre-commit run --all-files` (or ensure the pre-commit hooks are installed and pass automatically).
- Contributors should run `pre-commit` at the end of every development session before handing off work.

## 2. Backend Environment and Dependencies
- **PostgreSQL**: We use PostgreSQL as our database. A local PostgreSQL server must be running and mapped to the credentials in `.env` (e.g., via `brew install postgresql` on macOS).
- **Environment Variables**: The database credentials and other secrets must be loaded from a `.env` file using `django-environ`. A `.env.example` file is provided for scaffolding.
- **Python Dependencies**: All Python dependencies must be strictly declared in `/api/requirements.txt`.
- **Installation**: Use `uv` to install dependencies. Contributors and agents must run:
  ```bash
  uv pip install -r requirements.txt
  ```

## 3. Frontend Environment and Dependencies
- The frontend is built using **Vue.js**, leveraging the modern Vue APIs (Composition API).
- Styling uses **Tailwind CSS** (latest version) for rapid and consistent UI development.

## 4. Pre-Commit Hooks
- Pre-commit hooks are configured in `.pre-commit-config.yaml`.
- Ensure you have `pre-commit` installed locally (e.g. `pip install pre-commit` or via `brew`) and run `pre-commit install` in the repository root.
