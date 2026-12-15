# Plumb Pro HQ

Source for [plumbprohq.com](https://plumbprohq.com/) — plumbing calculators, cost guides, and the Plumb Pro flat-rate pricing toolkit for plumbing businesses.

The site is a static build: `python3 build.py` renders the whole site into `dist/`. A GitHub Actions workflow (`.github/workflows/build-deploy.yml`) builds and deploys it to GitHub Pages on every push to `main`.
