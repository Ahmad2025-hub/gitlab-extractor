# GitLab Extractor

A command-line tool for querying the [GitLab GraphQL API](https://docs.gitlab.com/ee/api/graphql/). Currently focused on extracting [timelogs](https://docs.gitlab.com/ee/api/timelogs.html) from [groups](https://docs.gitlab.com/ee/user/group/).

## 🚀 Features

  * **Timelog Extraction:** Extract [timelogs](https://docs.gitlab.com/ee/api/timelogs.html) for a specified [GitLab group](https://docs.gitlab.com/ee/user/group/).
  * **Filtering:** Filter timelogs by:
      * **Username:** Extract timelogs only for a specific user.
      * **Date Range:** Specify a start and end date to narrow down timelogs.

-----

## 📦 Installation

This project uses `uv` for dependency management, which is a fast Python package installer and resolver.

1.  **Install `uv` (if you haven't already):**

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

    Or, if you prefer `pip`:

    ```bash
    pip install uv
    ```

2.  **Clone the repository:**

    ```bash
    git clone https://gitlab.dit.htwk-leipzig.de/mose.schmiedel/gitlab-extractor.git
    cd gitlab-extractor
    ```

-----

## 🛠️ Usage

To use the `gitlab-extractor`, you'll need a **GitLab Personal Access Token** with the `read_api` scope. You can generate one by following the official [GitLab documentation on creating Personal Access Tokens](https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html).

You can provide the access token in two ways:

### Providing the Access Token

1.  **Environment Variable (Recommended):**
    Set your GitLab token as an environment variable to avoid exposing it directly in your command history.

      * `GITLAB_EXTRACTOR_TOKEN`: Your GitLab Personal Access Token.

    ```bash
    export GITLAB_EXTRACTOR_TOKEN="your_personal_access_token"
    ```

    (It's often best to add this to your shell's profile file, e.g., `~/.bashrc` or `~/.zshrc`, to make it persistent.)

2.  **Command-Line Argument:**
    Provide the token directly as an argument. Be aware that this might expose your token in your shell history.

      * `--access-token <YOUR_ACCESS_TOKEN>`

### Basic Usage

Run the tool with the required arguments using `uv run`.

```bash
uv run gitlab-extractor.py --group "group_name"
```

Replace `"group_name"` with the *name* of the [GitLab group](https://docs.gitlab.com/ee/user/group/) you want to extract timelogs from. You can find your group's name in the GitLab UI (e.g., in the URL or heading of your group page).

### Filtering Timelogs

You can filter timelogs using the following options:

  * `--group <GROUPNAME>`: Filter timelogs by a specific [group](https://docs.gitlab.com/ee/user/group/).
  * `--username <USERNAME>`: Filter timelogs by a specific username.
  * `--start-date <YYYY-MM-DD>`: Specify the start date for timelog extraction.
  * `--end-date <YYYY-MM-DD>`: Specify the end date for timelog extraction.

**Example:** Extract timelogs for user "johndoe" from the group named "My Project Group" between January 1st, 2023, and March 31st, 2023.

Using an environment variable for the token:

```bash
# Ensure GITLAB_EXTRACTOR_TOKEN is set
uv run gitlab-extractor.py \
    --group "group_name" \
    --username "username" \
    --start-date 2023-01-01 \
    --end-date 2023-03-31 \
    timelogs
```

Using the `--access-token` argument:

```bash
uv run gitlab-extractor.py \
    --group "group_name" \
    --username "username" \
    --start-date 2023-01-01 \
    --end-date 2023-03-31 \
    --access-token "your_personal_access_token" \
    timelogs
```

Replace `your_personal_access_token` and `"group_name"` with your actual token and group name.

-----

## 🤝 Contributing

Contributions are welcome\! If you find a bug, have a feature request, or want to improve the code, please feel free to open an issue or submit a merge request on the GitLab repository.

-----

## 📄 License

This project is licensed under the terms of the **[LICENSE](./LICENSE)** file.

-----
