"""
config.py
Module for retrieving configuration options for the GitLab timelog extractor.
Handles CLI arguments and environment variables.
"""

import argparse
import os


def parse_cli_args(args) -> argparse.Namespace:
    """
    Parses command-line arguments for the GitLab timelog extractor tool.

    Args:
        args (list): List of command-line arguments (typically sys.argv[1:]).

    Returns:
        argparse.Namespace: Parsed arguments with attributes for each CLI option.
    """
    p = argparse.ArgumentParser(
        description="Tool for extracting timelogs from the GitLab GraphQL API."
    )
    p.add_argument(
        "api_type",
        metavar="T",
        nargs="?",
        action="store",
        help="GitLab GraphQL type to query, e.g., 'timelog', 'merge_request'.",
    )
    p.add_argument(
        "-k", "--access-token", action="store", help="Access token for GitLab."
    )
    p.add_argument(
        "-u",
        "--username",
        action="store",
        help="Only query for timelogs for this user.",
    )
    p.add_argument(
        "-ds",
        "--start-date",
        action="store",
        help="Only query for timelogs issued after specified date.",
    )
    p.add_argument(
        "-de",
        "--end-date",
        action="store",
        help="Only query for timelogs issued before specified date.",
    )
    p.add_argument(
        "-d",
        "--draft",
        action="store",
        help="Only query for merge requests that are draft.",
    )
    p.add_argument(
        "-g",
        "--group",
        action="store",
        required=True,
        help="Only query for timelogs related to this group (full path).",
    )
    p.add_argument(
        "-b",
        "--group-by",
        action="store",
        help="Controls how the timelogs are grouped. Possible values: 'issue', 'summary'. Default is 'issue'.",
        default="issue",
    )
    p.add_argument(
        "--user-list",
        type=str,
        help="Pfad zu einer Datei mit GitLab-Usernamen (jeweils eine Zeile).",
    )
    p.add_argument(
        "--overview",
        action="store_true",
        help="Print an overview of the timelogs instead of detailed report.",
    )
    p.add_argument(
        "--role",
        action="store",
        help="Role of the team member (used for sprint report export).",
    )
    p.add_argument(
        "--output",
        action="store",
        help="Path to the output .adoc file (for sprint report export).",
    )
    return p.parse_args(args)


def get_access_token(args: argparse.Namespace) -> str:
    """
    Retrieves the GitLab access token from CLI arguments or environment variable.

    Args:
        args (argparse.Namespace): Parsed command-line arguments.

    Returns:
        str: The GitLab personal access token.

    Raises:
        Exception: If no access token is provided via CLI or environment variable.
    """
    if args.access_token:
        return args.access_token
    elif os.environ.get("GITLAB_EXTRACTOR_TOKEN"):
        return os.environ["GITLAB_EXTRACTOR_TOKEN"]
    else:
        raise ConfigError(
            "No personal access token was provided. To query the GitLab GraphQL API this is required!"
        )


class ConfigError(Exception):
    """
    Custom exception for configuration errors in the GitLab extractor.
    """

    def __init__(self, message):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return f"ConfigError: {self.message}"
