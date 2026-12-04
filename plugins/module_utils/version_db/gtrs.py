#!/usr/bin/python3
"""
Module to search Gitea repository releases for the latest matching release tag.
"""

from __future__ import annotations

import os

import httpx
from ansible.utils.display import Display  # type: ignore

from .grs import has_pre_release_suffix

display = Display()


# pylint: disable=R0912,R0913,R0914
def gitea_release_tag_search(
    *,
    gitea_release_tag_search_repo: str,
    gitea_release_tag_search_api_url: str | None = None,
    gitea_release_tag_search_token: str | None = None,
    gitea_release_tag_search_prefix: str | None = None,
    gitea_release_tag_search_max_pages: int | None = 100,
    gitea_release_tag_search_timeout: int | None = 10,
) -> str:
    """
    Search for the latest release in a Gitea repository.

    Releases flagged as draft or pre-release, and tags with a semver pre-release suffix, are skipped.

    Args:
        gitea_release_tag_search_repo (str): The Gitea repository to search, as "owner/name".
        gitea_release_tag_search_api_url (str): The Gitea API URL. Optional. Default is "https://gitea.com/api/v1".
        gitea_release_tag_search_token (str):
            The Gitea token to authenticate with. Optional.
            Default is the `GITEA_TOKEN` environment variable.
        gitea_release_tag_search_prefix (str): The prefix of the tag to search for. Optional.
        gitea_release_tag_search_max_pages (int): The maximum number of pages to search. Optional. Default is 100.
        gitea_release_tag_search_timeout (int): The timeout in seconds. Optional. Default is 10.

    Raises:
        ValueError:
            If no matching tag is found.
            If no releases are found for the repository.

    Returns:
        str: The latest tag in the Gitea repository.
    """
    display.vvv(f"gitea_release_tag_search: Searching for latest release in {gitea_release_tag_search_repo}")
    if not gitea_release_tag_search_token:
        gitea_release_tag_search_token = os.getenv("GITEA_TOKEN", None)
        if gitea_release_tag_search_token:
            display.vvv("gitea_release_tag_search: Gitea token fetched from environment")

    if not gitea_release_tag_search_api_url:
        gitea_release_tag_search_api_url = "https://gitea.com/api/v1"

    display.vvv(f"gitea_release_tag_search: Gitea API URL: {gitea_release_tag_search_api_url}")

    if not gitea_release_tag_search_max_pages or gitea_release_tag_search_max_pages < 1:
        gitea_release_tag_search_max_pages = 100

    if not gitea_release_tag_search_timeout or gitea_release_tag_search_timeout < 1:
        gitea_release_tag_search_timeout = 10

    tag_version: str | None = None
    url: str = f"{gitea_release_tag_search_api_url}/repos/{gitea_release_tag_search_repo}/releases"
    headers: dict[str, str] = {"Accept": "application/json"}

    if gitea_release_tag_search_token:
        headers["Authorization"] = f"token {gitea_release_tag_search_token}"

    params: dict[str, str | int] = {
        "limit": 50,
    }
    page_num: int = 0

    while page_num < gitea_release_tag_search_max_pages:
        page_num += 1
        params["page"] = page_num

        response = httpx.get(url, headers=headers, params=params, timeout=gitea_release_tag_search_timeout)
        response.raise_for_status()
        response_data = response.json()
        if len(response_data) == 0:
            if page_num == 1:
                raise ValueError(f"No releases found for {gitea_release_tag_search_repo}")
            display.vvv("gitea_release_tag_search: Reached the last page of releases, stopping search.")
            break
        for release in response_data:
            if bool(release.get("prerelease", False)) or bool(release.get("draft", False)):
                continue

            tag_name = release.get("tag_name")

            if not tag_name:
                continue

            if has_pre_release_suffix(tag_name):
                display.vvv(f"gitea_release_tag_search: Skipping pre-release tag: {tag_name}")
                continue

            if gitea_release_tag_search_prefix and not tag_name.startswith(gitea_release_tag_search_prefix):
                continue

            tag_version = tag_name
            break

        if tag_version:
            break

    if not tag_version:
        raise ValueError(f"gitea_release_tag_search: No matching tag found for {gitea_release_tag_search_repo}")

    display.vvv(f"gitea_release_tag_search: Latest tag found: {tag_version}")
    return tag_version
