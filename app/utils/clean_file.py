import re

def remove_surrogates(text: str) -> str:
    return re.sub(
        r'[\ud800-\udfff]',  # Unicode surrogate range
        '',
        text
    )
