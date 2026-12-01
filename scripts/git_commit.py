"""
Git commit manager for the Daily AI Review project.
"""

import subprocess

from .config import TARGET_BRANCH
from .gemini_client import GeminiClient


class GitCommitManager:
    """
    Handles Git commit and push operations.
    """

    def __init__(self, model: str | None = None):
        self.client = GeminiClient(model=model) if model else GeminiClient()

    def has_changes(self) -> bool:
        """
        Return True if the repository contains changes.
        """

        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                check=True,
            )

            return bool(result.stdout.strip())
        except Exception as e:
            print(f"Warning: Failed to check git changes ({e}). Assuming no changes.")
            return False

    def changed_files(self) -> list[str]:
        """
        Return staged, unstaged, and untracked files.
        """

        try:
            result = subprocess.run(
                ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"],
                capture_output=True,
                text=True,
                check=True,
            )

            entries = result.stdout.split("\0")
            files = []
            index = 0
            while index < len(entries):
                entry = entries[index]
                if len(entry) >= 4:
                    status = entry[:2]
                    path = entry[3:]
                    if path:
                        files.append(path)
                    if "R" in status or "C" in status:
                        index += 1
                        if index < len(entries) and entries[index]:
                            files.append(entries[index])
                index += 1
            return list(dict.fromkeys(files))
        except Exception as e:
            print(f"Warning: Failed to get git changed files ({e}). Returning empty list.")
            return []

    def commit(self, intended_files: list[str] | None = None) -> bool:
        """
        Create an AI-generated Git commit.
        """

        try:
            if not self.has_changes():
                print("No changes detected.")
                return False

            files = list(dict.fromkeys(
                intended_files if intended_files is not None else self.changed_files()
            ))

            if not files:
                print("No tracked files changed.")
                return False

            title, body = self.client.generate_commit_message(files)

            subprocess.run(
                ["git", "add", "--", *files],
                check=True,
            )

            subprocess.run(
                [
                    "git",
                    "commit",
                    "-m",
                    title,
                    "-m",
                    body,
                ],
                check=True,
            )

            print()
            print("=" * 60)
            print("Commit created successfully.")
            print("=" * 60)
            print()

            return True

        except Exception as e:
            print()
            print("=" * 60)
            print(f"Failed to create commit: {e}")
            print("=" * 60)
            print()

            return False

    def push(
        self,
        branch: str | None = None,
    ) -> bool:
        """
        Push commits to GitHub.
        """

        if branch is None:
            branch = TARGET_BRANCH

        try:
            subprocess.run(
                [
                    "git",
                    "push",
                    "origin",
                    branch,
                ],
                check=True,
            )

            print()
            print("=" * 60)
            print(f"Pushed successfully to {branch}.")
            print("=" * 60)
            print()

            return True

        except Exception as e:
            print()
            print("=" * 60)
            print(f"Failed to push changes: {e}")
            print("=" * 60)
            print()

            return False
