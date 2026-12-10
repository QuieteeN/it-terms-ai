"""Stable transliteration for Russian/English IT term slugs."""
import re

_LATIN={
 'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh','з':'z','и':'i','й':'y',
 'к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u',
 'ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'
}

def term_slug(name: str) -> str:
    converted=''.join(_LATIN.get(ch,ch) for ch in name.strip().lower())
    return re.sub(r'[^a-z0-9]+','-',converted).strip('-')[:155]
