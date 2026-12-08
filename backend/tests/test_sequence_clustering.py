from app.data.schemas import Pass
from app.models.sequence_clustering.model import SequenceClusteringModel


def chain(possession, y, stride, match=1):
    return [Pass(match_id=match, team="A", possession_id=possession, sequence_index=i,
                 x=15 + stride*i, end_x=15 + stride*(i+1), y=y, end_y=y, player=f"P{i}",
                 recipient=f"P{i+1}", minute=5, second=i*3, pass_type="Open Play", outcome="Complete")
            for i in range(3)]


def test_groups_distinct_styles_and_draws_real_ordered_examples():
    passes = chain(1, 10, 20) + chain(2, 12, 19) + chain(1, 40, 2, match=2) + chain(4, 41, 3)
    model = SequenceClusteringModel().fit(passes, k=2)
    result = model.predict(passes[::-1])
    assert result["total_sequences"] == 4
    assert [c["count"] for c in result["clusters"]] == [2, 2]
    assert len({c["label"] for c in result["clusters"]}) == 2
    for cluster in result["clusters"]:
        assert cluster["share_pct"] == 50
        example = cluster["prototype_passes"]
        assert [p["player"] for p in example] == ["P0", "P1", "P2"]
        assert len({p["y"] for p in example}) == 1


def test_reduces_cluster_count_for_tiny_identical_and_empty_samples():
    passes = chain(1, 40, 5)
    for sample, count in [(passes, 1), (passes[:2], 0), (passes + chain(2, 40, 5), 1)]:
        model = SequenceClusteringModel().fit(sample, k=4)
        assert model.predict(sample)["k"] == count
