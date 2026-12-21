# spotube

CLI tool to convert a Spotify playlist into YouTube video matches (Spotify -> YouTube). YouTube -> Spotify is not built yet.

## MVP (current)
- Read tracks from a Spotify playlist (paginated).
- For each track, search YouTube and pick the best match (title/duration scoring + artist/VEVO/topic checks).
- Save results to `results.json`; cache YouTube lookups in `youtube_cache.json` to save quota.

## Setup
1. Create a virtual env and install deps:
   - `python -m venv .venv` (creates an isolated package folder)
   - `source .venv/bin/activate` (activates it for this shell)
   - `pip install -r requirements.txt` (installs project packages)
2. Create `.env` (see `.env.example`) with:
   - `client_spotify_id`, `client_spotify_secret`
   - `youtube_api_key`
3. Run Spotify auth once to create `tokens.json`:
   - `python spotify_auth.py` (opens browser, you paste the callback URL)

## Run
- `python spotify_convert.py <spotify_playlist_id_or_url>`
  - takes a playlist ID or full Spotify playlist URL; writes `results.json` and prints match summary.
- Optional: `SPOTUBE_VERBOSE=1` to see per-candidate scoring/debug output.

## Notes / limits
- Matches are suggested video IDs; it does **not** create a YouTube playlist yet (needs YouTube OAuth).
- YouTube Search API costs quota (100 units/search); cache avoids repeat searches.
- `tokens.json`, `.env`, cache/results are gitignored (contain secrets/local data).
