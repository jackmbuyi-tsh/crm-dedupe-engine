import pytest

from dedupe import normalize as n
from dedupe.evaluate import score
from dedupe.generator import generate
from dedupe.matcher import find_clusters
from dedupe.model import Account
from dedupe.similarity import jaro, jaro_winkler, token_jaccard


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("ACME Int'l Inc.", "acme international"),
        ("Boulangerie Saint-Jérôme Ltée", "boulangerie saint jerome"),
        ("Smith & Sons Corp.", "smith and sons"),
        ("Maple Leaf Foods Incorporated", "maple leaf foods"),
    ],
)
def test_company_name_normalization(raw, expected):
    assert n.company_name(raw) == expected


# Test data is fictional: 555-0100 to 555-0199 numbers are reserved for fiction in
# North America, and example.com is reserved for documentation (RFC 2606).
AREA, EXCHANGE, LINE = "514", "555", "0142"


def test_phone_normalization():
    digits = AREA + EXCHANGE + LINE
    assert n.phone(f"({AREA}) {EXCHANGE}-{LINE}") == n.phone(f"+1 {AREA}.{EXCHANGE}.{LINE}") == digits
    assert n.phone(f"{EXCHANGE}-{LINE}") is None  # no area code


def test_email_normalization():
    assert n.email("Sales+crm@Example.COM") == "sales@example.com"  # plus tag dropped, case folded
    assert n.email("Info@Acme.example") == "info@acme.example"
    assert n.email("not-an-email") is None
    dotless = next(iter(n.DOTLESS_DOMAINS))
    assert n.email(f"first.last@{dotless}") == f"firstlast@{n.DOTLESS_DOMAINS[dotless]}"


def test_website_and_postal_normalization():
    assert n.website_domain("https://www.acme.ca/contact") == "acme.ca"
    assert n.postal_code("h2x 1y4") == "H2X1Y4"


def test_jaro_winkler_reference_values():
    assert jaro("martha", "marhta") == pytest.approx(0.9444, abs=1e-4)
    assert jaro_winkler("martha", "marhta") == pytest.approx(0.9611, abs=1e-4)
    assert jaro_winkler("dixon", "dicksonx") == pytest.approx(0.8133, abs=1e-4)
    assert jaro_winkler("", "abc") == 0.0 and jaro_winkler("abc", "abc") == 1.0
    assert token_jaccard("acme plumbing", "plumbing acme") == 1.0


def test_generator_is_deterministic_and_has_duplicates():
    a, b = generate(200, seed=3), generate(200, seed=3)
    assert a == b
    assert len(a.records) > 200
    assert len(set(a.entity_of.values())) == 200


def test_score_counts_pairs():
    truth = {"1": "E1", "2": "E1", "3": "E1", "4": "E2"}
    s = score([{"1", "2"}, {"3", "4"}], truth)
    assert (s.true_pairs, s.predicted_pairs, s.correct_pairs) == (3, 2, 1)
    assert s.precision == 0.5 and s.recall == pytest.approx(1 / 3)


def test_baseline_finds_most_duplicates_on_small_dataset():
    ds = generate(300, seed=1)
    s = score(find_clusters(ds.records), ds.entity_of)
    assert s.recall > 0.8
    assert s.precision > 0.5


@pytest.mark.xfail(strict=True, reason="Planned work: chain-safe clustering. Connected components let one shared phone merge two companies.")
def test_one_bad_link_does_not_chain_two_companies():
    records = [
        Account(id="A", name="Acme Plumbing", phone=f"{AREA}-{EXCHANGE}-0101"),
        Account(id="B", name="Acme Plumbing Inc.", phone=f"{AREA}-{EXCHANGE}-0102"),
        Account(id="C", name="Zenith Electric", phone=f"{AREA}-{EXCHANGE}-0102"),  # same phone typed on the wrong record
    ]
    clusters = find_clusters(records)
    acme = next(c for c in clusters if "A" in c)
    assert acme == {"A", "B"}
