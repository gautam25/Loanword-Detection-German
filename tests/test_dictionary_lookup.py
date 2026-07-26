from loanword_detection.dictionary_lookup import classify_etymology


def test_direct_donor_language_is_kept():
    assert classify_etymology("Borrowed from French.") == {"gallicism"}


def test_ultimate_origin_is_rejected():
    assert classify_etymology("Ultimately from Arabic, via French.") == set()
