
"""Text normalisation and preprocessing for the TF-IDF pipeline."""

import re

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")

_CONTRACTIONS = {
    "what's": "what is",
    "where's": "where is",
    "when's": "when is",
    "how's": "how is",
    "can't": "cannot",
    "won't": "will not",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "isn't": "is not",
    "aren't": "are not",
    "i'm": "i am",
    "i've": "i have",
    "i'd": "i would",
    "you're": "you are",
    "you've": "you have",
    "it's": "it is",
    "that's": "that is",
    "we're": "we are",
    "they're": "they are",
}

_FALLBACK_STOPWORDS = frozenset(
    """
    a about above after again against all am an and any are aren as at be because
    been before being below between both but by can cannot could couldn did didn
    do does doesn doing don down during each few for from further had hadn has
    hasn have haven having he her here hers herself him himself his how i if in
    into is isn it its itself just me more most must mustn my myself no nor not
    now of off on once only or other ought our ours ourselves out over own same
    shan she should shouldn so some such than that the their theirs them
    themselves then there these they this those through to too under until up
    very was wasn we were weren what when where which while who whom why will
    with won would wouldn you your yours yourself yourselves
    """.split()
)

# Preserve negation words because they can change the meaning of a query.
_NEGATION_WORDS = frozenset({"not", "no", "nor", "cannot"})

_stopwords = _FALLBACK_STOPWORDS
_lemmatizer = None

try:  # Optional NLTK enhancement with graceful degradation.
    from nltk.corpus import stopwords as _nltk_stopwords
    from nltk.stem import WordNetLemmatizer

    _nltk_stopwords.words("english")  # Raises LookupError if corpus is absent.
    _lemmatizer = WordNetLemmatizer()
    _stopwords = frozenset(_nltk_stopwords.words("english"))

except Exception:  # ImportError or LookupError
    _lemmatizer = None

# Ensure negation words are retained regardless of the stopword source.
_stopwords = _stopwords - _NEGATION_WORDS


def normalize(text: str) -> str:
    """Lowercase, expand contractions and strip punctuation noise."""
    if not text:
        return ""

    lowered = text.lower().strip()

    for contraction, expansion in _CONTRACTIONS.items():
        lowered = lowered.replace(contraction, expansion)

    lowered = re.sub(r"[^a-z0-9\s\-']", " ", lowered)

    return re.sub(r"\s+", " ", lowered).strip()


def tokenize(text: str):
    """Split normalized text into tokens."""
    return _TOKEN_RE.findall(normalize(text))


def preprocess(text: str) -> str:
    """Normalize, tokenize, remove stopwords and optionally lemmatize."""
    tokens = []

    for token in tokenize(text):
        if token in _stopwords or len(token) < 2:
            continue

        if _lemmatizer is not None:
            token = _lemmatizer.lemmatize(token)

        tokens.append(token)

    return " ".join(tokens)
