
import pandas as pd
import numpy as np
import pytest

from src.pattern_mining import (
    normalize_text,
    preprocess_reviews,
    detect_complaints,
    identify_complaints,
    build_transactions,
    extract_frequent_patterns,
    extract_association_rules
)


# --------------------------------------------------
# Text normalization tests
# --------------------------------------------------

def test_normalize_text():
    assert normalize_text("  ROOM was SMALL!  ") == (
        "room was small"
    )


def test_normalize_contractions():
    assert normalize_text("The wifi didn t work") == (
        "the wifi did not work"
    )


def test_normalize_missing_value():
    assert normalize_text(None) == ""


# --------------------------------------------------
# Preprocessing tests
# --------------------------------------------------

def test_preprocess_reviews():
    df = pd.DataFrame({
        "Negative_Review": [
            "No Negative",
            "Nothing",
            None,
            "The room was too small"
        ]
    })

    result = preprocess_reviews(df)

    assert len(result) == 1

    assert result.iloc[0]["Cleaned_Review"] == (
        "the room was too small"
    )


def test_preprocess_missing_column():
    df = pd.DataFrame({"Other": ["example"]})

    with pytest.raises(ValueError):
        preprocess_reviews(df)


# --------------------------------------------------
# Complaint detection tests
# --------------------------------------------------

def test_detect_single_complaint():
    result = detect_complaints("the room was too small")

    assert result == ["Room Size"]


def test_detect_multiple_complaints():
    result = detect_complaints(
        "the room was too small and noisy"
    )

    assert set(result) == {"Room Size", "Noise"}


def test_detect_negated_complaint():
    result = detect_complaints(
        "the room was not noisy"
    )

    assert result == []


def test_detect_negative_expression():
    result = detect_complaints(
        "the bathroom was not clean"
    )

    assert "Cleanliness" in result


def test_detect_additional_pattern():
    result = detect_complaints(
        "noise of the metro"
    )

    assert "Noise" in result


def test_detect_positive_review():
    result = detect_complaints(
        "the room was clean and comfortable"
    )

    assert result == []


def test_unique_complaint_categories():
    result = detect_complaints(
        "noisy room very noisy too loud"
    )

    assert result.count("Noise") == 1


def test_identify_complaints():
    df = pd.DataFrame({
        "Cleaned_Review": [
            "the room was noisy",
            "everything was perfect"
        ]
    })

    result = identify_complaints(df)

    assert result["Number_of_Complaints"].tolist() == [1, 0]


# --------------------------------------------------
# Synthetic transaction dataset
# --------------------------------------------------

@pytest.fixture
def toy_transactions():
    reviews = pd.DataFrame({
        "Complaints": [
            ["Noise", "Room Size"],
            ["Noise", "Cleanliness"],
            ["Noise", "Room Size"],
            ["Room Size", "Cleanliness"],
            []
        ]
    })

    return build_transactions(reviews)


# --------------------------------------------------
# Transaction construction tests
# --------------------------------------------------

def test_transaction_shape(toy_transactions):
    assert toy_transactions.shape == (5, 12)


def test_empty_transaction_retained(toy_transactions):
    assert toy_transactions.iloc[4].sum() == 0


def test_transaction_counts(toy_transactions):
    assert toy_transactions["Noise"].sum() == 3
    assert toy_transactions["Room Size"].sum() == 3
    assert toy_transactions["Cleanliness"].sum() == 2


# --------------------------------------------------
# FP-Growth tests
# --------------------------------------------------

def test_frequent_pattern_support(toy_transactions):
    patterns = extract_frequent_patterns(
        toy_transactions,
        min_support=0.2
    )

    pair = patterns[
        patterns["Complaint_Pattern"] == "Noise + Room Size"
    ].iloc[0]

    assert np.isclose(pair["support"], 0.4)
    assert pair["Review_Count"] == 2
    assert pair["Itemset_Length"] == 2


def test_minimum_support_filter(toy_transactions):
    patterns = extract_frequent_patterns(
        toy_transactions,
        min_support=0.5
    )

    assert len(patterns) == 2
    assert (patterns["support"] >= 0.5).all()


def test_invalid_minimum_support(toy_transactions):
    with pytest.raises(ValueError):
        extract_frequent_patterns(
            toy_transactions,
            min_support=0
        )


# --------------------------------------------------
# Association rule tests
# --------------------------------------------------

def test_association_rule_metrics(toy_transactions):
    patterns = extract_frequent_patterns(
        toy_transactions,
        min_support=0.2
    )

    rules = extract_association_rules(
        patterns,
        min_confidence=0,
        min_lift=0
    )

    rule = rules[
        (rules["Antecedent"] == "Noise") &
        (rules["Consequent"] == "Room Size")
    ].iloc[0]

    assert np.isclose(rule["support"], 2 / 5)
    assert np.isclose(rule["confidence"], 2 / 3)
    assert np.isclose(rule["lift"], 10 / 9)


def test_association_rule_filtering(toy_transactions):
    patterns = extract_frequent_patterns(
        toy_transactions,
        min_support=0.2
    )

    rules = extract_association_rules(
        patterns,
        min_confidence=0.5,
        min_lift=1
    )

    assert len(rules) == 2
    assert (rules["confidence"] >= 0.5).all()
    assert (rules["lift"] >= 1).all()
