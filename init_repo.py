"""Performs initial repo setup."""

from __future__ import annotations

from pathlib import Path
from subprocess import run


def param_from_git(key: str) -> str | None:
    """Query a value from git cofig by key.

    Args:
        key: Key of git config parameter.

    Returns:
        Value of git config parameter. Returns None in case of a non-zero return code.
    """
    process = run(
        ["git", "config", "--global", key],  # noqa: S607
        check=False,
        capture_output=True,
    )

    if process.returncode == 0:
        return process.stdout.decode("utf8", errors="strict").strip()

    return None


def update_placeholders(string: str, project_info: dict[str, str]) -> str:
    """Replaces all instances of `{key}` with `value` in `string`, for each key-value pair in `project_info`.

    Args:
        string: A string of any length.
        project_info: A dictionary where keys are the wildcard to be replaced
            and value is what it is to be replaced with.

    Returns:
        The input string with all wildcards replaced.

    """  # noqa: E501
    for placeholder, value in project_info.items():
        string = string.replace(f"{{{placeholder}}}", value)

    return string


def update_file(filepath: Path | str, project_info: dict[str, str]) -> None:
    """Updates file in place using key-value pairs in project_info.

    Args:
        filepath: Path to file to update.
        project_info: A dictionary where keys are the wildcard to be replaced
        and value is what it is to be replaced with.
    """
    filepath_ = Path(filepath)

    with filepath_.open("r", encoding="utf-8") as file:
        filedata = file.read()

    filedata = update_placeholders(filedata, project_info)

    with filepath_.open("w", encoding="utf-8") as file:
        file.write(filedata)


def init_repo(
    project_name: str | None = None,
    package_name: str | None = None,
    user_name: str | None = None,
    user_email: str | None = None,
) -> None:
    """Prepares template repo by updating wildcards.

    Args:
        project_name: Desired project name. Defaults to directory title.
        package_name: Desired package name. Defaults to project name.
        user_name: User name. Defaults to global git user.name value.
        user_email: User email address.
            Defaults to global git user.email value.

    """
    # Set defaults
    project_name_ = project_name or Path.cwd().name.lower()
    project_info = {
        "project_name": project_name_,
        "package_name": package_name or project_name_.replace("-", "_"),
        "user_name": user_name or param_from_git("user.name") or "First Last",
        "user_email": user_email or param_from_git("user.email") or "name@email.com",
    }

    # Get current path
    path = Path()

    # Loop through files and update contents
    for child in path.rglob("*"):
        if any(part.startswith(".") for part in child.parts):
            continue
        if child.is_file() and child.suffix != ".py":
            update_file(child, project_info)

    # Loop through dirs and files and update path
    for child in sorted(path.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if any(part.startswith(".") for part in child.parts):
            continue

        target_name = update_placeholders(child.name, project_info)
        if target_name != child.name:
            child.rename(child.with_name(target_name))

    # Self-destruct
    Path(__file__).unlink()


def main() -> None:
    """Runs prep_repo and self-destructs."""
    init_repo()


if __name__ == "__main__":
    main()
