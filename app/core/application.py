import os
import time
import threading

from app.config import Config
from app.services.spotify_service import SpotifyService
from app.services.lyrics_service import LyricsService
from app.services.player_service import PlayerService
from app.services.lyric_sync_service import LyricSyncService
from app.services.spotify_auth_service import SpotifyAuthService
from app.ui.terminal_ui import TerminalUI


class Application:

    def __init__(self):

        self.config = Config()

        self.spotify = SpotifyService()
        self.lyrics = LyricsService()
        self.player = PlayerService()
        self.lyric_sync = LyricSyncService()
        self.auth = SpotifyAuthService()

        self.ui = TerminalUI()

    def run(self):

        token = self.auth.authenticate()

        while True:

            self.ui.show_header("SPOTIFY TERMINAL")

            print("1. Buscar artista")
            print("2. Música atual")
            print("3. Sair")

            option = input("\nEscolha uma opção: ")

            if option == "1":
                self.search_music()

            elif option == "2":
                self.play_current_track(token)

            elif option == "3":
                print("\nAté logo!")
                break

            else:
                print("\nOpção inválida.")

    def select_artist(self):

        artist_name = input("Digite o nome do artista: ")

        artists = self.spotify.search_artist(artist_name)

        if not artists:
            print("Nenhum artista encontrado.")
            return None

        self.ui.show_header("RESULTADOS ENCONTRADOS")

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

        self.ui.show_header(
            f"ÁLBUNS DE {artist.name.upper()}"
        )

        for index, album in enumerate(albums, start=1):

            print(f"{index}. {album.name}")

            self.ui.show_field(
                "Lançamento",
                album.release_date
            )

            self.ui.show_field(
                "Faixas",
                album.total_tracks
            )

            self.ui.show_separator()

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

        self.ui.show_header(
            f"MÚSICAS DE {album.name.upper()}"
        )

        for track in tracks:
            print(
                f"{track.track_number:02d}. "
                f"{track.name}"
            )

        try:
            option = int(input("\nEscolha uma música: "))
        except ValueError:
            print("Digite apenas números.")
            return None

        if option < 1 or option > len(tracks):
            print("Opção inválida.")
            return None

        return tracks[option - 1]

    def play_current_track(self, token):

        current_track = self.player.get_currently_playing(
            token.access_token
        )

        if current_track is None:
            print("\nNenhuma música está tocando.")
            return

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

        lines = self.lyric_sync.parse_synced_lyrics(
            lyrics.synced_lyrics
        )

        if not lines:
            print("\nNão foi possível processar a letra.")
            return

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

        last_index = None

        stop_event = threading.Event()

        input_thread = threading.Thread(
            target=self._wait_for_quit,
            args=(stop_event,),
            daemon=True
        )

        input_thread.start()

        while not stop_event.is_set():

            updated_track = self.player.get_currently_playing(
                access_token
            )

            if updated_track is None:
                print("\nA reprodução foi encerrada.")
                break

            # ==================================================
            # Verifica se a música mudou
            # ==================================================

            if updated_track.id != current_track.id:

                print(
                    "\nMúsica alterada. "
                    "Buscando nova letra..."
                )

                lyrics = self.lyrics.get_lyrics(
                    updated_track.artist_name,
                    updated_track.name
                )

                if lyrics is None:
                    print("\nLetra não encontrada.")
                    break

                if not lyrics.synced_lyrics:
                    print(
                        "\nLetra sincronizada "
                        "não encontrada."
                    )
                    break

                lines = self.lyric_sync.parse_synced_lyrics(
                    lyrics.synced_lyrics
                )

                current_track = updated_track

                last_index = None

            # ==================================================
            # Encontra a linha atual
            # ==================================================

            current_index = self.lyric_sync.get_current_line_index(
                lines,
                updated_track.progress_ms
            )

            # ==================================================
            # Atualiza a interface
            # ==================================================

            if current_index != last_index:
                self._clear_screen()

                self.ui.show_current_track(
                    updated_track
                )

                self.ui.show_synced_lyrics(
                    lines,
                    current_index
                )

                print("\nDigite Q + ENTER para voltar ao menu.")

                last_index = current_index

            time.sleep(0.5)

        stop_event.set()

    def _clear_screen(self):

        os.system(
            "cls" if os.name == "nt" else "clear"
        )

    def search_music(self):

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

        self.ui.show_track_details(
            artist,
            album,
            track
        )

        if lyrics is None:
            print("\nLetra não encontrada.")
            return

        self.ui.show_lyrics(lyrics)

        input("\nPressione ENTER para voltar ao menu...")

    def _wait_for_quit(self, stop_event):

        while not stop_event.is_set():

            command = input().strip().lower()

            if command == "q":
                stop_event.set()
                break