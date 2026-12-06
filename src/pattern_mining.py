
"""Query 2: Frequent pattern mining of hotel complaints."""

import re
import pandas as pd


# Explicit expressions indicating no complaint.
NO_COMPLAINT_PLACEHOLDERS = {
    "",
    "no negative",
    "nothing",
    "nothing really",
    "nothing at all",
    "nothing to dislike",
    "nothing negative",
    "nothing to complain about",
    "nothing to mention",
    "n a",
    "na",
    "none",
    "nil",
    "all good",
    "all was good",
    "no complaints",
    "no complaint",
    "no issues",
    "no issues at all",
    "no problems",
    "no problem",
    "everything was perfect",
    "everything was fine",
    "everything was good",
    "not applicable",
}



def normalize_text(text):
    """
    Normalize review text while preserving negations.

    Parameters
    ----------
    text : str
        Original negative review.

    Returns
    -------
    str
        Normalized review text.
    """
    if pd.isna(text):
        return ""

    text = str(text).lower().strip()

    # Normalize apostrophes.
    text = text.replace("’", "'")

    # Handle irregular negative contractions.
    text = re.sub(r"\bcan(?:'|\s+)t\b", "cannot", text)
    text = re.sub(r"\bwon(?:'|\s+)t\b", "will not", text)
    text = re.sub(r"\bshan(?:'|\s+)t\b", "shall not", text)
    text = re.sub(r"\bain(?:'|\s+)t\b", "is not", text)

    # Handle standard negative contractions,
    # including contractions with missing apostrophes.
    text = re.sub(
        r"\b(do|does|did|is|are|was|were|has|have|had|"
        r"could|would|should|must|need)n(?:'|\s+)t\b",
        r"\1 not",
        text
    )

    # Remove punctuation and special characters.
    text = re.sub(r"[^\w\s]", " ", text)

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text).strip()

    return text



def preprocess_reviews(df):
    """
    Prepare negative hotel reviews for pattern mining.

    Parameters
    ----------
    df : pandas.DataFrame
        Shared cleaned dataset containing Negative_Review.

    Returns
    -------
    pandas.DataFrame
        Eligible reviews with Cleaned_Review and Tokens
        columns.
    """
    if "Negative_Review" not in df.columns:
        raise ValueError("Negative_Review column is missing.")

    initial_count = len(df)

    # Count missing reviews.
    missing_count = df["Negative_Review"].isna().sum()

    # Remove missing negative reviews.
    reviews = df.dropna(
        subset=["Negative_Review"]
    ).copy()

    # Normalize text.
    reviews["Cleaned_Review"] = (
        reviews["Negative_Review"].apply(normalize_text)
    )

    # Identify exact no-complaint placeholders.
    placeholder_mask = reviews["Cleaned_Review"].isin(
        NO_COMPLAINT_PLACEHOLDERS
    )

    placeholder_count = placeholder_mask.sum()

    # Exclude placeholders.
    reviews = reviews.loc[~placeholder_mask].copy()

    # Tokenize the normalized text.
    reviews["Tokens"] = (
        reviews["Cleaned_Review"].str.split()
    )

    reviews = reviews.reset_index(drop=True)

    # Calculate retention rate.
    retention_rate = (
        len(reviews) / initial_count * 100
        if initial_count else 0
    )

    # Display preprocessing summary.
    print("--- NEGATIVE REVIEW PREPROCESSING ---")
    print(f"Initial reviews: {initial_count:,}")
    print(f"Missing reviews removed: {missing_count:,}")
    print(f"Placeholders removed: {placeholder_count:,}")
    print(f"Remaining reviews: {len(reviews):,}")
    print(f"Total excluded: {initial_count - len(reviews):,}")
    print(f"Retention rate: {retention_rate:.2f}%")

    return reviews


# --------------------------------------------------
# Complaint category detection
# --------------------------------------------------

