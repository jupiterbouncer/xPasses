import numpy as np
import pytest

from app.data.cache import write_json
from app.data.schemas import Pass, PossessionAction
from app.data.statsbomb import get_match_actions
from app.models.possession_value.model import PossessionValueModel


def action(kind, x, end, goal=False):
    return PossessionAction(match_id=1, team="A", player="P", minute=1, second=0, period=1,
                            possession_id=1, sequence_index=0, action_type=kind, x=x, y=40,
                            end_x=end, end_y=40, outcome="Goal" if goal else "Complete", is_goal=goal)


def test_shooting_zone_and_signed_pass_values():
    model = PossessionValueModel().fit([action("Shot", 110, 120, True), action("Shot", 110, 120)])
    assert model.surface[4, 11] == pytest.approx(0.5)
    assert model.surface[4, 11] > model.surface[0, 0]
    template = Pass(**action("Pass", 5, 110).model_dump(), pass_type="Open Play")
    back = template.model_copy(update={"x": 110, "end_x": 5})
    missed = template.model_copy(update={"outcome": "Incomplete"})
    result = model.predict([template, back, missed])
    assert [p["xt_added"] for p in result["top_passes"]] == [0.5, 0.0, -0.5]
    assert result["team_total_xt"] == 0
    assert result["player_xt"][0]["passes"] == 3


def test_carry_propagates_reward_and_zero_shot_sample_stays_finite():
    move = action("Carry", 10, 110)
    model = PossessionValueModel().fit([move])
    assert np.array_equal(model.surface, np.zeros((8, 12)))
    model.fit([move, action("Shot", 110, 120, True)])
    assert model.surface[4, 1] == 1


def test_cached_actions_preserve_nullable_values_and_shot_coordinates(tmp_path):
    common = dict(team={"name": "A"}, player={"name": "P"}, period=1, minute=2, second=5,
                  possession=8, location=[100, 35])
    raw = [
        dict(common, type={"name": "Carry"}, carry={"end_location": [105, 34]}),
        dict(common, type={"name": "Shot"}, shot={"end_location": [120, 45, 1.2],
                                                  "outcome": {"name": "Goal"}, "statsbomb_xg": 0.25}),
    ]
    write_json(tmp_path / "events/123.json", raw)
    first = get_match_actions(123, tmp_path)
    assert [a.sequence_index for a in first] == [0, 1]
    assert first[0].statsbomb_xg is None
    assert first[1].is_goal and first[1].end_y == 45 and first[1].statsbomb_xg == 0.25
    (tmp_path / "events/123.json").unlink()
    assert get_match_actions(123, tmp_path) == first
