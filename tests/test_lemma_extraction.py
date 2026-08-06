import pandas as pd

from loanword_detection.lemma_extraction import extract_lemma_frequencies


class Token:
    def __init__(self, lemma, pos):
        self.lemma_ = lemma
        self.pos_ = pos
        self.is_alpha = True
        self.ent_type_ = ""


class Nlp:
    def pipe(self, texts, batch_size):
        return [[Token("reisen", "NOUN"), Token("reisen", "VERB")] for _ in texts]


def test_same_lemma_with_two_pos_is_not_collapsed():
    result = extract_lemma_frequencies(
        pd.DataFrame({"decade": [2000], "sentence": ["test"]}), Nlp()
    )
    assert set(result["pos"]) == {"NOUN", "VERB"}
