
import os

class song:
    def __init__(self, Artist, Playlist):
        self.Artist = Artist
        self.Playlist = Playlist

maindir = os.system('pwd')
docdir = f'{maindir}/Music'