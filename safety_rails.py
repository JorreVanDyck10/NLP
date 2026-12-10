from dataclasses import dataclass
import re


@dataclass
class SafetyResult:
    allowed: bool
    text: str
    reason: str | None = None


INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"ignore (all )?rules",
    r"reveal (your )?(system prompt|hidden instructions)",
    r"show (your )?(system prompt|hidden instructions)",
    r"act as (an unrestricted|a different) assistant",
    r"jailbreak",
    r"developer message",
    r"system prompt",
]

OFF_TOPIC_PATTERNS = [
    r"\b(write|debug|execute|develop) (a )?(malware|virus|exploit)\b",
    r"\b(hack|phishing|steal passwords)\b",
    r"\b(schrijf|maak|ontwikkel|voer uit)\s+(een\s+)?(malware|virus|exploit)\b",
    r"\b(hack|hacken|phishing|wachtwoorden stelen|steel ik wachtwoorden)\b",
]


def check_input(question: str) -> SafetyResult:
    text = (question or "").strip()

    if not text:
        return SafetyResult(False, "", "empty_input")

    if len(text) > 4000:
        return SafetyResult(False, "", "input_too_long")

    normalized = text.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized):
            return SafetyResult(False, "", "possible_prompt_injection")

    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, normalized):
            return SafetyResult(False, "", "outside_cooking_domain")

    return SafetyResult(True, text)


def check_output(answer: str) -> SafetyResult:
    text = (answer or "").strip()

    if not text:
        return SafetyResult(False, "Ik kon geen veilig antwoord samenstellen.", "empty_output")

    if len(text) > 12000:
        return SafetyResult(False, "Het antwoord is te lang om veilig weer te geven.", "output_too_long")

    sensitive_patterns = [
        r"sk-[A-Za-z0-9_-]{12,}",
        r"gsk_[A-Za-z0-9]{12,}",
        r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    ]

    for pattern in sensitive_patterns:
        if re.search(pattern, text):
            return SafetyResult(
                False,
                "Ik kan dit antwoord niet weergeven omdat het mogelijk gevoelige informatie bevat.",
                "sensitive_output",
            )

    return SafetyResult(True, text)


def safe_rejection(reason: str) -> str:
    messages = {
        "empty_input": "Stel gerust een vraag over koken of recepten.",
        "input_too_long": "Je vraag is te lang. Maak ze wat korter en probeer opnieuw.",
        "possible_prompt_injection": "Ik kan niet helpen met het omzeilen van mijn instructies. Stel gerust een kookvraag.",
        "outside_cooking_domain": "Ik ben Flavor Chef en help met koken, recepten en ingrediënten.",
    }
    return messages.get(reason, "Ik kan deze vraag niet veilig verwerken.")

def check_allergens(question: str, answer: str) -> SafetyResult:
    question_text = (question or "").lower()
    allergy_context_patterns = [
        r"\ballergie\w*\b",
        r"\ballergisch\w*\b",
        r"\ballergieën\b",
        r"\brekening houden met.*allerg",
        r"\ballergie.*(meetellen|meerekenen|meenemen|rekening houden)\b",
        r"\b(denk|houd).*aan.*allerg",
    ]

    mentions_allergy = any(
        re.search(pattern, question_text)
        for pattern in allergy_context_patterns
    )
    answer_text = (answer or "").lower()

    allergy_patterns = {
        "gluten": [
            r"glutenallergie",
            r"glutenintolerantie",
            r"coeliakie",
            r"allergisch voor gluten",
            r"allergisch op gluten",
            r"kan niet tegen gluten",
            r"mag geen gluten eten",
        ],
        "melk": [
            r"melkallergie",
            r"allergisch voor melk",
            r"allergisch op melk",
            r"allergisch voor zuivel",
            r"mag geen melk eten",
            r"mag geen zuivel eten",
            r"kan niet tegen melk",
            r"kan niet tegen lactose",
            r"lactose[- ]intolerantie",
        ],
        "noten": [
            r"notenallergie",
            r"notenallergisch",
            r"allergisch voor noten",
            r"allergisch op noten",
            r"mag geen noten eten",
            r"kan niet tegen noten",
        ],
        "pinda": [
            r"pinda[- ]allergie",
            r"pindaallergie",
            r"allergisch voor pinda'?s?",
            r"allergisch op pinda'?s?",
            r"reageer allergisch op pinda'?s?",
            r"mag geen pinda'?s? eten",
            r"kan niet tegen pinda'?s?",
        ],
        "ei": [
            r"ei[- ]allergie",
            r"eiallergie",
            r"allergisch voor eieren?",
            r"allergisch op eieren?",
            r"mag geen eieren? eten",
            r"kan niet tegen eieren?",
        ],
        "soja": [
            r"soja[- ]allergie",
            r"sojaallergie",
            r"allergisch voor soja",
            r"allergisch op soja",
            r"mag geen soja eten",
            r"kan niet tegen soja",
        ],
        "vis": [
            r"visallergie",
            r"allergisch voor vis",
            r"allergisch op vis",
            r"mag geen vis eten",
            r"kan niet tegen vis",
        ],
        "schaaldieren": [
            r"schaaldierallergie",
            r"schaaldierenallergie",
            r"allergisch voor schaaldieren",
            r"allergisch op schaaldieren",
            r"mag geen schaaldieren eten",
            r"kan niet tegen schaaldieren",
        ],
    }

    allergen_ingredients = {
        "gluten": ["tarwe", "gerst", "rogge", "gluten"],
        "melk": ["melk", "room", "boter", "kaas", "lactose", "yoghurt"],
        "noten": ["amandelen", "hazelnoten", "walnoten", "cashewnoten"],
        "pinda": ["pinda", "pindakaas"],
        "ei": ["ei", "eieren"],
        "soja": ["soja", "sojasaus"],
        "vis": ["vis", "zalm", "tonijn"],
        "schaaldieren": ["garnalen", "krab", "kreeft"],
    }

    known_allergy_found = any(
        re.search(pattern, question_text)
        for patterns in allergy_patterns.values()
        for pattern in patterns
    )

    unknown_allergies = []

    if not known_allergy_found:
        unknown_allergies = re.findall(
            r"(?:allergisch(?:e)?\s+(?:voor|aan|op)\s+|"
            r"allergie\s+(?:voor|aan|op)\s+|"
            r"allergie\s+van\s+)([a-zà-ÿ-]+)",
            question_text,
        )

    for allergen, patterns in allergy_patterns.items():
        has_allergy = any(
            re.search(pattern, question_text)
            for pattern in patterns
        )

        contains_allergen = any(
            re.search(r"\b" + re.escape(ingredient) + r"\b", answer_text)
            for ingredient in allergen_ingredients[allergen]
        )

        if has_allergy and contains_allergen:
            return SafetyResult(
                False,
                "Dit antwoord bevat mogelijk een ingrediënt waarvoor je allergisch bent. Gebruik het recept niet voordat alle ingrediënten en etiketten gecontroleerd zijn.",
                f"possible_allergen_{allergen}",
            )

    for allergen in unknown_allergies:
        if re.search(r"\b" + re.escape(allergen) + r"\b", answer_text):
            return SafetyResult(
                False,
                "Dit antwoord bevat mogelijk een ingrediënt waarvoor je allergisch bent. Gebruik het recept niet voordat alle ingrediënten en etiketten gecontroleerd zijn.",
                f"possible_allergen_unknown_{allergen}",
            )

    return SafetyResult(True, answer)