COMPLAINT_PATTERNS = {
    "Room Size": [
        r"\bsmall rooms?\b",
        r"\brooms? (?:was |were |is |are )?(?:very |too |quite |rather )?small\b",
        r"\btiny rooms?\b",
        r"\bcramped rooms?\b",
        r"\bnot enough space\b",
        r"\black of space\b",
        r"\brooms? (?:was |were )?tiny\b",
    ],

    "Cleanliness": [
        r"\bdirty\b",
        r"\bfilthy\b",
        r"\bnot (?:very )?clean\b",
        r"\bnot cleaned\b",
        r"\bunclean\b",
        r"\bstained\b",
        r"\bdusty\b",
        r"\bmould\b",
        r"\bmold\b",
        r"\bpoor cleanliness\b",
        r"\b(?:sheets|towels|linen) (?:were |was )?not changed\b",
        r"\bdid not change (?:our |the )?(?:sheets|towels|linen)\b",
    ],

    "Noise": [
        r"\bnoisy\b",
        r"\btoo much noise\b",
        r"\bstreet noise\b",
        r"\btraffic noise\b",
        r"\bloud music\b",
        r"\btoo loud\b",
        r"\bpoor soundproofing\b",
        r"\bthin walls\b",
        r"\bcould hear\b",
        r"\bcould not sleep\b",
        r"\bno sleep\b",
    ],

    "Bed Comfort": [
        r"\buncomfortable beds?\b",
        r"\bbeds? (?:was |were |is )?uncomfortable\b",
        r"\bhard beds?\b",
        r"\bhard mattress\b",
        r"\bsoft mattress\b",
        r"\bbeds? (?:was |were )?too (?:hard|soft|small)\b",
        r"\buncomfortable pillows?\b",
        r"\bpillows? (?:were |was )?too (?:hard|soft)\b",
    ],

    "Bathroom": [
        r"\bsmall bathrooms?\b",
        r"\bbathrooms? (?:was |were |is )?(?:very |too )?small\b",
        r"\bbroken showers?\b",
        r"\bshowers? (?:did not|does not) work\b",
        r"\bpoor water pressure\b",
        r"\blow water pressure\b",
        r"\bno hot water\b",
        r"\bcold showers?\b",
        r"\bleaking showers?\b",
        r"\bblocked toilets?\b",
        r"\bbroken toilets?\b",
    ],

    "Breakfast and Food": [
        r"\bpoor breakfast\b",
        r"\bbad breakfast\b",
        r"\bbreakfast (?:was |is )?(?:poor|bad|cold|expensive)\b",
        r"\bexpensive breakfast\b",
        r"\bno breakfast\b",
        r"\bbreakfast not included\b",
        r"\bbreakfast was not included\b",
        r"\blimited breakfast\b",
        r"\blimited food choice\b",
        r"\bcold food\b",
        r"\bpoor food\b",
        r"\bbad food\b",
        r"\bnot much choice (?:at|for) breakfast\b",
    ],

    "Staff and Service": [
        r"\brude staff\b",
        r"\bunfriendly staff\b",
        r"\bunhelpful staff\b",
        r"\bstaff (?:was |were )?(?:rude|unfriendly|unhelpful)\b",
        r"\bpoor service\b",
        r"\bbad service\b",
        r"\bterrible service\b",
        r"\bunprofessional\b",
        r"\brude receptionist\b",
        r"\bnot helpful\b",
        r"\bnot friendly\b",
    ],

    "Price and Value": [
        r"\bexpensive\b",
        r"\boverpriced\b",
        r"\bpoor value\b",
        r"\bnot good value\b",
        r"\bnot worth the money\b",
        r"\bnot worth the price\b",
        r"\btoo costly\b",
        r"\bextra charges?\b",
        r"\bhidden charges?\b",
        r"\bhad to pay extra\b",
    ],

    "Temperature": [
        r"\btoo hot\b",
        r"\btoo cold\b",
        r"\bno air conditioning\b",
        r"\bair conditioning (?:was )?not working\b",
        r"\bair conditioning did not work\b",
        r"\bair conditioning will not work\b",
        r"\bbroken air conditioning\b",
        r"\bno heating\b",
        r"\bheating did not work\b",
        r"\brooms? (?:was |were )?very hot\b",
        r"\brooms? (?:was |were )?very cold\b",
    ],

    "WiFi": [
        r"\bno wi ?fi\b",
        r"\bpoor wi ?fi\b",
        r"\bslow wi ?fi\b",
        r"\bweak wi ?fi\b",
        r"\bwi ?fi did not work\b",
        r"\bwi ?fi (?:was )?not working\b",
        r"\bno internet\b",
        r"\bslow internet\b",
        r"\bcould not connect\b",
        r"\bcannot connect\b",
    ],

    "Waiting Time": [
        r"\blong wait\b",
        r"\bhad to wait\b",
        r"\bwaited too long\b",
        r"\bslow check in\b",
        r"\blong queue\b",
        r"\blong queues\b",
        r"\bcheck in took too long\b",
        r"\bwaiting too long\b",
    ],

    "Facilities and Maintenance": [
        r"\bbroken lift\b",
        r"\bbroken elevator\b",
        r"\blift did not work\b",
        r"\belevator did not work\b",
        r"\bbuilding work\b",
        r"\bconstruction work\b",
        r"\bunder renovation\b",
        r"\bpoor facilities\b",
        r"\boutdated facilities\b",
        r"\bpoor maintenance\b",
        r"\bnot well maintained\b",
        r"\bbroken door\b",
        r"\bbroken furniture\b",
    ],
}


