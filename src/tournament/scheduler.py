from __future__ import annotations

from datetime import datetime
from typing import Protocol

from tournament.entities import MatchResult, Team


class Match:
    """Một trận đấu giữa 2 đội (hoặc trận bye khi away_team is None)."""

    def __init__(
        self,
        match_id: str,
        round_number: int,
        home_team: Team,
        away_team: Team | None = None,
        scheduled_at: datetime | None = None,
        require_winner: bool = False,
    ) -> None:
        if not match_id.strip():
            raise ValueError("Mã trận không được để trống.")
        if round_number < 1:
            raise ValueError("Số vòng đấu (round_number) phải lớn hơn hoặc bằng 1.")
        if away_team is not None and home_team == away_team:
            raise ValueError("Một đội không thể tự đấu với chính mình.")
        self.match_id = match_id.strip()
        self.round_number = round_number
        self.home_team = home_team
        self.away_team = away_team
        self.scheduled_at = scheduled_at
        self.require_winner = require_winner
        self._result: MatchResult | None = None

    @property
    def is_bye(self) -> bool:
        return self.away_team is None

    @property
    def result(self) -> MatchResult | None:
        return self._result

    def record_result(self, result: MatchResult) -> None:
        if self.is_bye:
            raise ValueError("Không thể ghi kết quả cho trận bye.")
        if self._result is not None:
            raise ValueError("Trận đấu đã có kết quả, không thể ghi đè.")

        assert self.away_team is not None
        valid_ids = {self.home_team.team_id, self.away_team.team_id}

        if result.winner_id is not None and result.winner_id not in valid_ids:
            raise ValueError(f"winner_id '{result.winner_id}' không thuộc hai đội trong trận.")

        if result.home_score > result.away_score:
            if result.winner_id is not None and result.winner_id != self.home_team.team_id:
                raise ValueError("winner_id mâu thuẫn với tỷ số (đội nhà thắng).")
        elif result.away_score > result.home_score:
            if result.winner_id is not None and result.winner_id != self.away_team.team_id:
                raise ValueError("winner_id mâu thuẫn với tỷ số (đội khách thắng).")
        elif self.require_winner and result.winner_id is None:
            raise ValueError("Trận đấu yêu cầu phân định thắng thua bắt buộc phải có winner_id.")

        self._result = result

    def __str__(self) -> str:
        if self.is_bye:
            return f"R{self.round_number} [{self.match_id}]: {self.home_team.name} (BYE)"
        assert self.away_team is not None
        return (
            f"R{self.round_number} [{self.match_id}]: "
            f"{self.home_team.name} vs {self.away_team.name}"
        )


class MatchScheduler(Protocol):
    """Protocol sinh lịch thi đấu theo từng vòng."""

    def generate_round(
        self,
        teams: list[Team],
        round_number: int,
        past_matches: list[Match] | None = None,
    ) -> list[Match]: ...


class RoundRobinScheduler:
    """Xếp lịch vòng tròn theo thuật toán Circle Method (Round-robin tournament).

    Tham khảo: Arunachalam Y, "Tournament Scheduling", NRICH (University of Cambridge)
    https://nrich.maths.org/articles/tournament-scheduling
    """

    def generate_round(
        self,
        teams: list[Team],
        round_number: int,
        past_matches: list[Match] | None = None,
    ) -> list[Match]:
        if len(teams) < 2:
            raise ValueError("Cần ít nhất 2 đội để xếp lịch vòng tròn.")
        if len(set(teams)) != len(teams):
            raise ValueError("Danh sách đội không được chứa đội trùng lặp.")

        rotation: list[Team | None] = list(teams)
        if len(rotation) % 2 == 1:
            rotation.append(None)

        n = len(rotation)
        total_rounds = n - 1
        if not (1 <= round_number <= total_rounds):
            raise ValueError(f"round_number phải nằm trong khoảng 1..{total_rounds}.")

        shift = round_number - 1
        if shift > 0:
            fixed = rotation[0]
            rest = rotation[1:]
            rest = rest[-shift:] + rest[:-shift]
            rotation = [fixed, *rest]

        matches: list[Match] = []
        for i in range(n // 2):
            home = rotation[i]
            away = rotation[n - 1 - i]

            if i == 0 and round_number % 2 == 0:
                home, away = away, home

            match_id = f"R{round_number}-M{i + 1}"
            if home is None and away is not None:
                matches.append(Match(match_id, round_number, away, None))
            elif home is not None:
                matches.append(Match(match_id, round_number, home, away))

        return matches
