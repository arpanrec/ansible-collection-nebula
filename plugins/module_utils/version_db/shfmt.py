#!/usr/bin/python3
"""
This module provides the Shfmt class, which extends the AppDetails class to fetch
shfmt releases.

Classes:
    Shfmt: A class to fetch and manage shfmt application details.

Shfmt class:
    Attributes:
        __github_repo (str): The GitHub repository for shfmt.
        __github_release_tag_prefix (str): The prefix of the shfmt release tags.
        __shfmt_architecture_map (dict): A mapping of architecture names to shfmt architecture names.

    Methods:
        fetch_details(): Fetches the shfmt version details from GitHub or uses the provided version tag.

"""

from __future__ import annotations

from ansible.utils.display import Display  # type: ignore

from .grs import github_release_tag_search

# pylint: disable=E0401,E0611
from .models import AppDetails  # type: ignore

display = Display()


class Shfmt(AppDetails):
    """
    shfmt app details.
    """

    __github_repo: str = "mvdan/sh"

    __github_release_tag_prefix: str = "v"

    __shfmt_architecture_map: dict[str, str] = {
        "amd64": "amd64",
        "x86_64": "amd64",
        "aarch64": "arm64",
    }

    def fetch_details(self) -> None:
        _github_release_tag = self._kwargs.get("shfmt_rv_version", None)
        if not _github_release_tag or _github_release_tag == self._FETCH_LATEST_KEY:
            display.vvv("AppDetails shfmt: Fetching shfmt version details from GitHub.")
            # pylint: disable=R0801
            _github_release_tag = github_release_tag_search(
                github_release_tag_search_repo=self.__github_repo,
                github_release_tag_search_api_url=self._kwargs.get("github_release_tag_search_api_url"),
                github_release_tag_search_token=self._kwargs.get("github_release_tag_search_token"),
                github_release_tag_search_prefix=self.__github_release_tag_prefix,
                github_release_tag_search_contains=self._kwargs.get("github_release_tag_search_contains"),
                github_release_tag_search_max_pages=int(self._kwargs.get("github_release_tag_search_max_pages", 100)),
                github_release_tag_search_timeout=self._kwargs.get("github_release_tag_search_timeout", 10),
            )[len(self.__github_release_tag_prefix) :]
        else:
            display.vvv(f"AppDetails shfmt: Using provided shfmt version tag: {_github_release_tag}")

        # pylint: disable=attribute-defined-outside-init
        self._download_link = (
            f"https://github.com/mvdan/sh/releases/download/"
            f"{self.__github_release_tag_prefix}{_github_release_tag}/"
            f"shfmt_{self.__github_release_tag_prefix}{_github_release_tag}_linux_"
            f"{self._get_ansible_architecture(self.__shfmt_architecture_map)}"
        )

        self._version = _github_release_tag
