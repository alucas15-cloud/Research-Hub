# Setup (free public GitHub repository)
1. Sign in at github.com and create a public repository named research-hub. Do not initialize it with other files.
2. Unzip this package. Upload index.html, collect.py, README.md and the data folder using Add file > Upload files. Commit.
3. In the repository choose Add file > Create new file. Enter `.github/workflows/update.yml` as the filename and paste the contents of the supplied workflow file. Commit. (Alternatively upload the entire extracted folder using GitHub Desktop.)
4. Go to Settings > Pages > Build and deployment > Source and select GitHub Actions.
5. Go to Actions > Update research archive > Run workflow. Wait for completion. Open the Pages URL shown in Settings > Pages.
6. The workflow runs daily at 10:23 UTC. Check Actions if updates fail. Public scheduled workflows can be disabled after inactivity.

The first run searches up to one year of Europe PMC publications, up to 1,000 per topic, recent Google News RSS results and up to 50 recently updated trials per topic. Subsequent runs overlap 30 days. The archive accumulates records, deduplicated by source identifiers where available. It does not guarantee exhaustive coverage. Weekly briefing is a rolling seven-day list, not an AI-written or emailed newsletter. Source abstracts are displayed when available; no paywall bypass. Google News RSS may change or fail. Warnings appear on the site. No API key required. All archive data is public. Review source terms before redistributing abstracts publicly. For larger archives, use pagination/storage improvements. Live source access and GitHub deployment have not been verified in the build environment.
