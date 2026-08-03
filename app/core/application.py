from app.config import Config


class Application:

    def __init__(self):
        self.config = Config()

    def run(self):

        print("=" * 40)
        print("Spotify Terminal")
        print("=" * 40)

        print("Inicializando aplicação...")

        if not self.config.SPOTIFY_CLIENT_ID:
            raise Exception("SPOTIFY_CLIENT_ID não encontrado.")

        print("Configurações carregadas.")

        print("Aplicação pronta.")