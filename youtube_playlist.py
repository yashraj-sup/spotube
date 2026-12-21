from google.auth.transport.requests import AuthorizedSession

PLAYLISTS_URL = "https://www.googleapis.com/youtube/v3/playlists"
PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems"


def report_error(action, response):
    print(action, "failed:", response.status_code)
    try:
        reason = response.json()["error"]["errors"][0]["reason"]
        print("reason:", reason)
    except (ValueError, KeyError, IndexError):
        print(response.text[:300])


def create_playlist(session, title, description="", privacy_status="private"):
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
        },
        "status": {
            "privacyStatus": privacy_status,
        },
    }
    response = session.post(PLAYLISTS_URL, params={"part": "snippet,status"}, json=body)
    if response.status_code != 200:
        report_error("playlist create", response)
        return None
    playlist_id = response.json()["id"]
    return {
        "id": playlist_id,
        "url": "https://www.youtube.com/playlist?list=" + playlist_id,
    }


def add_video_to_playlist(session, playlist_id, video_id, position=None):
    snippet = {
        "playlistId": playlist_id,
        "resourceId": {
            "kind": "youtube#video",
            "videoId": video_id,
        },
    }
    if position is not None:
        snippet["position"] = position
    response = session.post(
        PLAYLIST_ITEMS_URL,
        params={"part": "snippet"},
        json={"snippet": snippet},
    )
    if response.status_code != 200:
        report_error("video insert", response)
        return False
    return True


def collect_video_ids(results):
    video_ids = []
    seen = set()
    for entry in results:
        video_id = entry.get("id")
        if video_id and video_id not in seen:
            seen.add(video_id)
            video_ids.append(video_id)
    return video_ids


def create_playlist_from_results(credentials, results, title, description=""):
    video_ids = collect_video_ids(results)
    if not video_ids:
        print("no matched video IDs in results.json")
        return None
    session = AuthorizedSession(credentials)
    playlist = create_playlist(session, title, description)
    if playlist is None:
        return None
    print("created playlist:", title)
    added = 0
    for position, video_id in enumerate(video_ids):
        if add_video_to_playlist(session, playlist["id"], video_id, position):
            added += 1
        else:
            print("skipped video:", video_id)
    print("added", added, "/", len(video_ids), "videos")
    print("playlist URL:", playlist["url"])
    return {
        "id": playlist["id"],
        "url": playlist["url"],
        "added": added,
        "total": len(video_ids),
    }