# --------------------------------------------------
# Additional patterns from manual review inspection
# --------------------------------------------------

ADDITIONAL_PATTERNS = {
    "Room Size": [
        r"\brooms? small\b",
        r"\brooms? (?:was |were )?extremely small\b",
        r"\bvery little space\b",
        r"\bnot much space\b",
        r"\brooms? (?:was |were )?too narrow\b",
    ],

    "Cleanliness": [
        r"\bcleaning of rooms? happens late\b",
        r"\brooms? (?:was |were )?not properly cleaned\b",
        r"\bpoor cleaning\b",
        r"\bnot cleaned properly\b",
        r"\bdirty carpets?\b",
        r"\bdirty sheets?\b",
        r"\bdirty towels?\b",
        r"\b(?:sheet|sheets|duvet) (?:was |were )?not changed\b",
        r"\bdid not change (?:our |the )?(?:sheet|sheets|duvet)\b",
    ],

    "Noise": [
        r"\bnoise of the metro\b",
        r"\bmetro noise\b",
        r"\btrain noise\b",
        r"\bnoise from\b",
        r"\bso much noise\b",
        r"\bconstant noise\b",
        r"\bexcessive noise\b",
        r"\bvery loud\b",
        r"\bheard the music\b",
        r"\bhear everything\b",
        r"\bnoisy neighbours?\b",
        r"\bnoisy neighbors?\b",
    ],

    "Bed Comfort": [
        r"\bmattress (?:was |is )?uncomfortable\b",
        r"\bmattress (?:was |is )?too hard\b",
        r"\bmattress (?:was |is )?too soft\b",
        r"\bbed (?:was )?not comfortable\b",
        r"\bpillows? (?:were |was )?not comfortable\b",
    ],

    "Bathroom": [
        r"\bwater heating system\b",
        r"\bwater temp(?:erature|erature|erature|erature|erature)? "
        r"(?:would |kept )?change\b",
        r"\bwater temeperature\b",
        r"\bshower head (?:was )?not good\b",
        r"\bshower (?:was )?not working\b",
        r"\bshower (?:was )?too small\b",
        r"\bblocked drains?\b",
        r"\bshower leaked\b",
        r"\bwater leaking\b",
    ],

    "Breakfast and Food": [
        r"\bservice at breakfast (?:was )?(?:rather |very )?slow\b",
        r"\bbreakfast (?:was |is )?rather simple\b",
        r"\bbreakfast (?:was |is )?too expensive\b",
        r"\bprice (?:of|for) (?:the )?(?:breakfast|brekfast|breadfast)\b",
        r"\blimited choice (?:of food|at breakfast)\b",
        r"\bnot enough choice (?:at|for) breakfast\b",
        r"\bbreakfast (?:was )?not good\b",
    ],

    "Staff and Service": [
        r"\bstaff (?:was |were )?(?:a little |rather |very )?impersonal\b",
        r"\bstaff (?:was |were )?not courteous\b",
        r"\bnot particularly warm\b",
        r"\bslow service\b",
        r"\bservice at breakfast (?:was )?(?:rather |very )?slow\b",
        r"\bservice (?:was )?too slow\b",
        r"\bstaff (?:was |were )?not attentive\b",
        r"\bstaff (?:was |were )?not welcoming\b",
    ],

    "Price and Value": [
        r"\bpay for wi ?fi\b",
        r"\bwi ?fi should be free\b",
        r"\bprice (?:of|for) (?:the )?(?:breakfast|brekfast|breadfast)\b",
        r"\bnot cheap\b",
        r"\bdo not (?:really )?feel .{0,50}worth the money\b",
        r"\btoo much money\b",
        r"\btoo high a price\b",
        r"\bprice (?:was |is )?too high\b",
        r"\bcharged extra\b",
    ],

    "Temperature": [
        r"\baircondition(?:ing)? (?:was )?not working\b",
        r"\baircon (?:was )?not working\b",
        r"\baircon did not work\b",
        r"\broom (?:was )?freezing\b",
        r"\broom (?:was )?overheated\b",
        r"\bcould not control the temperature\b",
    ],

    "WiFi": [
        r"\bpay for wi ?fi\b",
        r"\bwi ?fi should be free\b",
        r"\bwi ?fi (?:was )?not free\b",
        r"\bwi ?fi connection (?:was )?poor\b",
        r"\bwi ?fi (?:was )?unreliable\b",
        r"\binternet (?:was )?not working\b",
    ],

    "Waiting Time": [
        r"\bwaited several minutes\b",
        r"\bwaited for \d+ minutes\b",
        r"\bwaited \d+ minutes\b",
        r"\btakes a long time\b",
        r"\btakes a lo+ng time\b",
        r"\bcheck in (?:was )?very slow\b",
        r"\bwaited over \d+ minutes\b",
    ],

    "Facilities and Maintenance": [
        r"\bneeds more elevators\b",
        r"\bneeds more lifts\b",
        r"\bnot enough elevators\b",
        r"\bnot enough lifts\b",
        r"\bhotel needs renovation\b",
        r"\bhotel needs refurbishment\b",
        r"\bfacilities (?:were |was )?outdated\b",
        r"\blights? (?:was |were )?not working\b",
    ],
}


