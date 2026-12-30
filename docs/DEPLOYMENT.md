# Deployment Guide

The application in this repository is a Streamlit app. Two deployment targets
are supported, and both are driven from the same `main` branch.

| Target | Configuration file | Cost | Sleep behaviour | Best for |
|---|---|---|---|---|
| Streamlit Community Cloud | `requirements.txt` and `.streamlit/config.toml` | Free | Sleeps after 12 hours without traffic | Public portfolio demo and review links |
| Render (container) | `Dockerfile` and `render.yaml` | Free tier, 750 instance hours per month | Spins down after 15 minutes of inactivity | Always-on availability without a paid plan |

Community Cloud is the primary target because it is purpose-built for Streamlit,
costs nothing, and redeploys automatically when the repository changes. Render
is the fallback for anyone who needs the application to stay warm.

---

## Target 0: Showcase site

A static companion site publishes the captured application screens, the rendered
Mermaid diagrams and the cohort headline numbers. It is built from the
artefacts already committed in this repository, so it never drifts from the
code.

**Live URL:** https://nkel5rmn5wh3z.space.mcode.io

To rebuild it after a change, regenerate the screenshots, assemble the page and
re-publish:

```bash
python scripts/capture_screenshots.py --start-server
```

---

## Target 1: Streamlit Community Cloud

### One-time setup

1. Sign in to [share.streamlit.io](https://share.streamlit.io) with the GitHub
   account that owns `OumaCavin/seer-breast-cancer-dataset`.
2. Click **Create app**, choose **Yup, I have an app**, then select:
   - **Repository**: `OumaCavin/seer-breast-cancer-dataset`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
   - **App URL**: a memorable subdomain, for example `seer-clustering-explorer`
3. Leave **Python version** at the default `3.12` and leave the secrets field
   empty. The application reads no secrets.
4. Press **Deploy**.

The build takes a few minutes. Once it is live the application is served from
`https://<your-subdomain>.streamlit.app`.

### How updates reach the live application

Community Cloud watches the repository. Every push to `main` is picked up and
the application is rebuilt, so there is no separate deploy command to run.
Changes to `requirements.txt` trigger a full rebuild; changes to any other
file are applied in place.

The `Deploy` workflow in `.github/workflows/deploy.yml` closes the loop:

- it requests the live URL and fails the run if the application does not
  answer with HTTP 200;
- it regenerates the screenshots under `docs/screenshots/` and commits them
  back to the repository when they changed.

Set the repository variable `STREAMLIT_APP_URL` under
**Settings > Secrets and variables > Actions > Variables** to enable the live
check. When the variable is absent the workflow skips the check rather than
failing, so a fresh fork still runs green.

### Redeploying by hand

Open the application, choose **Manage app** in the lower-right corner and
select **Reboot**. Rebooting rebuilds the application from the current state of
the repository.

### Reverting a deployment

Because every deployment follows the repository, a revert is a revert:

```bash
git revert <commit-sha>
git push
```

Community Cloud rebuilds from the reverted tree within a minute or two.

---

## Target 2: Render

`render.yaml` declares the service, so Render can build it from the Blueprint
without any manual configuration.

1. Push the repository to GitHub, which it already is.
2. In Render choose **New > Blueprint**, connect the GitHub account and select
   `OumaCavin/seer-breast-cancer-dataset`.
3. Render reads `render.yaml`, builds the image from `Dockerfile` and deploys
   it to `https://seer-clustering-explorer.onrender.com`.

The container exposes the Streamlit health endpoint at `/_stcore/health`, which
Render polls through `healthCheckPath`.

On the free plan the service spins down after fifteen minutes of inactivity and
takes about a minute to wake. A scheduled ping keeps it warm if that matters:

```yaml
on:
  schedule:
    - cron: "*/10 * * * *"
  workflow_dispatch:
jobs:
  keep-warm:
    runs-on: ubuntu-latest
    steps:
      - run: curl -s -o /dev/null "${{ vars.RENDER_APP_URL }}"
```

---

## Local verification

The same checks the pipeline runs can be reproduced locally.

```bash
# Install the application dependencies
python -m pip install -r requirements.txt

# Start the app
streamlit run streamlit_app.py

# In a second shell: convention checks, tests and screenshots
python scripts/check_repo_conventions.py
python -m pytest tests -v
python scripts/capture_screenshots.py --start-server
```

The screenshot script starts its own server when `--start-server` is passed, so
it does not need a separate terminal.

---

## Environment variables

The application reads no environment variables and stores no secrets. The
following are optional and only used by the deployment pipeline.

| Name | Scope | Purpose |
|---|---|---|
| `STREAMLIT_APP_URL` | Repository variable | Live application URL used by the deployment check |
| `RENDER_APP_URL` | Repository variable | Render URL used by the optional keep-warm job |
| `STREAMLIT_SERVER_HEADLESS` | Container environment | Render sets this to `true` so no browser is opened |

---

## Requirements and platform constraints

Community Cloud installs exactly one dependency file per application and always
reads `requirements.txt`. The notebook and the clustering pipelines need a much
larger stack, so those dependencies live in `requirements-notebook.txt` instead
and are never installed by the deployment.

The free tier allows between 690 MB and 2.7 GB of memory and up to two CPU
cores per application. The application stays comfortably inside that budget
because it reads the committed artefacts under `output_v2/` instead of
re-running the clustering at request time.