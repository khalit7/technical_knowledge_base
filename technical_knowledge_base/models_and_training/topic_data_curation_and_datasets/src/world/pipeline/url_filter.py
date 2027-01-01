"""Stage 1, URL filter: drop pages whose address is on a block list (as datatrove's URLFilter, FineWeb's first step).
The lists are datatrove's own: about 4.6 million adult and malware domains (UT1 blacklists) and lists of banned words."""
import os, re, tarfile
from tldextract import TLDExtract
from datatrove.utils._import_utils import ASSETS_PATH

LISTS = os.path.join(os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world")), "models", "url_lists")
words = re.compile(r"[^a-zA-Z0-9]+")


def load_lists():
    if not os.path.exists(os.path.join(LISTS, "domains")):
        with tarfile.open(os.path.join(ASSETS_PATH, "url_filterblacklistsv0_3_0.tar.gz")) as tar:
            tar.extractall(LISTS)
    read = lambda f, norm: {(words.sub("", x).lower() if norm else x.strip()) for x in open(f) if x[0] != "#"}
    return dict(domains=read(os.path.join(LISTS, "domains"), False), urls=read(os.path.join(LISTS, "urls"), False),
                banned=read(os.path.join(ASSETS_PATH, "banned_words.txt"), True),
                soft=read(os.path.join(ASSETS_PATH, "soft_banned_words.txt"), True),
                subwords=read(os.path.join(ASSETS_PATH, "banned_subwords.txt"), True))


def url_filter(url, L, tld=TLDExtract()):
    """Return (keep, reason)."""
    parts = tld(url)
    if parts.top_domain_under_public_suffix in L["domains"]: return False, "blocked domain"
    if parts.fqdn in L["domains"]: return False, "blocked subdomain"
    if url in L["urls"]: return False, "blocked url"
    url_words = set(words.split(url))
    if url_words & L["banned"]: return False, "banned word in url"
    if len(url_words & L["soft"]) >= 2: return False, "two soft-banned words in url"
    squashed = words.sub("", url).lower()
    if any(w in squashed for w in L["subwords"]): return False, "banned subword in url"
    return True, ""
