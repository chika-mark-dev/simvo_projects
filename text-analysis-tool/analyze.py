"""
Text analysis tool
"""
import nltk  # type: ignore
from nltk.tokenize import word_tokenize, sent_tokenize  # type: ignore
from nltk.stem import WordNetLemmatizer  # type: ignore
from nltk.corpus import wordnet, stopwords  # type: ignore
from nltk.sentiment.vader import SentimentIntensityAnalyzer  # type: ignore
from wordcloud import WordCloud  # type: ignore
from collections import Counter
import json
import re
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAX_ATTEMPTS = 3
MIN_USERNAME_LENGTH = 4

# Created later, once, by _setup()
_lemmatizer = None
_stop_words = None
_sentiment_analyzer = None

_NLTK_RESOURCES = {
    "punkt_tab": "tokenizers/punkt_tab",
    "wordnet": "corpora/wordnet",
    "averaged_perceptron_tagger_eng": "taggers/averaged_perceptron_tagger_eng",
    "stopwords": "corpora/stopwords",
    "vader_lexicon": "sentiment/vader_lexicon.zip",
}


def _setup():
    """Download NLTK data if missing and create the tools. Runs only once."""
    global _lemmatizer, _stop_words, _sentiment_analyzer
    if _stop_words is not None:
        return
    for name, path in _NLTK_RESOURCES.items():
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(name, quiet=True)
    _lemmatizer = WordNetLemmatizer()
    _stop_words = set(stopwords.words("english"))
    _sentiment_analyzer = SentimentIntensityAnalyzer()


# ---------- interactive helpers (only used by main) ----------

def welcome():
    print("Welcome to the text analysis tool")


def callUserName():
    from random_username.generate import generate_username  # type: ignore
    attempt = 0
    while attempt < MAX_ATTEMPTS:
        prompt = "\n To begin enter username\n" if attempt == 0 else "\n Please try again\n"
        username = input(prompt)
        if len(username) > MIN_USERNAME_LENGTH and username.isidentifier():
            return username
        attempt += 1
    print("The username you chose is invalid. A new username has been assigned to you")
    return generate_username()[0]


def greetUser(name):
    print("Hello ", name)


def name_file():
    name = input("Enter the name of text file: ")
    file_path = os.path.join(BASE_DIR, "files", name)
    if os.path.exists(file_path):
        return file_path
    print("File not found")
    return None


# ---------- analysis helpers ----------

_POS_MAP = {"J": "a", "N": "n", "V": "v", "R": "r"}


def pos_tag_analyzer(pos_tag):
    return _POS_MAP.get(pos_tag[0], "n")


def text_reader(path):
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"{path} not found")
        return ""
    return text.replace("\n", " ").replace("\r", " ")


def text_tokenization(text):
    return sent_tokenize(text)


def word_tokenizer(sentences):
    words = []
    for sentence in sentences:
        words.extend(word_tokenize(sentence))
    return words


def average_word_per_sentences(sentences):
    if not sentences:
        return 0
    total = sum(len(s.split()) for s in sentences)
    return total / len(sentences)


def cleansed_word_list(tagged_words):
    cleansed_words = []
    for word, pos in tagged_words:
        cleansed = word.replace(".", "").replace(",", "").lower()
        if (
            not re.search(r"[^a-zA-Z]", cleansed)
            and len(cleansed) > 1
            and cleansed not in _stop_words
        ):
            cleansed_words.append(_lemmatizer.lemmatize(cleansed, pos_tag_analyzer(pos)))
    return cleansed_words


# ---------- the functions other files call ----------

def analyze_text(text, image_path=None, top_n=10):
    """Takes text, returns a dict of results. Never asks the user for input."""
    _setup()
    text = text.strip()
    if not text:
        return None

    sentences = text_tokenization(text)
    words = word_tokenizer(sentences)
    word_list = cleansed_word_list(nltk.pos_tag(words))

    saved_image = None
    if image_path and word_list:
        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        WordCloud(
            width=800, height=400, random_state=1,
            background_color="white", colormap="Pastel2", collocations=False,
        ).generate(" ".join(word_list)).to_file(image_path)
        saved_image = image_path

    return {
        "sentences": len(sentences),
        "wordsPerSentence": round(average_word_per_sentences(sentences), 1),
        "topWords": Counter(word_list).most_common(top_n),
        "sentiment": _sentiment_analyzer.polarity_scores(text),
        "resultFile": saved_image,
    }


def analyze_file(file_path):
    """Takes a path to a text file, returns the same dict as analyze_text."""
    text = text_reader(file_path)
    name = os.path.splitext(os.path.basename(file_path))[0]
    image_path = os.path.join(BASE_DIR, "result", name + ".png")
    return analyze_text(text, image_path)


# ---------- runs only when you do: python text_analyzer.py ----------

def main():
    welcome()
    username = callUserName()
    greetUser(username)
    file_path = name_file()
    if file_path is None:
        return
    result = analyze_file(file_path)
    print(json.dumps({"username": username, "data": result}, indent=2))


if __name__ == "__main__":
    main()