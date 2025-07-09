from dataclasses import dataclass
from typing import Optional
import unicodedata
import gitlab_api
import json
from gql import gql


@dataclass
class Issue:
    """
    Class for storing issue data.
    """

    iid: str
    title: str
    milestone: Optional[str]
    summary: Optional[str]
    time_spent: int


@dataclass
class Summary:
    """
    Class for storing summary data.
    """

    summary: str
    time_spent: int
    issues: list[Issue]


class TimelogData:
    """
    Class for encapsulating timelog data and providing methods to summarize it.
    """

    api: gitlab_api.API

    _ignored_ids: list

    def __init__(self, api, data=None):
        """
        Initializes the TimelogData with the provided data.

        Args:
            data (dict): The JSON data object containing the timelogs, as returned by the GitLab GraphQL API.
        """
        self.api = api
        self._ignored_ids = []

        if data is None:
            self.data = {}
        else:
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
        return len(self.data["group"]["timelogs"]["nodes"])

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
            query ($group: ID!, $start_date: Time, $end_date: Time, $username: String, $after: String) {
                group(fullPath: $group) {
                    timelogs (startDate: $start_date, endDate: $end_date, username: $username, after: $after) {
                        nodes {
                            user { name }
                            issue {
                                title
                                iid
                                milestone { title }
                            }
                            spentAt
                            timeSpent
                            summary
                            note { body }
                        }
                        pageInfo {
                            hasNextPage
                            endCursor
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
            "after": None,
        }

        has_next_page = True
        while has_next_page:
            data = self.api.client.execute(query, variable_values=params)
            has_next_page = data["group"]["timelogs"]["pageInfo"]["hasNextPage"]
            params["after"] = data["group"]["timelogs"]["pageInfo"]["endCursor"]
            if self.data == {}:
                self.data = data
                self.data["group"]["timelogs"]["pageInfo"] = None
            else:
                self.data["group"]["timelogs"]["nodes"] += data["group"]["timelogs"][
                    "nodes"
                ]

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

        Returns:
            tuple: (report_lines, total_time)
                report_lines (list of str): List of formatted strings summarizing time per issue.
                total_time (int): Total time spent (in seconds) across all issues (excluding ignored IDs).
        """

        issue_times: dict[str, Issue] = dict()
        total_time: float = 0

        for timelog in self.data["group"]["timelogs"]["nodes"]:
            time_spent = timelog["timeSpent"]
            total_time += time_spent

            if (
                timelog["issue"]
                and timelog["issue"]["iid"]
                and timelog["issue"]["title"]
            ):
                issue_id = timelog["issue"]["iid"]
                if issue_id in self.ignored_ids():
                    continue
                issue_id = f"{issue_id}"
                if issue_id not in issue_times:
                    issue_times[issue_id] = Issue(
                        iid=issue_id,
                        title=timelog["issue"]["title"],
                        milestone=timelog["issue"]["milestone"]["title"]
                        if timelog["issue"]["milestone"]
                        else None,
                        summary=timelog["summary"],
                        time_spent=time_spent,
                    )
                else:
                    issue_times[issue_id].time_spent += time_spent
            else:
                # Ignore these timelogs, because they relate to merge requests
                pass

        report_lines: list[ReportLine] = []
        for iid, issue in issue_times.items():
            time_spent = Time(issue.time_spent)
            percentage = (
                (issue.time_spent / total_time) * 100 if total_time > 0 else 0.0
            )
            report_lines.append(
                ReportLine([iid], time_spent, percentage, issue.summary)
            )

        return report_lines, total_time

    def summarize_by_summary(self):
        """
        Summarizes time logs per summary and returns them in a readable format.

        Returns:
            tuple: (report_lines, total_time)
                report_lines (list of str): List of formatted strings summarizing time per summary.
                total_time (int): Total time spent (in seconds) across all issues (excluding ignored IDs).
        """

        summary_times: dict[str, Summary] = dict()
        total_time: float = 0

        for timelog in self.data["group"]["timelogs"]["nodes"]:
            time_spent = timelog["timeSpent"]
            total_time += time_spent

            if timelog["issue"] and timelog["issue"]["iid"]:
                issue_id = timelog["issue"]["iid"]
                if issue_id in self.ignored_ids():
                    continue

                raw_summary = timelog.get("summary", "") or ""
                summary = normalize_summary(raw_summary)

                if not summary:
                    # Try labels first
                    labels = timelog["issue"].get("labels", [])
                    summary = extract_topic_from_labels(labels)

                # If still no summary, try title-based topic matching
                if not summary and timelog["issue"].get("title"):
                    title = timelog["issue"]["title"]
                    matched_topic = match_topic_from_title(title)
                    summary = matched_topic or normalize_summary(title)

                if summary not in summary_times:
                    summary_times[summary] = Summary(
                        summary=summary,
                        time_spent=time_spent,
                        issues=[
                            Issue(
                                iid=issue_id,
                                title=timelog["issue"]["title"],
                                milestone=timelog["issue"]["milestone"]["title"]
                                if timelog["issue"]["milestone"]
                                else None,
                                summary=timelog["summary"],
                                time_spent=time_spent,
                            )
                        ],
                    )
                else:
                    summary_times[summary].time_spent += time_spent
                    summary_times[summary].issues.append(
                        Issue(
                            iid=issue_id,
                            title=timelog["issue"]["title"],
                            milestone=timelog["issue"]["milestone"]["title"]
                            if timelog["issue"]["milestone"]
                            else None,
                            summary=timelog["summary"],
                            time_spent=time_spent,
                        )
                    )
            else:
                # Ignore these timelogs, because they relate to merge requests
                pass

        report_lines: list[ReportLine] = []
        for summary, data in summary_times.items():
            if summary == "":
                for issue in data.issues:
                    time_spent = Time(issue.time_spent)
                    percentage = (
                        (issue.time_spent / total_time) * 100 if total_time > 0 else 0.0
                    )
                    report_lines.append(
                        ReportLine([issue.iid], time_spent, percentage, summary)
                    )
            else:
                time_spent = Time(data.time_spent)
                percentage = (
                    (data.time_spent / total_time) * 100 if total_time > 0 else 0.0
                )
                report_lines.append(
                    ReportLine(
                        [i.iid for i in data.issues], time_spent, percentage, summary
                    )
                )

        return report_lines, total_time


DEFAULT_TOPICS = {
    "Meetings",
    "Meeting Vorbereitung",
    "Meeting Nachbereitung",
    "Protokolle",
    "Reviews",
    "Recherchen",
    "Organisation",
    "Planung",
    "Diskussionen",
    "Stand-Ups",
    "Sprint Review",
    "Sprint Retro",
    "Verzögerungen",
    "Konsultationen",
    "Kommunikation",
}


def match_topic_from_title(title: str) -> Optional[str]:
    """
    Try to match a known topic from issue title.
    """
    normalized_title = normalize_summary(title).lower()
    for topic in DEFAULT_TOPICS:
        if topic.lower() in normalized_title:
            return topic
    return None


def extract_topic_from_labels(labels: list[str]) -> Optional[str]:
    """
    Extracts a valid standard topic from labels if available.
    """
    for label in labels:
        if normalize_summary(label) in DEFAULT_TOPICS:
            return normalize_summary(label)
    return None


def normalize_summary(text: str) -> str:
    """
    Strips accents, trims, and formats the summary for consistent grouping.

    Args:
        text (str): Raw summary text.

    Returns:
        str: Normalized summary.
    """
    text = text.strip().title()
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    return text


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


class ReportLine:
    """
    Class for encapsulating a single issue's timelog data.
    """

    summary: str
    issue_ids: set[str]
    time_spent: Time
    percentage: float

    def __init__(
        self,
        issue_ids: list[str],
        time_spent: Time,
        percentage: float,
        summary: Optional[str] = None,
    ):
        """
        Initializes the ReportLine with the provided issue ID, time spent, and percentage.

        Args:
            issue_id (str): The ID of the issue.
            time_spent (int): Time spent on the issue in seconds.
            percentage (float): Percentage of total time spent on this issue.
        """
        self.issue_ids = sorted(set(issue_ids))
        self.time_spent = time_spent
        self.percentage = percentage
        self.summary = summary if summary else ""

    def __str__(self):
        """
        Returns a string representation of the ReportLine object.
        """
        output = f"|{self.summary}\n"
        output += "|"
        output += ", ".join(
            [f"link:{{issues-base}}{id}[#{id}]" for id in self.issue_ids]
        )
        output += "\n"
        output += f"|{self.percentage:.2f}%".replace(".", ",")

        return output
