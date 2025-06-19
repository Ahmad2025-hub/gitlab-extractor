import gitlab_api
import json
from gql import gql

class TimelogData:
    """
    Class for encapsulating timelog data and providing methods to summarize it.
    """
    api: gitlab_api.API
    data: dict

    _ignored_ids: list

    def __init__(self, api, data=None):
        """
        Initializes the TimelogData with the provided data.

        Args:
            data (dict): The JSON data object containing the timelogs, as returned by the GitLab GraphQL API.
        """
        self.api = api
        self._ignored_ids = []

        if data is not None:
            self.data = data

    def __str__(self):
        """
        Returns a human-readable string representation of the TimelogData object.
        """
        return json.dumps(self.data, indent=2)
    
    def __len__(self):
        """
        Returns the number of timelogs in the data.

        Returns:
            int: Number of timelogs.
        """
        return len(self.data['group']['timelogs']['nodes'])

    def query(self, group, start_date=None, end_date=None, username=None):
        """
        Queries the GitLab GraphQL API for timelogs for a given group and optional filters.

        Args:
            access_token (str): GitLab personal access token.
            group (str): Full path of the GitLab group.
            start_date (str, optional): Start date for filtering timelogs.
            end_date (str, optional): End date for filtering timelogs.
            username (str, optional): Username for filtering timelogs.

        Returns:
            dict: The result of the GraphQL query as a dictionary.
        """

        query = gql(
            """
            query ($group: ID!, $start_date: Time, $end_date: Time, $username: String) {
                group(fullPath: $group) {
                    timelogs (startDate: $start_date, endDate: $end_date, username: $username) {
                        nodes {
                            user { name }
                            issue {
                                title
                                iid
                                milestone { title }
                            }
                            spentAt
                            timeSpent
                            note { body }
                        }
                    }
                }
            }
            """
        )
        params = {
            "group": group,
            "start_date": start_date,
            "end_date": end_date,
            "username": username,
        }
        
        self.data = self.api.client.execute(query, variable_values=params)

        return self

    def ignored_ids(self, ids=None):
        """
        Returns a list of issue IDs that should be ignored in the summary.

        Returns:
            list: List of issue IDs to ignore.
        """

        if ids is not None:
            self._ignored_ids = ids

        return self._ignored_ids

    def summarize_by_issue(self):
        """
        Summarizes time logs per issue and returns them in a readable format.

        Args:
            data (dict): The JSON data object containing the timelogs, as returned by the GitLab GraphQL API.
            ignored_ids (list, optional): List of issue IDs to ignore in the summary. Defaults to [].

        Returns:
            tuple: (formatted_issue_times, total_time)
                formatted_issue_times (list of str): List of formatted strings summarizing time per issue.
                total_time (int): Total time spent (in seconds) across all issues (excluding ignored IDs).
        """
        issue_times: dict[str, int] = dict()
        total_time_seconds = 0

        for timelog in self.data['group']['timelogs']['nodes']:
            time_spent = timelog['timeSpent']
            total_time_seconds += time_spent

            if timelog['issue'] and timelog['issue']['iid'] and timelog['issue']['title']:
                issue_id = timelog['issue']['iid']
                if issue_id in self.ignored_ids():
                    continue
                issue_id = f"{issue_id}"
                if issue_id not in issue_times:
                    issue_times[issue_id] = time_spent
                else:
                    issue_times[issue_id] += time_spent
            else:
                # Ignore these timelogs, because they relate to merge requests
                pass

        formatted_issue_times : list[IssueTimelog] = []
        total_time: float = sum(issue_times.values())
        for issue_id, seconds in issue_times.items():
            time_spent = Time(seconds)
            percentage = (seconds / total_time) * 100 if total_time > 0 else 0.0
            formatted_issue_times.append(IssueTimelog(issue_id, time_spent, percentage))


        return formatted_issue_times, total_time



class Time:
    """
    Class for encapsulating time data.
    This class is a placeholder for future enhancements and encapsulates time-related logic.
    """

    seconds: int

    def __init__(self, seconds):
        """
        Initializes the Time object with the provided seconds.

        Args:
            seconds (int): Time in seconds.
        """
        self.seconds = seconds

    def __str__(self):
        """
        Formats seconds into a human-readable string.

        Args:
            seconds (int): Time in seconds.

        Returns:
            str: Formatted time string.
        """
        hours = self.seconds // 3600
        minutes = (self.seconds % 3600) // 60
        remaining_seconds = self.seconds % 60

        return f"{hours}h {minutes}m {remaining_seconds}s"


class IssueTimelog:
    """
    Class for encapsulating a single issue's timelog data.
    """
    issue_id: str
    time_spent: Time
    percentage: float

    def __init__(self, issue_id: str, time_spent: Time, percentage: float):
        """
        Initializes the IssueTimelog with the provided issue ID, time spent, and percentage.

        Args:
            issue_id (str): The ID of the issue.
            time_spent (int): Time spent on the issue in seconds.
            percentage (float): Percentage of total time spent on this issue.
        """
        self.issue_id = issue_id
        self.time_spent = time_spent
        self.percentage = percentage

    def __str__(self):
        """
        Returns a string representation of the IssueTimelog object.
        """

        return f"link:{{issues_base}}{self.issue_id}[#{self.issue_id}] | {self.time_spent} | {self.percentage:.2f}%"