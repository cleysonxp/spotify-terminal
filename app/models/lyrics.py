class Lyrics:

    def __init__(
        self,
        track_name,
        artist_name,
        album_name,
        duration,
        plain_lyrics,
        synced_lyrics
    ):
        self.track_name = track_name
        self.artist_name = artist_name
        self.album_name = album_name
        self.duration = duration
        self.plain_lyrics = plain_lyrics
        self.synced_lyrics = synced_lyrics