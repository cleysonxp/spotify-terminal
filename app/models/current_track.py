class CurrentTrack:

    def __init__(
        self,
        id,
        name,
        artist_name,
        album_name,
        duration_ms,
        progress_ms,
        is_playing
    ):
        self.id = id
        self.name = name
        self.artist_name = artist_name
        self.album_name = album_name
        self.duration_ms = duration_ms
        self.progress_ms = progress_ms
        self.is_playing = is_playing