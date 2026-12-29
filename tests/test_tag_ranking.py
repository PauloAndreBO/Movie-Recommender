from app.services.tag_ranking import prioritize


def test_typed_tag_comes_first() -> None:
    ranked = [(1, 0.9), (2, 0.5)]
    rows = [(1, "superhero"), (2, "marvel"), (3, "marvel"), (4, "marvel")]
    result, matched = prioritize(ranked, rows, "MARVEL", excluded={4})
    assert [movie_id for movie_id, _ in result] == [2, 3, 1]
    assert 4 not in matched


def test_without_tags_keeps_order() -> None:
    ranked = [(1, 0.9), (2, 0.5)]
    result, matched = prioritize(ranked, [], "guerra", excluded=set())
    assert result == ranked
    assert matched == {}