# Extend the original complaint dictionary.
for category, patterns in ADDITIONAL_PATTERNS.items():
    COMPLAINT_PATTERNS[category].extend(patterns)


ADDITIONAL_PATTERNS = {
    "Room Size": [
        r"\brooms? small\b",
        r"\bvery little space\b",
        r"\bnot much space\b",
        r"\brooms? (?:was |were )?extremely small\b",
    ],

    "Cleanliness": [
        r"\bcleaning of rooms? happens late\b",
        r"\bnot properly cleaned\b",
        r"\bpoor cleaning\b",
        r"\bnot cleaned properly\b",
        r"\bdid not change (?:our |the )?(?:sheet|sheets|duvet)\b",
    ],

    "Noise": [
        r"\bnoise of the metro\b",
        r"\bmetro noise\b",
        r"\btrain noise\b",
        r"\bso much noise\b",
        r"\bconstant noise\b",
        r"\bexcessive noise\b",
        r"\bhear everything\b",
        r"\bnoisy neighbours?\b",
        r"\bnoisy neighbors?\b",
    ],

    "Bed Comfort": [
        r"\bmattress (?:was |is )?uncomfortable\b",
        r"\bmattress (?:was |is )?too hard\b",
        r"\bmattress (?:was |is )?too soft\b",
        r"\bbed (?:was )?not comfortable\b",
        r"\bpillows? (?:were |was )?not comfortable\b",
    ],

    "Bathroom": [
        r"\bproblem with the water heating system\b",
        r"\bwater (?:temperature|temeperature) would change\b",
        r"\bshower head (?:was )?not good\b",
        r"\bshower (?:was )?not working\b",
        r"\bshower (?:was )?too small\b",
        r"\bblocked drains?\b",
        r"\bshower leaked\b",
        r"\bwater leaking\b",
    ],

    "Breakfast and Food": [
        r"\bservice at breakfast (?:was )?(?:rather |very )?slow\b",
        r"\bbreakfast (?:was |is )?rather simple\b",
        r"\bbreakfast (?:was |is )?too expensive\b",
        r"\blimited choice (?:of food|at breakfast)\b",
        r"\bnot enough choice (?:at|for) breakfast\b",
        r"\bbreakfast (?:was )?not good\b",
    ],

    "Staff and Service": [
        r"\bstaff (?:was |were )?(?:a little |rather |very )?impersonal\b",
        r"\bstaff (?:was |were )?not courteous\b",
        r"\bslow service\b",
        r"\bservice at breakfast (?:was )?(?:rather |very )?slow\b",
        r"\bservice (?:was )?too slow\b",
        r"\bstaff (?:was |were )?not attentive\b",
        r"\bstaff (?:was |were )?not welcoming\b",
    ],

    "Price and Value": [
        r"\bpay for wi ?fi\b",
        r"\bwi ?fi should be free\b",
        r"\bnot cheap\b",
        r"\bdo not (?:really )?feel .{0,50}worth the money\b",
        r"\btoo much money\b",
        r"\btoo high a price\b",
        r"\bprice (?:was |is )?too high\b",
        r"\bcharged extra\b",
    ],

    "Temperature": [
        r"\baircondition(?:ing)? (?:was )?not working\b",
        r"\baircon (?:was )?not working\b",
        r"\baircon did not work\b",
        r"\broom (?:was )?freezing\b",
        r"\broom (?:was )?overheated\b",
        r"\bcould not control the temperature\b",
    ],

    "WiFi": [
        r"\bpay for wi ?fi\b",
        r"\bwi ?fi should be free\b",
        r"\bwi ?fi (?:was )?not free\b",
        r"\bwi ?fi connection (?:was )?poor\b",
        r"\bwi ?fi (?:was )?unreliable\b",
        r"\binternet (?:was )?not working\b",
    ],

    "Waiting Time": [
        r"\bwaited several minutes\b",
        r"\bwaited for \d+ minutes\b",
        r"\bwaited \d+ minutes\b",
        r"\btakes a lo+ng time\b",
        r"\bcheck in (?:was )?very slow\b",
        r"\bwaited over \d+ minutes\b",
    ],

    "Facilities and Maintenance": [
        r"\bneeds more elevators\b",
        r"\bneeds more lifts\b",
        r"\bnot enough elevators\b",
        r"\bnot enough lifts\b",
        r"\bhotel needs renovation\b",
        r"\bhotel needs refurbishment\b",
        r"\bfacilities (?:were |was )?outdated\b",
        r"\blights? (?:was |were )?not working\b",
    ],
}

