from spotify_token import get_access_token
from spotify_items import get_playlist_info, get_playlist_items, build_spotify_tracks
from explore import search, get_duration, build_candidates, gives_winner, clean
from youtube_auth import get_youtube_credentials
from youtube_playlist import create_playlist_from_results
import json
import sys
import os

CACHE_FILE="youtube_cache.json"
MIN_SCORE=45

def playlist_id_from_input(value):
    if "/playlist/" in value:
        value=value.split("/playlist/")[1]
    return value.split("?")[0].strip()

def parse_args(arguments):
    create_playlist="--create-youtube-playlist" in arguments
    remaining=[argument for argument in arguments if argument!="--create-youtube-playlist"]
    if not remaining:
        return None, False
    return playlist_id_from_input(remaining[0]), create_playlist

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE,"r", encoding="utf-8") as file:
            return json.load(file)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as yt:
        json.dump(cache,yt,indent=4,ensure_ascii=False)

def get_candidate(track,cache):
    key=clean(track["artist"]) + "|" + clean(track["title"])
    if key in cache:
        return cache[key], False
    search_response2=search(track["title"],track["artist"])
    if search_response2 is None:
        print("search failed for:", track["title"])
        return [], False
    duration_response2=get_duration(search_response2)
    if duration_response2 is None:
        print("duration lookup failed for:", track["title"])
        return [], False
    candidates2=build_candidates(search_response2,duration_response2)
    cache[key]=candidates2
    return candidates2, True

if __name__=="__main__":
    playlist_id,create_youtube_playlist=parse_args(sys.argv[1:])
    if playlist_id is None:
        print("usage: python spotify_convert.py [--create-youtube-playlist] <spotify_playlist_id_or_url>")
        sys.exit(1)
    headers_dict={"Authorization": "Bearer " + get_access_token()}
    playlist_info=None
    if create_youtube_playlist:
        playlist_info=get_playlist_info(playlist_id,headers_dict)
    calling_get_playlist_items=get_playlist_items(playlist_id,headers_dict)
    tracks=build_spotify_tracks(calling_get_playlist_items)
    cache=load_cache()
    results=[]
    cache_changed=False
    for track in tracks:
        candidates,changed=get_candidate(track,cache)
        cache_changed=cache_changed or changed
        winner,score=gives_winner(candidates,track)
        if winner is None or score is None or score < MIN_SCORE:
            winner_title=None
            channel=None
            video_id=None
            status="no_match"
        else:
            winner_title=winner["title"]
            channel=winner["channel"]
            video_id=winner["ID"]
            status="matched"
        results.append({"spotify_title":track["title"],"artist":track["artist"],"duration":track["duration"],"winner_title":winner_title,"channel":channel,"id":video_id,"score":score,"status":status})
        if changed:
            save_cache(cache)
    with open("results.json","w",encoding="utf-8") as r:
        json.dump(results,r,indent=4,ensure_ascii=False)
    matched=sum(1 for item in results if item["status"]=="matched")
    print("matched", matched, "/", len(results))
    for item in results:
        print(item["spotify_title"], "->",  item["winner_title"], "|", item["score"], "|", item["status"])
    if create_youtube_playlist:
        credentials=get_youtube_credentials()
        if credentials is None:
            sys.exit(1)
        title=playlist_info["name"] or playlist_id
        description=playlist_info["description"] or "Converted from Spotify playlist " + playlist_id
        create_playlist_from_results(credentials,results,title,description)
    



