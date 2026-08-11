class TerminalUI:

    def show_header(self, title):

        print("\n" + "=" * 50)
        print(title.center(50))
        print("=" * 50)

    def show_field(self, label, value):

        print(f"{label:<12}: {value}")

    def show_separator(self):

        print("-" * 50)

    def show_track_details(
            self,
            artist,
            album,
            track
    ):

        self.show_header("MÚSICA SELECIONADA")

        self.show_field("Nome", track.name)
        self.show_field("Artista", artist.name)
        self.show_field("Álbum", album.name)
        self.show_field("Faixa", track.track_number)

        self.show_field(
            "Duração",
            self.format_duration(track.duration_ms)
        )

    def show_current_track(self, track):

        self.show_header("MÚSICA ATUAL")

        self.show_field("Nome", track.name)
        self.show_field("Artista", track.artist_name)
        self.show_field("Álbum", track.album_name)

        self.show_progress_bar(
            track.progress_ms,
            track.duration_ms
        )

        self.show_field(
            "Tocando",
            "Sim" if track.is_playing else "Não"
        )

    def show_lyrics(self, lyrics):

        self.show_header("LETRA")

        print(lyrics.plain_lyrics)

    def show_current_lyric(self, lyric):

        self.show_header("LETRA ATUAL")

        if lyric is None:
            print("Nenhuma linha encontrada.")
            return

        print(lyric.text)

    def format_duration(self, duration_ms):

        total_seconds = duration_ms // 1000

        minutes = total_seconds // 60

        seconds = total_seconds % 60

        return f"{minutes}:{seconds:02d}"

    def show_progress_bar(
            self,
            progress_ms,
            duration_ms,
            width=30
    ):

        if duration_ms <= 0:
            return

        progress = progress_ms / duration_ms

        progress = max(0, min(progress, 1))

        filled = int(width * progress)

        empty = width - filled

        bar = "━" * filled + "░" * empty

        current = self.format_duration(progress_ms)
        duration = self.format_duration(duration_ms)

        print(
            f"{current} {bar} {duration}"
        )

    def show_synced_lyrics(
            self,
            lines,
            current_index
    ):

        self.show_header("LETRA")

        if current_index is None:
            print("A letra ainda não começou.")
            return

        previous_line = None
        current_line = lines[current_index]
        next_line = None

        if current_index > 0:
            previous_line = lines[current_index - 1]

        if current_index < len(lines) - 1:
            next_line = lines[current_index + 1]

        if previous_line:
            print(previous_line.text.center(50))

        print()

        print(
            f"➜ {current_line.text}".center(50)
        )

        print()

        if next_line:
            print(next_line.text.center(50))