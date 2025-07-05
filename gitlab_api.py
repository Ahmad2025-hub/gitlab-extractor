"""
gitlab_api.py
Module for GitLab API queries and timelog summarization logic.
"""

from gql import Client
from gql.transport.aiohttp import AIOHTTPTransport


class API:
    """
    Class for handling GitLab API interactions.
    This class is a placeholder for future enhancements and encapsulates the API logic.
    """

    access_token: str
    transport: AIOHTTPTransport
    client: Client

    def __init__(self, access_token: str):
        """
        Initializes the API client with the provided access token.

        Args:
            access_token (str): GitLab personal access token.
        """
        self.access_token = access_token
        self.transport = AIOHTTPTransport(
            url="https://gitlab.dit.htwk-leipzig.de/api/graphql",
            headers={"Authorization": f"Bearer {self.access_token}"},
            ssl=False,
        )
        self.client = Client(transport=self.transport, fetch_schema_from_transport=True)
