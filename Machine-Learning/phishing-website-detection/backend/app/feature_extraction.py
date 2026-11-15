
import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlsplit, parse_qsl

import tldextract


# Use the bundled Public Suffix List.
# This avoids downloading the list when the application starts.
extract_domain = tldextract.TLDExtract(suffix_list_urls=())

FEATURE_COLS = [
    "url_length",
    "has_ip_address",
    "dot_count",
    "https_flag",
    "url_entropy",
    "token_count",
    "subdomain_count",
    "query_param_count",
    "tld_length",
    "path_length",
    "has_hyphen_in_domain",
    "number_of_digits",
    "tld_popularity",
    "suspicious_file_extension",
    "domain_name_length",
    "percentage_numeric_chars",
]

# Common TLDs: initial practical definition.
POPULAR_TLDS = {
    "com", "org", "net", "edu", "gov",
    "mil", "int", "io", "co", "info",
}

SUSPICIOUS_EXTENSIONS = {
    ".exe", ".zip", ".rar", ".7z", ".tar",
    ".gz", ".dmg", ".iso", ".apk", ".scr",
    ".bat", ".cmd", ".js",
}


def normalize_url(url: str) -> str:
    """Add a scheme when the user provides only a domain or URL."""
    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url

    return url


def calculate_entropy(text: str) -> float:
    """Calculate Shannon entropy of a string."""
    if not text:
        return 0.0

    probabilities = [
        count / len(text)
        for count in Counter(text).values()
    ]

    return -sum(p * math.log2(p) for p in probabilities)


def extract_features(url: str) -> dict:
    """Extract the 16 features required by the trained model."""

    url = normalize_url(url)
    parsed = urlsplit(url)

    host = (parsed.hostname or "").lower()

    if not host:
        raise ValueError("Invalid URL: hostname could not be found.")

    # Extract domain information
    extracted = extract_domain(host)

    registered_domain = extracted.domain
    subdomain = extracted.subdomain
    tld = extracted.suffix

    # Check whether the hostname is an IP address
    try:
        ipaddress.ip_address(host)
        has_ip_address = 1
    except ValueError:
        has_ip_address = 0

    # URL lexical features
    url_length = len(url)
    digits = sum(char.isdigit() for char in url)

    percentage_numeric_chars = (
        digits / url_length * 100 if url_length else 0
    )

    # Count URL tokens separated by common URL delimiters
    tokens = [
        token for token in re.split(r"[./?&=_\-:#%]+", url)
        if token
    ]

    # Count query parameters
    query_param_count = len(
        parse_qsl(parsed.query, keep_blank_values=True)
    )

    # Get the file extension from the URL path
    path = parsed.path.lower()
    suspicious_file_extension = int(
        any(path.endswith(ext) for ext in SUSPICIOUS_EXTENSIONS)
    )

    # Domain and TLD features
    subdomain_count = (
        len(subdomain.split(".")) if subdomain else 0
    )

    domain_name_length = len(registered_domain)

    # TLD popularity is initially based on the set above.
    tld_popularity = int(tld.lower() in POPULAR_TLDS)

    features = {
        "url_length": url_length,
        "has_ip_address": has_ip_address,
        "dot_count": url.count("."),
        "https_flag": int(parsed.scheme.lower() == "https"),
        "url_entropy": calculate_entropy(url),
        "token_count": len(tokens),
        "subdomain_count": subdomain_count,
        "query_param_count": query_param_count,
        "tld_length": len(tld),
        "path_length": len(parsed.path),
        "has_hyphen_in_domain": int("-" in registered_domain),
        "number_of_digits": digits,
        "tld_popularity": tld_popularity,
        "suspicious_file_extension": suspicious_file_extension,
        "domain_name_length": domain_name_length,
        "percentage_numeric_chars": percentage_numeric_chars,
    }

    # Preserve exactly the order used during model training.
    return {
        feature: features[feature]
        for feature in FEATURE_COLS
    }
