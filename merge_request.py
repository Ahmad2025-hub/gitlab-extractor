import gitlab_api
from gql import gql


class MergeRequestData:
    """
    Class for encapsulating merge request data and providing methods to query it from the GitLab GraphQL API.
    """

    api: gitlab_api.API
    data: dict

    def __init__(self, api, data=None):
        """
        Initializes the MergeRequestData with the provided API client and optional data.

        Args:
            api (gitlab_api.API): An instance of the API class for GitLab API access.
            data (dict, optional): The JSON data object containing merge request info.
        """
        self.api = api
        if data is not None:
            self.data = data

    def query(self, group, state=None, author_username=None, draft=False):
        """
        Queries the GitLab GraphQL API for merge requests for a given group and optional filters.

        Args:
            group (str): Full path of the GitLab group.
            state (str, optional): State of the merge requests (e.g., 'opened', 'closed', 'merged').
            author_username (str, optional): Username of the merge request author.

        Returns:
            MergeRequestData: self, with the data attribute populated.
        """
        query = gql(
            """
            query ($group: ID!, $state: MergeRequestState, $authorUsername: String, $draft: Boolean = false) {
              group(fullPath: $group) {
                mergeRequests(state: $state, authorUsername: $authorUsername, draft: $draft) {
                  nodes {
                    iid
                    title
                    state
                    createdAt
                    mergedAt
                    closedAt
                    author { username name }
                    webUrl
                    reviewers {
                        count
                        nodes {
                            username
                        }
                    }
                  }
                }
              }
            }
            """
        )
        params = {
            "group": group,
            "state": state,
            "authorUsername": author_username,
            "draft": draft,
        }
        self.data = self.api.client.execute(query, variable_values=params)
        return self

    def reviewers_count(self):
        """
        Returns a dictionary mapping each merge request IID to a tuple:
        (number of reviewers, list of reviewer usernames).
        Returns:
            dict: {iid (str): (reviewer_count (int), reviewer_usernames (list[str]))}
        """
        if not hasattr(self, "data") or not self.data:
            return {}
        result = {}
        nodes = self.data.get("group", {}).get("mergeRequests", {}).get("nodes", [])
        for mr in nodes:
            reviewers = []
            if "reviewers" in mr and "nodes" in mr["reviewers"]:
                reviewers = [
                    r.get("username")
                    for r in mr["reviewers"]["nodes"]
                    if r.get("username")
                ]
            result[mr.get("iid")] = (mr["reviewers"]["count"], reviewers)
        return result
