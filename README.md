# spotube

CLI tool to convert a Spotify playlist into a YouTube playlist (Spotify -> YouTube). YouTube -> Spotify is not built yet.

## MVP (current)
- Read tracks from a Spotify playlist (paginated).
- For each track, search YouTube and pick the best match (title/duration scoring + artist/VEVO/topic checks).
- Save results to `results.json`; cache YouTube lookups in `youtube_cache.json` to save quota.
- Optionally create a private YouTube playlist from the matched video IDs.

## Setup
1. Create a virtual env and install deps:
   - `python -m venv .venv` (creates an isolated package folder)
   - `source .venv/bin/activate` (activates it for this shell)
   - `pip install -r requirements.txt` (installs project packages)
2. Create `.env` (see `.env.example`) with:
   - `client_spotify_id`, `client_spotify_secret`
   - `youtube_api_key` (for YouTube search)
   - `youtube_client_id`, `youtube_client_secret` (for creating playlists)
3. Run Spotify auth once to create `tokens.json`:
   - `python spotify_auth.py` (opens browser, you paste the callback URL)
4. For playlist creation, enable YouTube Data API v3 in Google Cloud, create an OAuth client of type Desktop app, add `http://localhost:8888/` as an authorized redirect URI, and put its client ID/secret in `.env`.

## Run
- `python spotify_convert.py <spotify_playlist_id_or_url>`
  - takes a playlist ID or full Spotify playlist URL; writes `results.json` and prints match summary.
- `python spotify_convert.py --create-youtube-playlist <spotify_playlist_id_or_url>`
  - does the same, then creates a private YouTube playlist named after the Spotify playlist and prints its URL.
  - first run opens a browser for YouTube consent and saves `youtube_tokens.json`.
- Optional: `SPOTUBE_VERBOSE=1` to see per-candidate scoring/debug output.

## Notes / limits
- Only matched tracks are added; `no_match` rows in `results.json` are skipped.
- The API key can search public YouTube data but cannot write to your account; playlist creation uses OAuth.
- YouTube search and playlist writes both cost API quota; the cache avoids repeat searches.
- `tokens.json`, `youtube_tokens.json`, `.env`, cache/results are gitignored (contain secrets/local data).
