from qa.planned_visual_reuse import check

def test_same_photo_repetition_vs_comparison():
    before=[{"start":0,"end":2.4,"assets":["stacked"],"composition":"single_photo"},
            {"start":2.4,"end":5.4,"assets":["stacked"],"composition":"single_photo"}]
    assert not check(before)["pass"]
    after=[before[0],{"start":2.4,"end":5.4,"assets":["stacked","spaced"],"composition":"split_comparison"}]
    assert check(after)["pass"]
    assert check(before[:1])["pass"]

def test_contiguity_and_missing_asset():
    for rows in [[{"start":1,"end":2,"assets":["a"],"composition":"photo"}],
                 [{"start":0,"end":2,"assets":[],"composition":"photo"}]]:
        try:
            check(rows)
        except ValueError:
            continue
        raise AssertionError("invalid beat accepted")
