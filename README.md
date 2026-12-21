# KD Digital client dashboard

A password-protected growth dashboard for KD Digital clients, published on GitHub Pages.

## How it works

1. Every Monday, the "Update dashboard" workflow pulls Google Search Console data for each client listed in `config/clients.json`.
2. `build/build.py` puts each client's data into the dashboard page (`site/template.html`).
3. Each page is locked with a password before it is published. Raw data is never committed to this repository.

Each client's dashboard is at `https://navdeepkddigital-lab.github.io/kd-client-dashboard/<client-id>/`.

## Secrets needed (Settings → Secrets and variables → Actions)

| Name | What it is |
| --- | --- |
| `GSC_CLIENT_ID` | OAuth client ID from the `kd-client-dashboards` Google Cloud project |
| `GSC_CLIENT_SECRET` | OAuth client secret from the same client |
| `GSC_REFRESH_TOKEN` | Read-only Search Console token, made once with `tools/get_gsc_token.py` |
| `DASHBOARD_PASSWORD` | Password the client uses to open the dashboard |

## GitHub Pages

Settings → Pages → Build and deployment → Source: **GitHub Actions**.

## Run it now

Actions → Update dashboard → Run workflow.
