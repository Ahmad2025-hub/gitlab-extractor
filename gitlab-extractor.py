from config import parse_cli_args, get_access_token
from gitlab_api import API
from timelog import TimelogData
import sys


def main():
    args = parse_cli_args(sys.argv[1:])

    try:
        access_token = get_access_token(args)
        api = API(access_token=access_token)
        timelogs = TimelogData(api) 

        timelogs.query(
            group=args.group,
            start_date=args.start_date,
            end_date=args.end_date,
            username=args.username
        )

        timelogs.ignored_ids(["150"])  # Example of an issue ID to ignore
        issues, total_time = timelogs.summarize_by_issue()

        hours = total_time // 3600
        minutes = ( total_time - (3600 * hours) ) // 60
        # remaining seconds are ignored
        print(f"Erfasster Zeitaufwand: {hours}h {minutes}m")
    except Exception as inst:
        print(inst)


if __name__ == "__main__":
    main()
