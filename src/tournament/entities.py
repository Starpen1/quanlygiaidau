from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


class JsonMixin:
    """Mixin chuyển đổi đối tượng sang dict để lưu JSON."""

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in self.__dict__.items():
            clean_key = key.lstrip("_")
            if isinstance(value, JsonMixin):
                result[clean_key] = value.to_dict()
            elif isinstance(value, list):
                result[clean_key] = [
                    item.to_dict() if isinstance(item, JsonMixin) else item for item in value
                ]
            else:
                result[clean_key] = value
        return result


class Person(ABC):
    """Lớp cơ sở trừu tượng cho mọi cá nhân tham gia giải đấu."""

    def __init__(self, person_id: str, name: str, nationality: str) -> None:
        if not person_id.strip():
            raise ValueError("Mã cá nhân không được để trống.")
        if not name.strip():
            raise ValueError("Tên cá nhân không được để trống.")
        if not nationality.strip():
            raise ValueError("Quốc tịch không được để trống.")
        self._person_id = person_id.strip()
        self._name = name.strip()
        self.nationality = nationality.strip()

    @property
    def person_id(self) -> str:
        return self._person_id

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def get_role(self) -> str:
        """Trả về vai trò của cá nhân."""

    def __str__(self) -> str:
        return f"{self._name} ({self.get_role()} - {self.nationality})"


class Member(Person, JsonMixin, ABC):
    """Lớp trừu tượng đại diện thành viên thuộc biên chế đội (Player hoặc Coach)."""

    def __init__(
        self,
        person_id: str,
        name: str,
        nationality: str,
        salary: float,
        years_in_league: int = 0,
    ) -> None:
        super().__init__(person_id, name, nationality)
        self._salary = 0.0
        self.salary = salary
        if years_in_league < 0:
            raise ValueError("Số năm thi đấu tại giải không được âm.")
        self.years_in_league = years_in_league

    @property
    def member_type(self) -> str:
        return self.__class__.__name__.lower()

    @property
    def salary(self) -> float:
        return self._salary

    @salary.setter
    def salary(self, value: float) -> None:
        if value < 0:
            raise ValueError("Mức lương không được âm.")
        self._salary = value

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["member_type"] = self.member_type
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Member:
        m_type = data.get("member_type")
        if m_type == "player":
            return Player(
                person_id=str(data["person_id"]),
                name=str(data["name"]),
                nationality=str(data["nationality"]),
                salary=float(data["salary"]),
                years_in_league=int(data.get("years_in_league", 0)),
                position=str(data["position"]),
                jersey_number=int(data["jersey_number"]),
            )
        if m_type == "coach":
            return Coach(
                person_id=str(data["person_id"]),
                name=str(data["name"]),
                nationality=str(data["nationality"]),
                salary=float(data["salary"]),
                years_in_league=int(data.get("years_in_league", 0)),
                license_level=str(data["license_level"]),
            )
        raise ValueError(f"Không nhận diện được member_type: {m_type!r}")


class Player(Member):
    """Vận động viên / Cầu thủ."""

    def __init__(
        self,
        person_id: str,
        name: str,
        nationality: str,
        salary: float,
        years_in_league: int,
        position: str,
        jersey_number: int,
    ) -> None:
        super().__init__(person_id, name, nationality, salary, years_in_league)
        self.position = position
        self.jersey_number = jersey_number

    def get_role(self) -> str:
        return f"Player ({self.position} #{self.jersey_number})"


class Coach(Member):
    """Huấn luyện viên."""

    def __init__(
        self,
        person_id: str,
        name: str,
        nationality: str,
        salary: float,
        years_in_league: int,
        license_level: str,
    ) -> None:
        super().__init__(person_id, name, nationality, salary, years_in_league)
        self.license_level = license_level

    def get_role(self) -> str:
        return f"Coach ({self.license_level})"


class Team(JsonMixin):
    """Đội thi đấu trong giải."""

    def __init__(self, team_id: str, name: str, elo_rating: float = 1500.0) -> None:
        if not team_id.strip():
            raise ValueError("Mã đội không được để trống.")
        if not name.strip():
            raise ValueError("Tên đội không được để trống.")
        self._team_id = team_id.strip()
        self._name = name.strip()
        self._elo_rating = elo_rating
        self._members: list[Member] = []

    @property
    def team_id(self) -> str:
        return self._team_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def elo_rating(self) -> float:
        return self._elo_rating

    @property
    def members(self) -> list[Member]:
        return list(self._members)

    @property
    def total_salary(self) -> float:
        return sum(member.salary for member in self._members)

    def add_member(self, member: Member) -> None:
        if any(m.person_id == member.person_id for m in self._members):
            raise ValueError(f"Thành viên với mã {member.person_id} đã có trong đội.")
        self._members.append(member)

    def remove_member(self, person_id: str) -> Member:
        for idx, member in enumerate(self._members):
            if member.person_id == person_id:
                return self._members.pop(idx)
        raise ValueError(f"Không tìm thấy thành viên với mã: {person_id}")

    def update_elo(self, delta: float) -> None:
        self._elo_rating += delta

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Team:
        team = cls(
            team_id=str(data["team_id"]),
            name=str(data["name"]),
            elo_rating=float(data.get("elo_rating", 1500.0)),
        )
        for m_data in data.get("members", []):
            team.add_member(Member.from_dict(m_data))
        return team

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Team):
            return NotImplemented
        return self._team_id == other._team_id

    def __hash__(self) -> int:
        return hash(self._team_id)

    def __str__(self) -> str:
        return f"Team({self._team_id}: {self._name}, Elo={self._elo_rating:.1f})"


@dataclass(frozen=True)
class MatchResult:
    """Kết quả trận đấu (bất biến)."""

    home_score: int
    away_score: int
    winner_id: str | None = None

    def __post_init__(self) -> None:
        if self.home_score < 0 or self.away_score < 0:
            raise ValueError("Tỷ số không được âm.")
