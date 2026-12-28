"""Limits and word lists from the FSSAI regulations, each with its source.

LD  Food Safety and Standards (Labelling and Display) Regulations, 2020,
    compendium version IX (04.12.2026)
AC  Food Safety and Standards (Advertising and Claims) Regulations, 2018,
    compendium version II (16.11.2021)
"""
from __future__ import annotations

from dataclasses import dataclass

# LD 5(3)(d): a declared nutrient may be at most 10 per cent below its declared value.
SHORTFALL = 0.10
# The regulation gives no figure for an excess. We use the same share to decide when an
# officer should look, and we word the finding as a question, not as a breach.
EXCESS = 0.10

# Absolute slack, so that rounding of small values is never reported.
SLACK = {
    "energy": 5.0, "protein": 0.3, "carbohydrate": 0.3, "sugars": 0.3,
    "fat": 0.3, "saturated_fat": 0.3, "sodium": 5.0,
}
NUTRIENTS = tuple(SLACK)
SHORTFALL_NUTRIENTS = ("protein",)
EXCESS_NUTRIENTS = ("energy", "sugars", "fat", "saturated_fat", "sodium")

# LD 5(3)(e)(i): kcal per gram.
KCAL = {"protein": 4, "carbohydrate": 4, "fat": 9}
# Fibre, polyols and rounding move the sum a little, so small gaps are ignored.
ENERGY_GAP_SHARE = 0.08
ENERGY_GAP_KCAL = 20.0

# Protein RDA in g a day. AC Schedule I sets the claim at a share of the RDA. We use
# 0.83 g per kg for a 65 kg adult (ICMR-NIN, 2020). Other published figures are higher,
# so test cases stay well away from the line.
PROTEIN_RDA = 54.0


@dataclass(frozen=True)
class Claim:
    words: tuple[str, ...]
    nutrient: str
    limit: float
    at_least: bool = False
    source: str = "AC Schedule I"


# Conditions for solid food, per 100 g.
CLAIMS = {
    "low fat": Claim(("low fat", "low in fat"), "fat", 3.0),
    "low sugar": Claim(("low sugar", "low in sugar"), "sugars", 5.0),
    "sugar free": Claim(("sugar free", "sugar-free", "zero sugar"), "sugars", 0.5),
    "low sodium": Claim(("low sodium", "low in sodium"), "sodium", 120.0),
    "high protein": Claim(("high protein", "high in protein", "rich in protein", "protein rich"),
                          "protein", round(0.20 * PROTEIN_RDA, 1), at_least=True),
}

# AC 6(1): no sugar of any type, and no ingredient that contains sugar.
NO_ADDED_SUGAR = ("no added sugar", "without added sugar", "no sugar added")
SUGARS = ("sugar", "jaggery", "honey", "molasses", "syrup", "glucose", "sucrose",
          "dextrose", "fructose", "juice concentrate")
NATURAL_SUGAR_NOTE = "naturally occurring sugar"


@dataclass(frozen=True)
class Allergen:
    found_in: tuple[str, ...]
    but_not: tuple[str, ...]
    declared_as: tuple[str, ...]


# LD 5(14). Oils made from these foods need no declaration.
ALLERGENS = {
    "wheat": Allergen(("wheat", "maida", "atta", "semolina"), ("buckwheat", "wheat dextrose"), ("wheat", "gluten")),
    "oats": Allergen(("oats", "oat "), ("goat",), ("oat", "gluten")),
    "milk": Allergen(("milk", "whey", "casein", "ghee", "paneer", "butter"),
                     ("cocoa butter", "peanut butter", "almond butter", "coconut milk", "soy milk", "almond milk"),
                     ("milk",)),
    "egg": Allergen(("egg",), ("eggplant", "eggless"), ("egg",)),
    "fish": Allergen(("fish",), ("shellfish", "crayfish"), ("fish",)),
    "crustacean": Allergen(("prawn", "shrimp", "crab", "lobster", "crayfish"), (), ("crustacean",)),
    "nut": Allergen(("peanut", "groundnut", "almond", "cashew", "walnut", "pistachio", "hazelnut"), (" oil",), ("nut",)),
    "soy": Allergen(("soy",), (" oil",), ("soy",)),
    "sulphite": Allergen(("sulphite", "sulfite"), (), ("sulphite", "sulfite")),
}
