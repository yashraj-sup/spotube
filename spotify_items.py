import requests
import sys
from spotify_token import get_access_token

def get_playlist_items(playlist_id,headers):
    url= "https://api.spotify.com/v1/playlists/" + playlist_id + "/items"
    items=[]
    params={"limit":100, "offset":0}
    while url:
        response=requests.get(url,headers=headers, params=params)
        if response.status_code!=200:
            print(response.status_code, response.text)
            sys.exit()
        data=response.json()
        items.extend(data["items"])
        url=data.get("next")
        params=None
    return items

def get_playlist_info(playlist_id, headers):
    url = "https://api.spotify.com/v1/playlists/" + playlist_id
    response = requests.get(url, headers=headers, params={"fields": "name,description"})
    if response.status_code != 200:
        print(response.status_code, response.text)
        sys.exit()
    data = response.json()
    return {
        "name": data.get("name", ""),
        "description": data.get("description", "") or "",
    }


def build_spotify_tracks(items):
    tracks=[]
    skipped=0
    for entry in items:
        song=entry.get("item")
        if song is None:
            skipped+=1
            continue
        if song.get("type") != "track":
            skipped+=1
            continue
        artists=song.get("artists") or []
        artist=artists[0]["name"] if artists else ""
        tracks.append({"title":song.get("name",""),
                    "artist":artist,
                    "duration":round(song.get("duration_ms",0)/1000),
                    })
    print("skipped items:", skipped)
    return tracks

if __name__=="__main__":
    access_token=get_access_token()
    headers_dict={"Authorization":"Bearer " + access_token}
    result=get_playlist_items("2NNJSu3EPmbMlngY2UmC6A", headers_dict)
    result2=build_spotify_tracks(result)
    print(len(result2))
