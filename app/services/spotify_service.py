import httpx

from app.config import Config
from app.models.artist import Artist
from app.models.album import Album
from app.models.track import Track

class SpotifyService:

    TOKEN_URL = "https://accounts.spotify.com/api/token"
    SEARCH_URL = "https://api.spotify.com/v1/search"
    ARTIST_URL = "https://api.spotify.com/v1/artists"

    def __init__(self):
        self.config = Config()
        self.access_token = None

    def _ensure_authenticated(self):
        """
        Garante que exista um Access Token válido.
        """
        if not self.access_token:
            self.authenticate()

    def authenticate(self):

        data = {
            "grant_type": "client_credentials",
            "client_id": self.config.SPOTIFY_CLIENT_ID,
            "client_secret": self.config.SPOTIFY_CLIENT_SECRET
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        response = httpx.post(
            self.TOKEN_URL,
            data=data,
            headers=headers
        )

        if response.status_code != 200:
            raise Exception(
                f"Erro ao autenticar: {response.text}"
            )

        token = response.json()
        self.access_token = token["access_token"]

    def search_artist(self, artist_name):

        self._ensure_authenticated()

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "q": artist_name,
            "type": "artist",
            "limit": 10
        }

        response = httpx.get(
            self.SEARCH_URL,
            headers=headers,
            params=params
        )

        if response.status_code != 200:
            raise Exception(
                f"Erro ao pesquisar artista: {response.text}"
            )

        data = response.json()

        artists = []

        for item in data["artists"]["items"]:

            artist = Artist(
                id=item["id"],
                name=item["name"]
            )

            artists.append(artist)

        return artists

    def get_artist_albums(self, artist_id):

        self._ensure_authenticated()

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        response = httpx.get(
            f"{self.ARTIST_URL}/{artist_id}/albums",
            headers=headers
        )

        if response.status_code != 200:
            raise Exception(
                f"Erro ao buscar álbuns: {response.text}"
            )

        data = response.json()

        albums = []

        for item in data["items"]:

            album = Album(
                id=item["id"],
                name=item["name"],
                release_date=item["release_date"],
                total_tracks=item["total_tracks"]
            )

            albums.append(album)

        return albums

    def get_album_tracks(self, album_id):

        self._ensure_authenticated()

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        response = httpx.get(
            f"https://api.spotify.com/v1/albums/{album_id}/tracks",
            headers=headers
        )

        if response.status_code != 200:
            raise Exception(
                f"Erro ao buscar músicas: {response.text}"
            )

        data = response.json()

        tracks = []

        for item in data["items"]:
            track = Track(
                id=item["id"],
                name=item["name"],
                duration_ms=item["duration_ms"],
                track_number=item["track_number"]
            )

            tracks.append(track)

        return tracks