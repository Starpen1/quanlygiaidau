import pytest

from tournament.entities import Coach, MatchResult, Member, Player, Team
from tournament.rules import (
    ChessScoring,
    EsportsScoring,
    FootballScoring,
    LinearPenaltyRule,
    ScoringRule,
    StandardHomegrownRule,
)
from tournament.scheduler import Match, RoundRobinScheduler


def test_player_and_coach_serialization_roundtrip() -> None:
    player = Player("P1", "Quang Hai", "VN", 5000.0, 5, "MF", 19)
    coach = Coach("C1", "Park", "KR", 8000.0, 4, "UEFA Pro")

    team = Team("T1", "VN FC")
    team.add_member(player)
    team.add_member(coach)

    restored = Team.from_dict(team.to_dict())
    assert restored == team
    assert len(restored.members) == 2
    assert isinstance(restored.members[0], Player)
    assert isinstance(restored.members[1], Coach)
    assert isinstance(Member.from_dict(player.to_dict()), Player)


def test_team_duplicate_member_and_remove_missing() -> None:
    team = Team("T1", "VN FC")
    player = Player("P1", "Quang Hai", "VN", 5000.0, 5, "MF", 19)
    team.add_member(player)

    with pytest.raises(ValueError):
        team.add_member(player)

    with pytest.raises(ValueError):
        team.remove_member("NON_EXISTENT")


def test_invalid_inputs_raise_error() -> None:
    with pytest.raises(ValueError):
        Player("P2", "Test", "VN", -100.0, 1, "FW", 9)
    with pytest.raises(ValueError):
        Player("", "Test", "VN", 100.0, 1, "FW", 9)
    with pytest.raises(ValueError):
        Player("P3", "Test", "VN", 100.0, -1, "FW", 9)
    with pytest.raises(ValueError):
        LinearPenaltyRule(limit=1000.0, penalty_rate=-0.5)
    with pytest.raises(ValueError):
        MatchResult(-1, 0)
    with pytest.raises(ValueError):
        Member.from_dict({"member_type": "referee"})


@pytest.mark.parametrize(
    ("rule", "home", "away", "expected"),
    [
        (FootballScoring(), 2, 1, (3.0, 0.0)),
        (FootballScoring(), 0, 3, (0.0, 3.0)),
        (FootballScoring(), 1, 1, (1.0, 1.0)),
        (ChessScoring(), 1, 0, (1.0, 0.0)),
        (ChessScoring(), 0, 1, (0.0, 1.0)),
        (ChessScoring(), 0, 0, (0.5, 0.5)),
        (EsportsScoring(), 2, 0, (3.0, 0.0)),
        (EsportsScoring(), 2, 1, (2.0, 1.0)),
        (EsportsScoring(), 1, 2, (1.0, 2.0)),
        (EsportsScoring(), 0, 2, (0.0, 3.0)),
    ],
)
def test_scoring_rules(
    rule: ScoringRule, home: int, away: int, expected: tuple[float, float]
) -> None:
    assert rule.calculate_points(MatchResult(home, away)) == expected


def test_match_record_result_validation() -> None:
    t1 = Team("T1", "A")
    t2 = Team("T2", "B")
    match = Match("M1", 1, t1, t2, require_winner=True)

    with pytest.raises(ValueError):
        match.record_result(MatchResult(2, 0, winner_id="ZZZ"))

    with pytest.raises(ValueError):
        match.record_result(MatchResult(2, 0, winner_id="T2"))

    with pytest.raises(ValueError):
        match.record_result(MatchResult(1, 1))

    match.record_result(MatchResult(1, 1, winner_id="T1"))
    with pytest.raises(ValueError):
        match.record_result(MatchResult(2, 1))


def test_regular_match_accepts_draw_without_winner_id() -> None:
    t1 = Team("T1", "A")
    t2 = Team("T2", "B")
    match = Match("M2", 1, t1, t2, require_winner=False)

    draw = MatchResult(1, 1)
    match.record_result(draw)
    assert match.result == draw


def test_round_robin_scheduler_odd_teams() -> None:
    teams = [Team("T1", "A"), Team("T2", "B"), Team("T3", "C")]
    scheduler = RoundRobinScheduler()
    r1 = scheduler.generate_round(teams, round_number=1)

    assert len(r1) == 2
    bye_matches = [m for m in r1 if m.is_bye]
    assert len(bye_matches) == 1

    with pytest.raises(ValueError):
        bye_matches[0].record_result(MatchResult(1, 0))


def test_homegrown_policy() -> None:
    policy = StandardHomegrownRule(
        host_country="VN",
        min_years_required=3,
        min_homegrown_count=1,
    )
    team = Team("T2", "Saigon FC")
    foreign_new = Player("P3", "Alex", "BR", 4000.0, 1, "FW", 10)
    foreign_vet = Player("P4", "Silva", "BR", 4000.0, 3, "DF", 4)

    team.add_member(foreign_new)
    assert not policy.validate_roster(team)

    team.add_member(foreign_vet)
    assert policy.validate_roster(team)


def test_match_invalid_round_and_duplicate_teams() -> None:
    t1 = Team("T1", "A")
    t2 = Team("T2", "B")

    with pytest.raises(ValueError):
        Match("M1", 0, t1, t2)
    with pytest.raises(ValueError):
        Match("M2", -2, t1, t2)

    scheduler = RoundRobinScheduler()
    with pytest.raises(ValueError):
        scheduler.generate_round([t1, t2, t1], round_number=1)


def test_round_robin_all_pairs_once_and_balanced_home() -> None:
    teams = [Team(f"T{i}", f"Team {i}") for i in range(1, 7)]
    scheduler = RoundRobinScheduler()
    total_rounds = len(teams) - 1

    seen_pairs: set[frozenset[str]] = set()
    home_counts: dict[str, int] = {t.team_id: 0 for t in teams}

    for r in range(1, total_rounds + 1):
        round_matches = scheduler.generate_round(teams, round_number=r)
        assert len(round_matches) == 3
        for m in round_matches:
            assert m.away_team is not None
            pair = frozenset({m.home_team.team_id, m.away_team.team_id})
            assert pair not in seen_pairs
            seen_pairs.add(pair)
            home_counts[m.home_team.team_id] += 1

    # 6 đội thì có đúng C(6, 2) = 15 cặp khác nhau
    assert len(seen_pairs) == 15
    # Đội đầu danh sách (T1) không bị đá sân nhà cả 5 trận
    assert home_counts["T1"] == 3
