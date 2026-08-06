from app.core.application import Application
from pprint import pprint

def main():
    # app = Application()
    # app.run()

    from app.services.spotify_auth_service import SpotifyAuthService

    auth = SpotifyAuthService()

    auth.authenticate()

if __name__ == "__main__":
    main()