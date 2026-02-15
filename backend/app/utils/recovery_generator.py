"""
Recovery phrase generator for CipherCash.

Generates BIP39-style recovery phrases for account recovery.
Uses a list of common English words for simplicity.
"""

import random
from typing import List

# Recovery word list (common, easy to remember words)
RECOVERY_WORDS = [
    "apple", "banana", "cherry", "dragon", "elephant", "forest", "galaxy", "harbor",
    "island", "jungle", "kingdom", "lighthouse", "mountain", "network", "ocean", "palace",
    "quest", "river", "silver", "treasure", "umbrella", "valley", "wizard", "yellow",
    "zebra", "anchor", "bridge", "castle", "desert", "empire", "fountain", "garden",
    "iceberg", "jewel", "kettle", "lantern", "meadow", "nebula", "oasis", "pyramid",
    "quarry", "rainbow", "sanctuary", "temple", "uniform", "waterfall", "xenial", "yacht",
    "zodiac", "abyss", "beacon", "canyon", "dagger", "eagle", "fable", "glacier",
    "haven", "inlet", "journey", "knight", "lake", "manor", "nucleus", "oracle",
    "passage", "quarantine", "realm", "shelter", "tavern", "urchin", "vault", "wagon",
    "xeric", "yonder", "zenith", "aisle", "bower", "cadence", "daemon", "equine",
    "feather", "grin", "horizon", "iris", "jade", "knoll", "legacy", "marble",
    "noble", "orient", "present", "quilted", "raven", "secret", "throne", "unison",
    "virgin", "whisper", "young", "zealous", "artist", "beauty", "clear", "divine",
    "eighth", "forge", "grace", "hidden", "inspire", "justice", "kindle", "learn",
    "mystic", "nature", "peace", "quiet", "realize", "sacred", "trust", "unseen",
    "virtue", "wealth", "xanadu", "yearn", "zest", "adamant", "beacon", "code",
    "dream", "echo", "faith", "gentle", "honest", "ideal", "joyful", "kind",
    "loyal", "modest", "noble", "open", "proud", "quick", "ready", "strong",
    "swift", "table", "unique", "vibrant", "wonder", "zipcode", "able", "angle",
    "aspect", "beast", "blend", "board", "bound", "brain", "brave", "bread",
    "break", "breed", "brief", "bring", "broad", "broke", "brown", "build",
    "built", "burst", "cable", "cactus", "camel", "canal", "candy", "canny",
    "canoe", "canon", "caper", "cargo", "carol", "carry", "carve", "catch",
    "cause", "cease", "cedar", "chain", "chair", "charm", "chart", "chase",
    "cheap", "cheat", "check", "cheek", "cheer", "chess", "chest", "chick",
    "chief", "child", "chill", "chimp", "china", "chirp", "chord", "chore",
    "chose", "chuck", "chump", "chunk", "churn", "cigar", "claim", "clamp",
    "clang", "clank", "clasp", "class", "clean", "clear", "cleat", "clerk",
    "click", "cliff", "climb", "cling", "cloak", "clock", "clone", "close",
    "cloth", "cloud", "clown", "club", "cluck", "clue", "clump", "clung",
]
"xenial", "yacht", "zodiac", "abyss", "beacon", "canyon", "dagger", "eagle",
"fable", "glacier", "haven", "inlet", "journey", "knight", "lake", "manor",
"nucleus", "oracle", "passage", "quarantine", "realm", "shelter", "tavern", "urchin",
"vault", "wagon", "xeric", "yonder", "zenith", "aisle", "bower", "cadence",
"daemon", "equine", "feather", "grin", "horizon", "iris", "jade", "knoll",
"legacy", "marble", "noble", "orient", "palace", "quake", "ridge", "spring",
"throne", "unity", "vortex", "wonder", "xerox", "yield", "zephyr", "ambush",
"beacon", "caravan", "diamond", "eclipse", "falcon", "gazer", "hero", "icon",
"jinx", "karma", "legacy", "manor", "never", "opal", "present", "quilted",
"raven", "secret", "temple", "unison", "virgin", "whisper", "xenial", "young",
"zealous", "artist", "beauty", "clear", "divine", "eighth", "forge", "grace",
"hidden", "inspire", "justice", "kindle", "learn", "mystic", "nature", "oracle",
"peace", "quiet", "realize", "sacred", "trust", "unseen", "virtue", "wealth",
"xanadu", "yearn", "zest",