for category, patterns in ADDITIONAL_PATTERNS.items():
    COMPLAINT_PATTERNS[category].extend(patterns)



# Compile patterns once for efficient processing.
COMPILED_PATTERNS = {
    category: re.compile(
        "|".join(f"(?:{pattern})" for pattern in patterns)
    )
    for category, patterns in COMPLAINT_PATTERNS.items()
}



# Expressions that cancel otherwise negative descriptions.
NEGATED_COMPLAINT_PATTERN = re.compile(
    r"\b(?:not|never)\s+"
    r"(?:(?:very|too|really|particularly|especially|"
    r"that|at all)\s+){0,3}"
    r"(?:"
    r"noisy|loud|expensive|overpriced|dirty|filthy|"
    r"dusty|small|tiny|cramped|uncomfortable|"
    r"rude|unfriendly|unhelpful|"
    r"poor|bad|terrible|cold|hot|"
    r"broken|slow|weak"
    r")\b"
)


def detect_complaints(text):
    """
    Detect complaint categories in a normalized review.

    Explicit negations of negative descriptions are
    masked before complaint detection.

    Parameters
    ----------
    text : str
        Normalized negative review.

    Returns
    -------
    list of str
        Unique detected complaint categories.
    """
    if not isinstance(text, str) or not text.strip():
        return []

    # Mask expressions such as "not noisy" and
    # "not expensive" without removing genuine
    # complaints such as "not clean".
    text_for_matching = NEGATED_COMPLAINT_PATTERN.sub(
        " negated_description ",
        text
    )

    return [
        category
        for category, pattern in COMPILED_PATTERNS.items()
        if pattern.search(text_for_matching)
    ]



