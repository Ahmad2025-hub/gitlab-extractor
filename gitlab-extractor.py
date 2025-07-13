from config import parse_cli_args, get_access_token, ConfigError
from gitlab_api import API
from timelog import TimelogData
from merge_request import MergeRequestData
import sys


def main():
    args = parse_cli_args(sys.argv[1:])

    try:
        access_token = get_access_token(args)
        api = API(access_token=access_token)

        if args.overview:
            usernames = []
            if args.user_list:
                with open(args.user_list, "r") as f:
                    usernames = [line.strip() for line in f if line.strip()]
            elif args.username:
                usernames = [args.username] if args.username else []

            sprint_starts = ["2025-04-26", "2025-05-24", "2025-06-21"]
            sprint_ends = ["2025-05-25", "2025-06-20", "2025-07-18"]

            print(
                "Name," + ",".join(f"Sprint{i + 1}" for i in range(len(sprint_starts)))
            )

            for username in usernames:
                sprint_times = []
                report_lines = []
                total_time = 0
                for i in range(len(sprint_starts)):
                    timelogs = TimelogData(
                        api
                    )  # Create a new TimelogData object for each user
                    timelogs.query(
                        group=args.group,
                        start_date=sprint_starts[i],
                        end_date=sprint_ends[i],
                        username=username,
                    )

                    timelogs.ignored_ids(["150"])  # Example of an issue ID to ignore

                    if args.group_by in ["issue", "issues", "Issue", "Issues"]:
                        report_lines, total_time = timelogs.summarize_by_issue()
                    elif args.group_by in ["summary", "Summary"]:
                        report_lines, total_time = timelogs.summarize_by_summary()

                    sprint_times.append(total_time)

                print(
                    f"{username}, {','.join(str(sprint_time) for sprint_time in sprint_times)}"
                )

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
