from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from .models import Group, Match, Team


@dataclass
class InMemoryStore:
    teams: dict[int, Team] = field(default_factory=dict)
    groups: dict[int, Group] = field(default_factory=dict)
    matches: dict[int, Match] = field(default_factory=dict)
    team_seq: int = 1
    group_seq: int = 1
    match_seq: int = 1

    def next_team_id(self) -> int:
        value = self.team_seq
        self.team_seq += 1
        return value

    def next_group_id(self) -> int:
        value = self.group_seq
        self.group_seq += 1
        return value

    def next_match_id(self) -> int:
        value = self.match_seq
        self.match_seq += 1
        return value

    def delete_matches_for_group(self, group_id: int) -> None:
        match_ids = [match_id for match_id, match in self.matches.items() if match.group_id == group_id]
        for match_id in match_ids:
            del self.matches[match_id]

    def delete_matches_for_team(self, team_id: int) -> None:
        match_ids = [
            match_id
            for match_id, match in self.matches.items()
            if team_id in {match.home_team_id, match.away_team_id}
        ]
        for match_id in match_ids:
            del self.matches[match_id]

    def reset(self) -> None:
        self.teams.clear()
        self.groups.clear()
        self.matches.clear()
        self.team_seq = 1
        self.group_seq = 1
        self.match_seq = 1

    def extend_teams(self, teams: Iterable[Team]) -> None:
        for team in teams:
            self.teams[team.id] = team

    def extend_groups(self, groups: Iterable[Group]) -> None:
        for group in groups:
            self.groups[group.id] = group

    def extend_matches(self, matches: Iterable[Match]) -> None:
        for match in matches:
            self.matches[match.id] = match


store = InMemoryStore()

