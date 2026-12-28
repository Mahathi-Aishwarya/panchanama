import json

import score
from panchnama.cases import CASES
from panchnama.record import draft, points
from panchnama.rules import BACK, NO_MISMATCH, OFFICER, PAPER
from panchnama.simulate import perfect_reader, run


def simulate(case, **changed):
    read = perfect_reader(case.papers)
    return run(score.WORKFLOW, lambda b, f: {**read(b, f), **(changed if b["id"] == "e3" else {})})


def case(name):
    return next(c for c in CASES if c.id == name)


def test_every_planned_reason_is_named_by_its_code():
    for c in CASES:
        assert {p["code"] for p in points(simulate(c), score.WORKFLOW)} == set(c.codes), c.id


def test_a_wrong_answer_is_counted_as_wrong():
    answers = {c.id: NO_MISMATCH for c in CASES}
    assert score.tally(answers) == ["8 of 24", "0 of 16", "0 of 8"]
    assert score.tally({c.id: OFFICER for c in CASES}) == ["12 of 24", "16 of 16", "8 of 8"]
    assert score.tally({"C01": score.NO_ANSWER}) == ["0 of 1", "0 of 0", "1 of 1"]


def test_misread_figures_are_listed():
    good, total, slips = score.reading({"C01": simulate(case("C01"), sodium=2980)})
    assert (good, total) == (13, 14) and "sodium" in slips[0]


def test_one_reading_accuses_where_the_second_look_does_not():
    runs = {"C01": simulate(case("C01"), sugars=185)}
    assert score.wrongly_stated(runs) == 0
    assert score.wrongly_stated({"C01": score.one_reading(runs["C01"])}) == 1


def test_exports_are_matched_to_files_and_the_first_run_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "RAW", tmp_path)
    ask = {"entries": [{"type": "document"}, {"type": "ask", "answer": "Officer must check\nThe batch differs."}]}
    listed = {"entries": [{"type": "ask", "title": "Checklist question", "answer": "PAPER NEEDED\n2 fails."}]}
    runs = [{"file": "F03.jpg", "facts": simulate(case("F03"))}, {"file": None, "facts": simulate(case("F08"))},
            {"file": "F03.jpg", "facts": {}}, {"file": "F03.jpg", "facts": {}, "log": ask}, {"file": "holiday.jpg", "facts": {}},
            {"file": "F01.jpg", "facts": {}, "error": "Network Error"}, {"file": "F03.jpg", "facts": {}, "log": listed}]
    (tmp_path / "a.json").write_text(json.dumps(runs), encoding="utf-8")
    main, baseline, checklist, notes = score.load()
    assert set(main) == {"F03", "F08"} and main["F03"] and baseline == {"F03": OFFICER} and len(notes) == 3
    assert checklist == {"F03": PAPER}


def test_an_unclear_baseline_answer_is_not_guessed():
    log = {"entries": [{"type": "ask", "answer": "I cannot say."}]}
    assert score.baseline_answer({"log": log}) == score.NO_ANSWER


def test_the_record_names_figures_and_rule_and_does_not_judge():
    text = draft("F03", simulate(case("F03")), score.WORKFLOW)
    assert "Label 2.4 g, laboratory 11.2 g" in text and "LD 4(3)" in text and "Signature" in text
    assert "illegal" not in text and "unsafe" not in text
    assert case("F03").papers[BACK]["batch"] in text
