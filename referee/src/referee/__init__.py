"""me-md Referee."""

from referee.checks import check_pull_request
from referee.main_branch import check_main
from referee.merge import merge_pull_request

__all__ = ["check_main", "check_pull_request", "merge_pull_request"]
