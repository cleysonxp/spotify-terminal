import os
import time

from app.config import Config
from app.services.spotify_service import SpotifyService
from app.services.lyrics_service import LyricsService
from app.services.player_service import PlayerService
from app.services.lyric_sync_service import LyricSyncService
from app.services.spotify_auth_service import SpotifyAuthService

class Application:

    def __init__(self):

        self.config = Config()

        self.spotify = SpotifyService()
        self.lyrics = LyricsService()
        self.player = PlayerService()
        self.lyric_sync = LyricSyncService()
        self.auth = SpotifyAuthService()

    def run(self):

        self._print_header("Spotify Terminal")

        token = self.auth.authenticate()

        self.play_current_track(token)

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

    def show_current_track(self, track):

        self._print_header("MÚSICA ATUAL")

        self._print_field("Nome", track.name)
        self._print_field("Artista", track.artist_name)
        self._print_field("Álbum", track.album_name)
        self._print_field(
            "Duração",
            self.format_duration(track.duration_ms)
        )
        self._print_field(
            "Posição",
            self.format_duration(track.progress_ms)
        )
        self._print_field(
            "Tocando",
            "Sim" if track.is_playing else "Não"
        )

    def show_current_lyric(self, lyric):

        self._print_header("LETRA ATUAL")

        if lyric is None:
            print("Nenhuma linha encontrada.")
            return

        print(lyric.text)

    def play_current_track(self, token):

        # Busca a música que está tocando
        current_track = self.player.get_currently_playing(
            token.access_token
        )

        if current_track is None:
            print("\nNenhuma música está tocando.")
            return

        # Busca a letra da música
        lyrics = self.lyrics.get_lyrics(
            current_track.artist_name,
            current_track.name
        )

        if lyrics is None:
            print("\nLetra não encontrada.")
            return

        if not lyrics.synced_lyrics:
            print("\nLetra sincronizada não encontrada.")
            return

        # Converte a letra sincronizada para LyricLine
        lines = self.lyric_sync.parse_synced_lyrics(
            lyrics.synced_lyrics
        )

        if not lines:
            print("\nNão foi possível processar a letra.")
            return

        # Inicia a sincronização
        self._sync_lyrics(
            token.access_token,
            current_track,
            lines
        )

    def _sync_lyrics(
            self,
            access_token,
            current_track,
            lines
    ):

        last_line = None

        while True:

            # Busca novamente o estado atual do Spotify
            updated_track = self.player.get_currently_playing(
                access_token
            )

            # Não existe mais reprodução
            if updated_track is None:
                print("\nA reprodução foi encerrada.")
                break

            # ==================================================
            # Verifica se a música mudou
            # ==================================================

            if updated_track.id != current_track.id:

                print("\nMúsica alterada. Buscando nova letra...")

                lyrics = self.lyrics.get_lyrics(
                    updated_track.artist_name,
                    updated_track.name
                )

                if lyrics is None:
                    print("\nLetra não encontrada.")
                    break

                if not lyrics.synced_lyrics:
                    print("\nLetra sincronizada não encontrada.")
                    break

                lines = self.lyric_sync.parse_synced_lyrics(
                    lyrics.synced_lyrics
                )

                current_track = updated_track

                last_line = None

            # ==================================================
            # Encontra a linha atual
            # ==================================================

            current_line = self.lyric_sync.get_current_line(
                lines,
                updated_track.progress_ms
            )

            # ==================================================
            # Atualiza o terminal somente quando necessário
            # ==================================================

            if current_line != last_line:
                self._clear_screen()

                self.show_current_track(
                    updated_track
                )

                self.show_current_lyric(
                    current_line
                )

                last_line = current_line

            time.sleep(0.5)

    def _clear_screen(self):

        os.system("cls" if os.name == "nt" else "clear")