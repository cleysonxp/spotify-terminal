from app.config import Config
from app.services.spotify_service import SpotifyService
from pprint import pprint


class Application:

    def __init__(self):
        self.config = Config()
        self.spotify = SpotifyService()

    def run(self):

        print("=" * 50)
        print("Spotify Terminal")
        print("=" * 50)

        artist_name = input("Digite o nome do artista: ")

        result = self.spotify.search_artist(artist_name)

        artists = result["artists"]["items"]

        if not artists:
            print("Nenhum artista encontrado.")
            return

        print("\nResultados encontrados:\n")

        for index, artist in enumerate(artists, start=1):
            print(f"{index} - {artist['name']}")

        option = int(input("\nEscolha um artista: "))

        if option < 1 or option > len(artists):
            print("Opção inválida.")
            return

        selected_artist = artists[option - 1]

        albums = self.spotify.get_artist_albums(selected_artist["id"])

        if not albums:
            print("Nenhum álbum encontrado.")
            return

        print("\n" + "=" * 50)
        print(f"Álbuns de {selected_artist['name']}")
        print("=" * 50)

        for index, album in enumerate(albums, start=1):
            print(f"{index} - {album.name}")
            print(f"   Lançamento: {album.release_date}")
            print(f"   Faixas: {album.total_tracks}")
            print("-" * 50)