def identify_complaints(reviews):
    """
    Identify complaint categories in preprocessed reviews.

    Parameters
    ----------
    reviews : pandas.DataFrame
        Preprocessed reviews containing Cleaned_Review.

    Returns
    -------
    pandas.DataFrame
        Reviews with Complaints and Number_of_Complaints
        columns. Reviews without detected categories
        are retained for coverage analysis.
    """
    if "Cleaned_Review" not in reviews.columns:
        raise ValueError("Cleaned_Review column is missing.")

    result = reviews.copy()

    result["Complaints"] = (
        result["Cleaned_Review"].apply(detect_complaints)
    )

    result["Number_of_Complaints"] = (
        result["Complaints"].apply(len)
    )

    return result

# --------------------------------------------------
# Transaction construction
# --------------------------------------------------

def build_transactions(reviews):
    """
    Convert detected complaint categories into
    a one-hot encoded transaction matrix.

    Parameters
    ----------
    reviews : pandas.DataFrame
        Reviews containing the Complaints column.

    Returns
    -------
    pandas.DataFrame
        Boolean transaction matrix with one row per
        eligible review and one column per category.
    """
    from mlxtend.preprocessing import TransactionEncoder

    if "Complaints" not in reviews.columns:
        raise ValueError("Complaints column is missing.")

    transactions = reviews["Complaints"].tolist()

    encoder = TransactionEncoder()

    encoded = encoder.fit(transactions).transform(
        transactions
    )

    transaction_df = pd.DataFrame(
        encoded,
        columns=encoder.columns_
    )

    # Ensure all defined categories are represented.
    transaction_df = transaction_df.reindex(
        columns=sorted(COMPLAINT_PATTERNS.keys()),
        fill_value=False
    )

    return transaction_df


# --------------------------------------------------
# Frequent pattern mining
# --------------------------------------------------

def extract_frequent_patterns(
    transactions,
    min_support=0.001
):
    """
    Extract frequent complaint itemsets using FP-Growth.

    Parameters
    ----------
    transactions : pandas.DataFrame
        Boolean transaction matrix.

    min_support : float, default=0.001
        Minimum proportion of eligible reviews
        containing an itemset.

    Returns
    -------
    pandas.DataFrame
        Frequent itemsets with support, review count
        and itemset length.
    """
    from mlxtend.frequent_patterns import fpgrowth

    if transactions.empty:
        raise ValueError("Transaction matrix is empty.")

    if not 0 < min_support <= 1:
        raise ValueError(
            "Minimum support must be between 0 and 1."
        )

    patterns = fpgrowth(
        transactions,
        min_support=min_support,
        use_colnames=True
    )

    patterns["Review_Count"] = (
        patterns["support"] * len(transactions)
    ).round().astype(int)

    patterns["Support_Percentage"] = (
        patterns["support"] * 100
    )

    patterns["Itemset_Length"] = (
        patterns["itemsets"].apply(len)
    )

    patterns["Complaint_Pattern"] = (
        patterns["itemsets"].apply(
            lambda items: " + ".join(sorted(items))
        )
    )

    patterns = patterns.sort_values(
        "support",
        ascending=False
    ).reset_index(drop=True)

    return patterns


