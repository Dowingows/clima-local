from config import OUTPUT_BLACKLIST


def clean_output(text: str) -> str:
    for phrase in OUTPUT_BLACKLIST:
        text = text.replace(phrase, "")
    sentences = text.strip().split(". ")
    return ". ".join(sentences[:2]).strip()
