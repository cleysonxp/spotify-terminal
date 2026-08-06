import base64
import hashlib
import secrets
import webbrowser


from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlencode, urlparse, parse_qs

from app.config import Config

class CallbackHandler(BaseHTTPRequestHandler):

    authorization_code = None

    def do_GET(self):

        query = urlparse(self.path).query

        params = parse_qs(query)

        CallbackHandler.authorization_code = params.get(
            "code",
            [None]
        )[0]

        self.send_response(200)

        self.send_header(
            "Content-type",
            "text/html"
        )

        self.end_headers()

        self.wfile.write(
            b"<h1>Autenticacao realizada com sucesso!</h1>"
        )



class SpotifyAuthService:

    AUTH_URL = "https://accounts.spotify.com/authorize"

    REDIRECT_URI = "http://127.0.0.1:8888/callback"

    SCOPES = (
        "user-read-playback-state "
        "user-modify-playback-state "
        "user-read-currently-playing"
    )

    def __init__(self):
        self.config = Config()
        self.code_verifier = None
        self.code_challenge = None

    def generate_code_verifier(self):

        self.code_verifier = secrets.token_urlsafe(64)

        return self.code_verifier

    def generate_code_challenge(self):

        digest = hashlib.sha256(
            self.code_verifier.encode()
        ).digest()

        challenge = base64.urlsafe_b64encode(
            digest
        ).decode()

        self.code_challenge = challenge.rstrip("=")

        return self.code_challenge

    def build_authorization_url(self):
        params = {
            "client_id": self.config.SPOTIFY_CLIENT_ID,
            "response_type": "code",
            "redirect_uri": self.REDIRECT_URI,
            "code_challenge_method": "S256",
            "code_challenge": self.code_challenge,
            "scope": self.SCOPES
        }

        return f"{self.AUTH_URL}?{urlencode(params)}"

    def authenticate(self):
        self.generate_code_verifier()

        self.generate_code_challenge()

        url = self.build_authorization_url()

        webbrowser.open(url)

        authorization_code = self.start_server()

        print("\nAuthorization Code recebido:\n")

        print(authorization_code)

    def start_server(self):
        server = HTTPServer(
            ("127.0.0.1", 8888),
            CallbackHandler
        )

        server.handle_request()

        server.server_close()

        return CallbackHandler.authorization_code
