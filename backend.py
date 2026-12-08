import subprocess
import json
import re
from pathlib import Path
from ytmusicapi import YTMusic #just for getting info, faster than yt-dlp and wont get blocked by security
import yt_dlp
yt = YTMusic()
musdir = Path.cwd() / 'Music'

#-#-#-# STUFF THAT WILL BE CALLED FROM FRONTEND #-#-#-#

# youtube music API cause its much faster than scraping #

def find_artist(name): #literally just fetches a list of results for searches
    results = yt.search(name, filter='artists', limit=30) # we arent gonna need more than 30
    if not results: #if ya dont get nothin
        return None
    return results

def get_releases(browse_id):
    info = yt.get_artist(browse_id)

    # Literally just fetch the browseId for all the lists #
    release_ids = []
    for section in ("albums", "singles"):
        data = info.get(section) #this is the youtube api stuff im not adding comments for it because it kinda just reads like english anyways
        if not data:
            continue # I mean i dont think youll be looking at an empty channel but just incase
        items = data["results"]
        if "browseId" in data and "params" in data: #again you should always have both but just incase
            items = yt.get_artist_albums(data["browseId"], data["params"])
        for i in items:
            if i["browseId"] not in release_ids: # removing doubles cause sometimes its listed in singles and albums
                release_ids.append(i["browseId"])
    # browse IDS fetched #


    # Now we get the actual stuff from it
    releases = []
    for relid in release_ids:
        album = yt.get_album(relid)
        cover = album["thumbnails"][-1]["url"] if album.get("thumbnails") else None # i actually dont get how this works but it does, thanks stackoverflow

        tracks = []
        for t in album["tracks"]:
            if not t.get("videoId"):
                continue #this also should never be missing but error handling

            # FOR SONGS
            tracks.append({
                "kind": "track",
                "artist": info["name"],
                "title": t["title"],
                "id": t["videoId"],
                "views": t.get("views"), #this api sucks for organisation
                "thumbnail": cover
            })

        # ALBUM DATA
        releases.append({
            "kind": "album",
            "artist": info["name"],
            "title": album["title"],
            "type": album.get("type"), #this is for like what it actually is
            "year": album.get("year"), # i didnt even think about adding this and then i looked at images of spotify and had to
            "id": album["audioPlaylistId"], # such a long name damn
            "thumbnail": cover,
            "tracks": tracks
        })
    return releases #okay so this returns a list of albums and each album has all of the properties above and then an entire track list with its own properties as seen above


def geturl(item):
    if item["kind"] == "track":
        return f"https://music.youtube.com/watch?v={item['id']}" #if its on its own
    return f"https://music.youtube.com/playlist?list={item['id']}" #if its an album/list/single/ whatever



# actual download command(s) #

def safe(name):
    return re.sub(r'[\\/:*?"<>|]', '_', name).strip().strip('.') or "Unknown" #also got this off stack overflow i have no idea how re works but it does

def release_dir(artist, album_title):
    path = Path(musdir) / safe(artist) / safe(album_title)
    path.mkdir(parents=True, exist_ok=True) #magic gobbledygook its in the examples
    return path

def save_album_info(release, folder):
    text= json.dumps(release, indent=2, ensure_ascii=False) #slightly modified stolen code
    (folder / "album.json").write_text(text, encoding="utf-8")

def get_mp3(url, folder): #this actually works for both playlists and single songs but i figured we wont need to distinguish them if theyre going into the folders anyways
    paths = [] #instead of scraping terminal output we can just get them

    def got_path(d): #just a function to check if a process has finished to append the new filepath
        if d["status"] == "finished" and d["postprocessor"] == "MoveFiles": # this is literally just the same as the thing that prints the path at the end but we just check that the process is finished first
            paths.append(d["info_dict"]["filepath"])

    opts = {
        'format': 'bestaudio/best', #i probably dont need these comments now ive switched to the library cause they read what they mean anyways
        'postprocessors': [{
            'key': 'FFmpegExtractAudio', #this is what -x actually does
            'preferredcodec': 'mp3', #make it mp3
        }],
        'paths': {'home': str(folder)}, #which dir to use as main for saving, same as -P
        'outtmpl': '%(title)s.%(ext)s', #same naming stuff as before
        'download_archive': f'{musdir}/archive.txt',
        'quiet': True, #dont spam the terminal
        'postprocessor_hooks': [got_path], #gives us the final location once everything is moved
    }
    with yt_dlp.YoutubeDL(opts) as ydl: #long ass line so i just split it
        ydl.download([url]) #finally the actual video URL
    return "\n".join(paths) #fancy newline

def download(release, track=None):
    folder= release_dir(release["artist"], release["title"])
    save_album_info(release, folder)
    item = track or release #i couldve combined this... why did i do it this way
    return get_mp3(geturl(item), folder)
