from gql import gql, Client
from gql.transport.aiohttp import AIOHTTPTransport
import collections
import json
import sys
import os
import argparse

def summarize_timelogs_by_issue(data, ignored_ids=[]):
    """
    Summiert die Zeiteinträge pro Issue auf und gibt sie in einem lesbaren Format aus.

    Args:
        data (dict): Das JSON-Datenobjekt mit den Zeiteinträgen.

    Returns:
        tuple: Ein Tuple, das eine Liste von formatierten Issue-Zeiten und die Gesamtzeit enthält.
    """
    issue_times = collections.defaultdict(int)
    total_time_seconds = 0

    for timelog in data['group']['timelogs']['nodes']:
        time_spent = timelog['timeSpent']
        total_time_seconds += time_spent

        if timelog['issue'] and timelog['issue']['iid'] and timelog['issue']['title']:
            issue_id = timelog['issue']['iid']
            if issue_id in ignored_ids:
                continue
            issue_id = f"{issue_id}"
            issue_times[issue_id] += time_spent
        else:
            # Ignore these timelogs, because they relate to merge requests
            pass


    formatted_issue_times = []
    total_time = sum(issue_times.values())
    for issue_id, seconds in issue_times.items():
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60

        time_str = [f"link:{{issues_base}}{issue_id}[#{issue_id}] |"]
        if hours > 0:
            time_str.append(f" {hours}h")
        if minutes > 0:
            time_str.append(f" {minutes}m")
        if remaining_seconds > 0:
            time_str.append(f" {remaining_seconds}s")

        time_str.append(f"| {(seconds / total_time) * 100}%")

        # If time_str is empty (e.g., 0 seconds), ensure a representation like '0s'
        if not time_str:
            time_str = "0s"

        formatted_issue_times.append(''.join(time_str))

    return formatted_issue_times, total_time

def parse_cli_args(args) -> argparse.Namespace:
    p = argparse.ArgumentParser(description='Tool for extracting timelogs from the GitLab GraphQL API.')
    p.add_argument('-k', '--access-token', action='store', help="Access token for GitLab.")
    p.add_argument('-u', '--username', action='store', help="Only query for timelogs for this user.")
    p.add_argument('-ds', '--start-date', action='store', help="Only query for timelogs issued after specified date.")
    p.add_argument('-de', '--end-date', action='store', help="Only query for timelogs issued before specified date.")
    p.add_argument('-g', '--group', action='store', required=True, help="Only query for timelogs related to this group (full path).")
    return p.parse_args(args)

def get_access_token(args: argparse.Namespace) -> str:
    if args.access_token:
        return args.access_token
    elif os.environ.get('GITLAB_EXTRACTOR_TOKEN'):
        return os.environ['GITLAB_EXTRACTOR_TOKEN']
    else:
        raise Exception('No personal access token was provided. To query the GitLab GraphQL API this is required!')

def main():
    args = parse_cli_args(sys.argv[1:])

    try:
        access_token = get_access_token(args)

        transport = AIOHTTPTransport(
            url="https://gitlab.dit.htwk-leipzig.de/api/graphql",
            headers={'Authorization': f"Bearer {access_token}" },
            ssl=False
        )

        client = Client(transport=transport, fetch_schema_from_transport=True)

        query = gql(
            """
            query ($group: ID!, $start_date: Time, $end_date: Time, $username: String) {
            group(fullPath: $group) {
                timelogs (startDate: $start_date, endDate: $end_date, username: $username) {
                nodes {
                    user {
                    name
                    }
                    issue {
                    title
                    iid
                    milestone {
                        title
                    }
                    }
                    spentAt
                    timeSpent
                    note {
                    body
                    }
                }
                }
            }
            }
            """
        )

        params = {
            "group": args.group,
            "start_date": args.start_date,
            "end_date": args.end_date,
            "username": args.username,
        }

        result = client.execute(query, variable_values=params)
        print(json.dumps(result, indent=2))
        issues, total_time = summarize_timelogs_by_issue(result, ignored_ids=["150"])
        for i in issues:
            print(i)

        hours = total_time // 3600
        minutes = ( total_time - (3600 * hours) ) // 60
        # remaining seconds are ignored
        print(f"Erfasster Zeitaufwand: {hours}h {minutes}m")
    except Exception as inst:
        print(inst)




if __name__ == "__main__":
    main()
