from config import parse_cli_args, get_access_token, ConfigError
from gitlab_api import API
from timelog import TimelogData
from merge_request import MergeRequestData
import sys
import os
import csv

# Ensure that stdout uses UTF-8 encoding (needed for proper display of Unicode characters like ä, ö, ü)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main():
    args = parse_cli_args(sys.argv[1:])

    try:
        access_token = get_access_token(args)
        api = API(access_token=access_token)

        if args.overview:
                usernames = []
                if args.user_list:
                    if not os.path.exists(args.user_list):
                        print(f"Error: User list '{args.user_list}' does not exist.")
                        return
                    with open(args.user_list, "r", encoding="utf-8") as f:
                        usernames = [line.strip() for line in f if line.strip()]
                elif args.username:
                    usernames = [args.username]
                else:
                    print("Please provide --username or --user-list.")
                    return

                sprint_starts = ["2025-04-26", "2025-05-24", "2025-06-21"]
                sprint_ends = ["2025-05-25", "2025-06-20", "2025-07-18"]

                with open("Overview.csv", mode="w", newline="", encoding="utf-8") as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(["Name", "Sprint1", "Sprint2", "Sprint3"])

                    for username in usernames:
                        sprint_times = []
                        for i in range(len(sprint_starts)):
                            timelogs = TimelogData(api)
                            timelogs.query(
                                group=args.group,
                                start_date=sprint_starts[i],
                                end_date=sprint_ends[i],
                                username=username,
                            )

                            timelogs.ignored_ids(["150"]) # Example of an issue ID to ignore

                            try:
                                if args.group_by in ["issue", "issues", "Issue", "Issues"]:
                                    _, total_time = timelogs.summarize_by_issue()
                                elif args.group_by in ["summary", "Summary"]:
                                    _, total_time = timelogs.summarize_by_summary()
                                else:
                                    total_time = 0
                            except Exception as e:
                                print(f"Error for user {username} in Sprint {i+1}: {e}")
                                total_time = 0

                            sprint_times.append(total_time)

                        print(f"User: {username}, Time (seconds): {sprint_times}")
                        writer.writerow([username] + sprint_times)

                print("File 'Overview.csv' written successfully.")
                return

        if args.api_type in ["timelog", "timelogs"]:
            timelogs = TimelogData(api)

            timelogs.query(
                group=args.group,
                start_date=args.start_date,
                end_date=args.end_date,
                username=args.username,
            )

            timelogs.ignored_ids(["150"])  # Example of an issue ID to ignore

            if args.group_by in ["issue", "issues", "Issue", "Issues"]:
                report_lines, total_time = timelogs.summarize_by_issue()
            elif args.group_by in ["summary", "Summary"]:
                report_lines, total_time = timelogs.summarize_by_summary()

            hours = total_time // 3600
            minutes = (total_time - (3600 * hours)) // 60
            # remaining seconds are ignored

            print(f"Erfasster Zeitaufwand: {hours}h {minutes}m\n")

            print('[cols="3*"]')
            print("|===")
            print("|Thema |Issues |Prozentangabe\n")

            print("\n\n".join(str(line) for line in report_lines))

            print("|===")

        elif args.api_type in ["merge_request", "merge_requests", "mr"]:
            merge_requests = MergeRequestData(api)
            merge_requests.query(
                group=args.group,
                state="opened",
                author_username=args.username,
                draft=args.draft,
            )
            reviewers_count = merge_requests.reviewers_count()
            for iid, (count, reviewers) in reviewers_count.items():
                print(f"Merge Request {iid} has {count} reviewers:")
                for r in reviewers:
                    print(f"  - {r}")
        else:
            if args.api_type is None:
                print(
                    "No API type specified. Provide one as first positional argument."
                )
            else:
                print(f"Unknown API type: {args.api_type}")
            sys.exit(1)

    except ConfigError as conf_err:
        print(conf_err)

    except Exception as inst:
        raise inst


if __name__ == "__main__":
    main()