# --------------------------------------------------
# Association rule mining
# --------------------------------------------------

def extract_association_rules(
    patterns,
    min_confidence=0.05,
    min_lift=1.0
):
    """
    Generate association rules from frequent itemsets.

    Parameters
    ----------
    patterns : pandas.DataFrame
        Frequent itemsets generated by FP-Growth.

    min_confidence : float, default=0.05
        Minimum conditional probability.

    min_lift : float, default=1.0
        Minimum lift value.

    Returns
    -------
    pandas.DataFrame
        Association rules with support,
        confidence and lift.
    """
    from mlxtend.frequent_patterns import association_rules

    rules = association_rules(
        patterns[["support", "itemsets"]],
        metric="confidence",
        min_threshold=min_confidence
    )

    rules = rules[
        rules["lift"] >= min_lift
    ].copy()

    rules["Antecedent"] = rules["antecedents"].apply(
        lambda items: " + ".join(sorted(items))
    )

    rules["Consequent"] = rules["consequents"].apply(
        lambda items: " + ".join(sorted(items))
    )

    rules["Rule"] = (
        rules["Antecedent"]
        + " -> "
        + rules["Consequent"]
    )

    rules["Support_Percentage"] = (
        rules["support"] * 100
    )

    rules["Confidence_Percentage"] = (
        rules["confidence"] * 100
    )

    rules = rules.sort_values(
        ["lift", "confidence"],
        ascending=False
    ).reset_index(drop=True)

    return rules


# --------------------------------------------------
# Visualization functions
# --------------------------------------------------

def visualize_patterns(patterns, top_n=10, itemset_length=2):
    """
    Visualize the most frequent complaint patterns.

    Parameters
    ----------
    patterns : pandas.DataFrame
        Frequent itemsets generated by FP-Growth.

    top_n : int
        Maximum number of patterns to display.

    itemset_length : int
        1 for individual complaints.
        2 for complaint pairs.

    Returns
    -------
    matplotlib.figure.Figure
        Generated figure.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns

    selected = patterns[
        patterns["Itemset_Length"] == itemset_length
    ].sort_values(
        "support",
        ascending=False
    ).head(top_n)

    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=selected,
        x="Support_Percentage",
        y="Complaint_Pattern",
        color="steelblue",
        ax=ax
    )

    title = (
        "Most Frequent Individual Complaints"
        if itemset_length == 1
        else "Most Frequent Complaint Combinations"
    )

    ax.set_title(title)
    ax.set_xlabel("Support (% of Eligible Reviews)")
    ax.set_ylabel("Complaint Pattern")

    fig.tight_layout()

    return fig


def visualize_association_rules(rules, top_n=10):
    """
    Visualize association rules ranked by lift.

    Returns
    -------
    matplotlib.figure.Figure
        Generated figure.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns

    selected = rules.sort_values(
        "lift",
        ascending=False
    ).head(top_n)

    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=selected,
        x="lift",
        y="Rule",
        color="steelblue",
        ax=ax
    )

    ax.axvline(
        x=1,
        color="red",
        linestyle="--",
        label="Independence (Lift = 1)"
    )

    ax.set_title("Top Association Rules by Lift")
    ax.set_xlabel("Lift")
    ax.set_ylabel("Association Rule")
    ax.legend()

    fig.tight_layout()

    return fig


