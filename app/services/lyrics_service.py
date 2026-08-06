import httpx

from app.models.lyrics import Lyrics


class LyricsService:

    BASE_URL = "https://lrclib.net/api"

    def get_lyrics(self, artist_name, track_name):

        params = {
            "artist_name": artist_name,
            "track_name": track_name
        }

        response = httpx.get(
            f"{self.BASE_URL}/get",
            params=params
        )

        if response.status_code == 404:
            return None

        if response.status_code != 200:
            raise Exception(
                f"Erro ao buscar letra: {response.text}"
            )

        data = response.json()

        return Lyrics(
            track_name=data["trackName"],
            artist_name=data["artistName"],
            album_name=data["albumName"],
            duration=data["duration"],
            plain_lyrics=data["plainLyrics"],
            synced_lyrics=data["syncedLyrics"]
        )