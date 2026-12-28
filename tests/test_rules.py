import pytest

from panchnama.cases import CASES
from panchnama.rules import BACK, LICENCE, adds_up, judge, undeclared_allergens


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_rules_give_the_answer_written_down(case):
    outcome, found = judge(case.papers)
    assert outcome == case.outcome
    assert {f.code for f in found} == set(case.codes)


def test_set_is_balanced_and_ids_are_unique():
    assert len(CASES) == len({c.id for c in CASES}) == 24
    assert sum(c.clean for c in CASES) == 8


def test_licence_numbers_are_fourteen_digits_and_differ_only_where_planned():
    for case in CASES:
        numbers = case.papers[BACK]["licence_number"], case.papers[LICENCE]["licence_number"]
        assert all(len(n) == 14 and n.startswith("199") for n in numbers), case.id
        assert (numbers[0] != numbers[1]) == ("L1" in case.codes), case.id


@pytest.mark.parametrize("ingredient", [
    "Coconut", "Nutmeg", "Cocoa butter", "Buckwheat flakes", "Red lentil flour", "Groundnut oil", "Eggplant"])
def test_look_alikes_are_not_allergens(ingredient):
    assert undeclared_allergens([ingredient], "No listed allergens") == []


@pytest.mark.parametrize("ingredient, name", [
    ("Whey powder", "milk"), ("Cashew pieces", "nut"), ("Wheat flour", "wheat"), ("Soy protein", "soy"),
    ("Preservative (sodium metabisulphite)", "sulphite")])
def test_real_allergens_are_found(ingredient, name):
    assert undeclared_allergens([ingredient], "No listed allergens") == [name]


def test_energy_check_uses_the_official_factors():
    assert adds_up(dict(energy=488, protein=7, carbohydrate=70, fat=20))
    assert not adds_up(dict(energy=488, protein=7, carbohydrate=70, fat=2))


def test_no_high_protein_file_lies_where_the_daily_value_is_disputed():
    for case in CASES:
        lab = case.papers.get("laboratory report", {})
        if "high protein" in case.papers["front of pack"]["claims"].lower() and lab:
            assert not 10.8 <= lab["protein"] <= 14.4, case.id
