from app.config import Config
from app.services.spotify_service import SpotifyService
from app.services.lyrics_service import LyricsService


class Application:

    def __init__(self):
        self.config = Config()
        self.spotify = SpotifyService()
        self.lyrics = LyricsService()

    def run(self):

        self._print_header("Spotify Terminal")

        artist = self.select_artist()

        if artist is None:
            return

        album = self.select_album(artist)

        if album is None:
            return

        track = self.select_track(album)

        if track is None:
            return

        lyrics = self.lyrics.get_lyrics(
            artist.name,
            track.name
        )

        self.show_track_details(
            artist,
            album,
            track
        )

        if lyrics is None:
            print("\nLetra não encontrada.")
            return

        self.show_lyrics(lyrics)

    def select_artist(self):

        artist_name = input("Digite o nome do artista: ")

        artists = self.spotify.search_artist(artist_name)

        if not artists:
            print("Nenhum artista encontrado.")
            return None

        self._print_header("RESULTADOS ENCONTRADOS")

        for index, artist in enumerate(artists, start=1):
            print(f"{index}. {artist.name}")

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

        self._print_header(f"ÁLBUNS DE {artist.name.upper()}")

        for index, album in enumerate(albums, start=1):

            print(f"{index}. {album.name}")

            self._print_field("Lançamento", album.release_date)
            self._print_field("Faixas", album.total_tracks)

            self._print_separator()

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

        self._print_header(f"MÚSICAS DE {album.name.upper()}")

        for track in tracks:
            print(f"{track.track_number:02d}. {track.name}")

        try:
            option = int(input("\nEscolha uma música: "))
        except ValueError:
            print("Digite apenas números.")
            return None

        if option < 1 or option > len(tracks):
            print("Opção inválida.")
            return None

        return tracks[option - 1]

    def show_track_details(
        self,
        artist,
        album,
        track
    ):

        self._print_header("MÚSICA SELECIONADA")

        self._print_field("Nome", track.name)
        self._print_field("Artista", artist.name)
        self._print_field("Álbum", album.name)
        self._print_field("Faixa", track.track_number)
        self._print_field(
            "Duração",
            self.format_duration(track.duration_ms)
        )

    def show_lyrics(self, lyrics):

        self._print_header("LETRA")

        print(lyrics.plain_lyrics)

    def format_duration(self, duration_ms):

        total_seconds = duration_ms // 1000

        minutes = total_seconds // 60

        seconds = total_seconds % 60

        return f"{minutes}:{seconds:02d}"

    def _print_header(self, title):

        print("\n" + "=" * 50)
        print(title.center(50))
        print("=" * 50)

    def _print_separator(self):

        print("-" * 50)

    def _print_field(self, label, value):

        print(f"{label:<12}: {value}")