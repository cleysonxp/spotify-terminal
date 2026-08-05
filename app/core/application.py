from app.config import Config
from app.services.spotify_service import SpotifyService


class Application:

    def __init__(self):
        self.config = Config()
        self.spotify = SpotifyService()

    def run(self):

        self.show_header()

        artist = self.select_artist()

        if artist is None:
            return

        album = self.select_album(artist)

        if album is None:
            return

        track = self.select_track(album)

        if track is None:
            return

        self.show_track_details(track)

    def show_header(self):

        print("=" * 50)
        print("Spotify Terminal")
        print("=" * 50)

    def select_artist(self):

        artist_name = input("Digite o nome do artista: ")

        artists = self.spotify.search_artist(artist_name)

        if not artists:
            print("Nenhum artista encontrado.")
            return None

        print("\nResultados encontrados:\n")

        for index, artist in enumerate(artists, start=1):
            print(f"{index} - {artist.name}")

        try:
            option = int(input("\nEscolha um artista: "))
        except ValueError:
            print("Digite apenas números.")
            return None

        if option < 1 or option > len(artists):
            print("Opção inválida.")
            return None

        return artists[option - 1]

    def select_album(self, artist):

        albums = self.spotify.get_artist_albums(artist.id)

        if not albums:
            print("Nenhum álbum encontrado.")
            return None

        print("\n" + "=" * 50)
        print(f"Álbuns de {artist.name}")
        print("=" * 50)

        for index, album in enumerate(albums, start=1):
            print(f"{index} - {album.name}")
            print(f"   Lançamento: {album.release_date}")
            print(f"   Faixas: {album.total_tracks}")
            print("-" * 50)

        try:
            option = int(input("\nEscolha um álbum: "))
        except ValueError:
            print("Digite apenas números.")
            return None

        if option < 1 or option > len(albums):
            print("Opção inválida.")
            return None

        return albums[option - 1]

    def select_track(self, album):

        tracks = self.spotify.get_album_tracks(album.id)

        if not tracks:
            print("Nenhuma música encontrada.")
            return None

        print("\n" + "=" * 50)
        print(f"Músicas de {album.name}")
        print("=" * 50)

        for track in tracks:
            print(f"{track.track_number} - {track.name}")

        try:
            option = int(input("\nEscolha uma música: "))
        except ValueError:
            print("Digite apenas números.")
            return None

        if option < 1 or option > len(tracks):
            print("Opção inválida.")
            return None

        return tracks[option - 1]

    def show_track_details(self, track):

        print("\n" + "=" * 50)
        print("MÚSICA SELECIONADA")
        print("=" * 50)

        print(f"Nome: {track.name}")
        print(f"Duração: {self.format_duration(track.duration_ms)}")
        print(f"Faixa: {track.track_number}")

    def format_duration(self, duration_ms):

        total_seconds = duration_ms // 1000

        minutes = total_seconds // 60

        seconds = total_seconds % 60

        return f"{minutes}:{seconds:02d}"