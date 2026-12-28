import pytest

from panchnama.formula import Formula, FormulaError, evaluate

FACTS = {"fe": {"items": [
    {"type": "front", "claims": "Low fat | Baked", "batch": None},
    {"type": "back", "batch": "AB12", "fat": 2.4, "rows": [{"name": "Cocoa butter"}, {"name": "Milk solids"}]},
    {"type": "lab", "batch": "AB12", "fat": 11.2, "date": "12/11/2026"},
]}}


@pytest.mark.parametrize("text, wanted", [
    ("1 + 2 * 3", 7), ("(1 + 2) * 3", 9), ("10 / 4", 2.5), ("-2 + 5", 3),
    ("count(fe.items[*].batch)", 2),
    ("first(fe.items[*].batch)", "AB12"),
    ("abs(2 - 5) <= 3 && 1 == 1", True),
    ('if(has(first(fe.items[type=front].claims), "low fat"), "yes", "no")', "yes"),
    ('howmany(has(fe.items[type=back].rows[*].name, "milk") && not(has(fe.items[type=back].rows[*].name, "cocoa")))', 1),
    ('days("12/11/2026", "2026-11-22")', 10),
    ('days("12 Nov 2026", first(fe.items[type=lab].date))', 0),
    ('digits("Lic. No. 199-12")', 19912),
])
def test_values(text, wanted):
    assert evaluate(text, FACTS) == wanted


@pytest.mark.parametrize("text", ["x.missing == 1", "x.missing != 1", "x.missing < 1", "x.missing >= 0"])
def test_a_missing_value_satisfies_no_comparison(text):
    assert evaluate(text, FACTS) is False


@pytest.mark.parametrize("text", ["1 +", "nosuch(1)", "(1", "1 2", "a ? b"])
def test_bad_formulas_are_refused(text):
    with pytest.raises(FormulaError):
        Formula(text)
