"""me-md Referee."""

from referee.checks import check_pull_request
from referee.merge import merge_pull_request

__all__ = ["check_pull_request", "merge_pull_request"]
