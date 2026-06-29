from utils.text_cleaner import split_sentences, extract_words

ENGLISH_STOP_WORDS = {
    "a","an","the","and","or","but","if","to","of","in","on","at","for",
    "with","by","is","are","was","were","be","been","being","this","that",
    "these","those","it","its","as","from","have","has","had","do","does",
    "did","not","so","than","too","very","can","will","would","should"
}


def generate_summary(text, percentage=0.4):

    if not text.strip():
        return {
            "summary": "",
            "original_sentence_count": 0,
            "summary_sentence_count": 0,
            "compression_ratio": 0
        }

    sentences = split_sentences(text)

    if len(sentences) <= 1:
        return {
            "summary": text,
            "original_sentence_count": 1,
            "summary_sentence_count": 1,
            "compression_ratio": 0
        }

    words = extract_words(text)

    frequency = {}

    for word in words:

        if word not in ENGLISH_STOP_WORDS:

            frequency[word] = frequency.get(word, 0) + 1

    if frequency:

        max_freq = max(frequency.values())

        for word in frequency:

            frequency[word] /= max_freq

    scores = {}

    for i, sentence in enumerate(sentences):

        score = 0

        for word in extract_words(sentence):

            score += frequency.get(word, 0)

        scores[i] = score

    keep = max(1, int(len(sentences) * percentage))

    best = sorted(scores, key=scores.get, reverse=True)[:keep]

    best.sort()

    summary = " ".join(sentences[i] for i in best)

    original_words = len(words)

    summary_words = len(extract_words(summary))

    compression = round(
        (1 - summary_words / original_words) * 100,
        1
    )

    return {
        "summary": summary,
        "original_sentence_count": len(sentences),
        "summary_sentence_count": keep,
        "compression_ratio": compression
    }