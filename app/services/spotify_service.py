import httpx

from app.config import Config
from app.models.album import Album


class SpotifyService:

    TOKEN_URL = "https://accounts.spotify.com/api/token"
    SEARCH_URL = "https://api.spotify.com/v1/search"
    ARTIST_URL = "https://api.spotify.com/v1/artists"

    def __init__(self):
        self.config = Config()
        self.access_token = None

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
            raise Exception(f"Erro ao autenticar: {response.text}")

        token = response.json()
        self.access_token = token["access_token"]

    def search_artist(self, artist_name):

        if not self.access_token:
            self.authenticate()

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
            raise Exception(f"Erro ao pesquisar artista: {response.text}")

        return response.json()

    def get_artist_albums(self, artist_id):

        if not self.access_token:
            self.authenticate()

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        response = httpx.get(
            f"https://api.spotify.com/v1/artists/{artist_id}/albums",
            headers=headers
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