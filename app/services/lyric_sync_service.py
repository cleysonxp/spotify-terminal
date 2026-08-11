import re

from app.models.lyric_line import LyricLine


class LyricSyncService:

    TIMESTAMP_PATTERN = re.compile(
        r"\[(\d{2}):(\d{2})\.(\d{2,3})\](.*)"
    )

    def parse_synced_lyrics(self, synced_lyrics):

        if not synced_lyrics:
            return []

        lines = []

        for line in synced_lyrics.splitlines():

            match = self.TIMESTAMP_PATTERN.match(line)

            if not match:
                continue

            minutes = int(match.group(1))
            seconds = int(match.group(2))
            milliseconds = int(match.group(3))

            if len(match.group(3)) == 2:
                milliseconds *= 10

            time_ms = (
                minutes * 60 * 1000
                + seconds * 1000
                + milliseconds
            )

            text = match.group(4).strip()

            lines.append(
                LyricLine(
                    time_ms=time_ms,
                    text=text
                )
            )

        return lines

    def get_current_line(self, lines, progress_ms):

        current_line = None

        for line in lines:

            if line.time_ms <= progress_ms:
                current_line = line
            else:
                break

        return current_line

    def get_current_line_index(self, lines, progress_ms):

        current_index = None

        for index, line in enumerate(lines):

            if line.time_ms <= progress_ms:
                current_index = index
            else:
                break

        return current_index