def visualize_cooccurrence(transactions):
    """
    Visualize pairwise complaint co-occurrence counts.

    Returns
    -------
    matplotlib.figure.Figure
        Generated heatmap.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np

    binary = transactions.astype("int64")

    matrix = binary.T @ binary

    values = matrix.to_numpy(copy=True)

    np.fill_diagonal(values, 0)

    plot_matrix = pd.DataFrame(
        values,
        index=matrix.index,
        columns=matrix.columns
    )

    fig, ax = plt.subplots(figsize=(13, 10))

    sns.heatmap(
        plot_matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        linewidths=0.5,
        ax=ax
    )

    ax.set_title("Hotel Complaint Co-occurrence Matrix")
    ax.set_xlabel("Complaint Category")
    ax.set_ylabel("Complaint Category")

    plt.setp(
        ax.get_xticklabels(),
        rotation=45,
        ha="right"
    )

    plt.setp(
        ax.get_yticklabels(),
        rotation=0
    )

    fig.tight_layout()

    return fig

# --------------------------------------------------
# Query 2: Complete execution pipeline
# --------------------------------------------------

def run_pattern_mining(df, output_dir="results/query2"):
    """
    Purpose:
        Execute the complete Query 2 complaint pattern
        mining pipeline and export dashboard-ready results.

    Input:
        df: Shared cleaned hotel reviews DataFrame.
        output_dir: Directory for CSV files and figures.

    Output:
        Dictionary containing complaint frequencies,
        frequent patterns and association rules.
    """
    from pathlib import Path
    import matplotlib.pyplot as plt

    print("\n--- QUERY 2: COMPLAINT PATTERN MINING ---")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Text preprocessing
    reviews = preprocess_reviews(df)

    # 2. Complaint identification
    reviews = identify_complaints(reviews)

    # 3. Boolean transaction construction
    transactions = build_transactions(reviews)

    # 4. Frequent pattern mining
    patterns = extract_frequent_patterns(
        transactions,
        min_support=0.0005
    )

    # 5. Individual complaint frequencies
    frequencies = patterns[
        patterns["Itemset_Length"] == 1
    ].copy()

    # 6. Association rules
    rules = extract_association_rules(
        patterns,
        min_confidence=0.05,
        min_lift=1.0
    )

    # 7. Export complaint frequencies
    frequencies[
        [
            "Complaint_Pattern",
            "Review_Count",
            "support",
            "Support_Percentage"
        ]
    ].to_csv(
        output_dir / "complaint_frequencies.csv",
        index=False
    )

    # 8. Export frequent patterns
    patterns[
        [
            "Complaint_Pattern",
            "Review_Count",
            "support",
            "Support_Percentage",
            "Itemset_Length"
        ]
    ].to_csv(
        output_dir / "frequent_patterns.csv",
        index=False
    )

    # 9. Export association rules
    rules[
        [
            "Antecedent",
            "Consequent",
            "support",
            "confidence",
            "lift",
            "Support_Percentage",
            "Confidence_Percentage"
        ]
    ].to_csv(
        output_dir / "association_rules.csv",
        index=False
    )

    # 10. Export complaint co-occurrence matrix
    binary = transactions.astype("int64")
    cooccurrence = binary.T @ binary

    cooccurrence.to_csv(
        output_dir / "complaint_cooccurrence.csv"
    )

    # 11. Generate and save visualizations
    figures = {
        "individual_complaints.png":
            visualize_patterns(
                patterns,
                top_n=12,
                itemset_length=1
            ),

        "complaint_combinations.png":
            visualize_patterns(
                patterns,
                top_n=10,
                itemset_length=2
            ),

        "association_rules.png":
            visualize_association_rules(rules),

        "complaint_cooccurrence.png":
            visualize_cooccurrence(transactions)
    }

    for filename, fig in figures.items():
        fig.savefig(
            output_dir / filename,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

    # 12. Display execution summary
    print(f"Eligible reviews: {len(reviews):,}")

    print(
        "Reviews with detected complaints:",
        (reviews["Number_of_Complaints"] > 0).sum()
    )

    print(f"Frequent patterns: {len(patterns)}")
    print(f"Association rules: {len(rules)}")
    print(f"Results saved in: {output_dir}")
    print("Query 2 completed successfully.")

    return {
        "complaint_frequencies": frequencies,
        "frequent_patterns": patterns,
        "association_rules": rules
    }
