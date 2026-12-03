"""Tokenizing for keyword search: accent folding, stopwords and stemming per language."""

import re
import unicodedata
from functools import lru_cache

import snowballstemmer

TOKEN = re.compile(r"\d+(?:\.\d+)+|\w+")  # keeps 169.254 and 8.8.8.8 as one token
SPANISH_HINT = re.compile(
    r"[¿¡áéíóúñ]|\b(el|la|los|las|que|qué|cómo|como|por|para|un|una|es|mi)\b", re.I
)

STOPWORDS = {
    "es": set(
        "de la que el en y a los del se las por un para con no una su al lo como mas pero sus "
        "le ya o este si porque esta entre cuando muy sin sobre tambien me hasta hay donde "
        "quien desde todo nos todos uno les ni contra otros ese eso ante ellos esto antes "
        "algunos que unos yo otro otras otra el tanto esa estos mucho nada muchos cual poco "
        "ella estar estas algunas algo mi mis tu te ti tus es son ser esta estan fue ha han "
        "hacer hago puede pueden puedo debo debe".split()
    ),
    "en": set(
        "the a an and or of to in on for with is are was were be been it its that this these "
        "those as at by from if not you your i we they he she what how do does did can could "
        "should would will when which who why there their them my me our us so than then "
        "have has had into about".split()
    ),
}


def detect_language(text: str) -> str:
    return "es" if SPANISH_HINT.search(text) else "en"


def fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


@lru_cache(maxsize=2)
def _stemmer(lang: str):
    return snowballstemmer.stemmer("spanish" if lang == "es" else "english")


def tokenize(text: str, lang: str) -> list[str]:
    stemmer = _stemmer(lang)
    stopwords = STOPWORDS[lang]
    tokens = []
    for original in TOKEN.findall(text):
        raw = original.lower()
        # An all-caps word is an acronym, not a stopword: "LOS" (loss of signal) is not "los".
        is_acronym = len(original) > 1 and original.isupper()
        if fold(raw) in stopwords and not is_acronym:
            continue
        tokens.append(fold(stemmer.stemWord(raw)))
    return tokens
