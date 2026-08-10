import httpx

from app.models.current_track import CurrentTrack


class PlayerService:

    CURRENTLY_PLAYING_URL = (
        "https://api.spotify.com/v1/me/player/currently-playing"
    )

    def get_currently_playing(self, access_token):

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        response = httpx.get(
            self.CURRENTLY_PLAYING_URL,
            headers=headers
        )

        if response.status_code == 204:
            return None

        if response.status_code != 200:
            raise Exception(
                f"Erro ao buscar música atual: {response.text}"
            )

        data = response.json()

        item = data["item"]

        track = CurrentTrack(
            id=item["id"],
            name=item["name"],
            artist_name=item["artists"][0]["name"],
            album_name=item["album"]["name"],
            duration_ms=item["duration_ms"],
            progress_ms=data["progress_ms"],
            is_playing=data["is_playing"]
        )

        return track