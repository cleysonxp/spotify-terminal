class AuthToken:

    def __init__(
        self,
        access_token,
        refresh_token,
        expires_in,
        token_type,
        scope
    ):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.expires_in = expires_in
        self.token_type = token_type
        self.scope = scope