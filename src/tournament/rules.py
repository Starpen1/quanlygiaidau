from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol

from tournament.entities import MatchResult, Player, Team


class ScoringRule(ABC):
    """Quy tắc tính điểm theo từng bộ môn."""

    @abstractmethod
    def calculate_points(self, result: MatchResult) -> tuple[float, float]:
        """Trả về (điểm đội nhà, điểm đội khách)."""


class FootballScoring(ScoringRule):
    """Bóng đá: thắng 3, hòa 1, thua 0."""

    def calculate_points(self, result: MatchResult) -> tuple[float, float]:
        if result.home_score > result.away_score:
            return (3.0, 0.0)
        if result.home_score < result.away_score:
            return (0.0, 3.0)
        return (1.0, 1.0)


class ChessScoring(ScoringRule):
    """Cờ vua: thắng 1, hòa 0.5, thua 0."""

    def calculate_points(self, result: MatchResult) -> tuple[float, float]:
        if result.home_score > result.away_score:
            return (1.0, 0.0)
        if result.home_score < result.away_score:
            return (0.0, 1.0)
        return (0.5, 0.5)


class EsportsScoring(ScoringRule):
    """Esports (series BO3): thắng trắng (chênh lệch >= 2) được 3-0; thắng sát nút được 2-1."""

    def calculate_points(self, result: MatchResult) -> tuple[float, float]:
        diff = result.home_score - result.away_score
        if diff >= 2:
            return (3.0, 0.0)
        if diff == 1:
            return (2.0, 1.0)
        if diff == -1:
            return (1.0, 2.0)
        if diff <= -2:
            return (0.0, 3.0)
        return (1.0, 1.0)


class SalaryCapRule(ABC):
    """Quy tắc quỹ lương và tính phạt vượt trần."""

    def __init__(self, limit: float) -> None:
        if limit < 0:
            raise ValueError("Trần lương không được âm.")
        self.limit = limit

    @abstractmethod
    def calculate_penalty(self, total_salary: float) -> float:
        """Tính tiền phạt nếu total_salary vượt limit."""


class LinearPenaltyRule(SalaryCapRule):
    def __init__(self, limit: float, penalty_rate: float) -> None:
        super().__init__(limit)
        if penalty_rate < 0:
            raise ValueError("Hệ số phạt không được âm.")
        self.penalty_rate = penalty_rate

    def calculate_penalty(self, total_salary: float) -> float:
        excess = total_salary - self.limit
        return excess * self.penalty_rate if excess > 0 else 0.0


class HomegrownPolicy(Protocol):
    """Protocol kiểm tra cầu thủ cây nhà lá vườn (Homegrown)."""

    def is_homegrown(self, player: Player) -> bool: ...

    def validate_roster(self, team: Team) -> bool: ...


class StandardHomegrownRule:
    def __init__(
        self,
        host_country: str,
        min_years_required: int,
        min_homegrown_count: int,
    ) -> None:
        self.host_country = host_country
        self.min_years_required = min_years_required
        self.min_homegrown_count = min_homegrown_count

    def is_homegrown(self, player: Player) -> bool:
        return (
            player.nationality == self.host_country
            or player.years_in_league >= self.min_years_required
        )

    def validate_roster(self, team: Team) -> bool:
        # Lọc đúng đối tượng Player (bỏ qua Coach), không rẽ nhánh đa hình if/elif
        count = sum(1 for m in team.members if isinstance(m, Player) and self.is_homegrown(m))
        return count >= self.min_homegrown_count