# Ensure we have enough unique words for good randomness
# If list is too short, extend it with more common words
if len(RECOVERY_WORDS) < 256:
    # Add more common words to reach minimum threshold
    RECOVERY_WORDS.extend([
        "cluster", "clutch", "coach", "coast", "cobalt", "cobra", "cocoa", "code",
        "codex", "coffe", "coil", "coin", "coke", "cold", "collar", "comet",
        "comma", "commit", "common", "compart", "compel", "comply", "compost", "compound",
        "compute", "comrade", "conceal", "concede", "conceit", "conceive", "concern", "concert",
        "concise", "conclave", "conclude", "concrete", "condemn", "condense", "condiment", "condition",
        "conduct", "conduit", "cone", "confer", "confess", "confide", "confine", "confirm",
        "conflict", "conform", "confound", "confront", "confuse", "congeal", "congest", "conglomerate",
        "congo", "congratulate", "congregate", "congress", "congruent", "conic", "conifer", "conjecture",
        "conjoin", "conjoint", "conjugal", "conjugate", "conjunction", "conjure", "connect", "conquer",
        "conquest", "consanguine", "conscience", "conscious", "consecrate", "consecutive", "consensus", "consent",
        "consequence", "consequent", "conserve", "consider", "consign", "consist", "console", "consolidate",
        "consonant", "consort", "consortium", "conspicuous", "conspiracy", "conspirator", "constable", "constabulary",
        "constancy", "constant", "constellation", "consternation", "constipate", "constituency", "constituent", "constitute",
        "constitution", "constrain", "constraint", "constrict", "construct", "construction", "construe", "consul",
        "consulate", "consult", "consume", "consummate", "consumption", "contact", "contagion", "contagious",
        "contain", "contaminate", "contemn", "contemplate", "contemporary", "contempt", "contemptible", "contemptuous",
        "contend", "content", "contention", "contentious", "contest", "context", "contiguity", "contiguous",
        "continence", "continent", "continental", "contingency", "contingent", "continual", "continuance", "continuation",
    ])

# Remove duplicates and keep a reasonable size
RECOVERY_WORDS = list(set(RECOVERY_WORDS))[:512]  # Use up to 512 unique words


def generate_recovery_phrase(word_count: int = 12) -> str:
    """
    Generate a recovery phrase for account recovery.
    
    Args:
        word_count: Number of words (default: 12, options: 12, 15, 18, 21, 24)
    
    Returns:
        str: Space-separated recovery phrase
    
    Example:
        phrase = generate_recovery_phrase()
        # Returns: "apple banana cherry dragon elephant forest galaxy harbor island jungle kingdom lighthouse"
    """
    
    if word_count not in [12, 15, 18, 21, 24]:
        word_count = 12
    
    selected_words = random.sample(RECOVERY_WORDS, word_count)
    return " ".join(selected_words)


def validate_recovery_phrase(phrase: str, word_count: int = 12) -> tuple:
    """
    Validate a recovery phrase format.
    
    Args:
        phrase: Recovery phrase to validate
        word_count: Expected word count (default: 12)
    
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    
    words = phrase.strip().split()
    
    if len(words) != word_count:
        return False, f"Recovery phrase must have {word_count} words (found {len(words)})"
    
    # Check all words are valid
    for word in words:
        if word.lower() not in [w.lower() for w in RECOVERY_WORDS]:
            return False, f"Invalid word in recovery phrase: '{word}'"
    
    return True, "Recovery phrase is valid"


def get_recovery_words_for_autocomplete(prefix: str = "") -> List[str]:
    """
    Get recovery words matching a prefix (for autocomplete).
    
    Args:
        prefix: Word prefix to match
    
    Returns:
        list: Matching words
    """
    
    if not prefix:
        return []
    
    prefix_lower = prefix.lower()
    return [word for word in RECOVERY_WORDS if word.lower().startswith(prefix_lower)]


if __name__ == "__main__":
    # Test recovery phrase generation
    print("🔐 Recovery Phrase Generator Test\n")
    
    phrase = generate_recovery_phrase(12)
    print(f"Generated 12-word phrase: {phrase}\n")
    
    phrase_24 = generate_recovery_phrase(24)
    print(f"Generated 24-word phrase: {phrase_24}\n")
    
    # Test validation
    is_valid, msg = validate_recovery_phrase(phrase, 12)
    print(f"Validation: {msg}\n")
    
    # Test autocomplete
    matches = get_recovery_words_for_autocomplete("app")
    print(f"Words starting with 'app': {matches}")
