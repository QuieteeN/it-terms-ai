
# backend/core/constants.py

# Supported explanation languages
LANGUAGES: dict[str, str] = {
    "ru": "Русский",
}

# Quality thresholds (scale: 0-10)

# Minimum acceptable explanation quality
CRITIC_PASS_THRESHOLD: float = 7.0

# Adaptive editing thresholds for Supervisor
ADAPTIVE_BUDGET_LOW: float = 4.0
ADAPTIVE_BUDGET_MID: float = 7.0
