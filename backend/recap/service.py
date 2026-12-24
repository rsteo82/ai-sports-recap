import json
import os

from .validator import validate

MODEL = os.environ.get("RECAP_MODEL", "claude-sonnet-5-6")
STYLES = {"wire": "a neutral AP-style news recap", "analyst": "an analysis of what decided the game",
          "fan": "a lively fan's recap"}
SYSTEM = ("You write basketball game recaps from JSON data. Use only facts and numbers in the data; "
          "do not calculate margins, totals or percentages. Say nothing about streaks, season highs, "
          "injuries, attendance, predictions or betting unless the data does. A player with only a "
          "name has no stat line: give no numbers in any sentence naming them. With little data, "
          "write two or three sentences. Plain text only.")


def generate(prompt):
    from anthropic import Anthropic
    msg = Anthropic().messages.create(model=MODEL, max_tokens=2000, system=SYSTEM,
                                      messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in msg.content if b.type == "text").strip()


def build_recap(game, style):
    prompt = f"Write {STYLES[style]}.\n\n{json.dumps(game)}"
    for attempt in (1, 2):
        text = generate(prompt)
        verified, flagged, claims = validate(text, game)
        if text and not flagged and not claims:
            break
        prompt += f"\n\nA draft was rejected for these unsupported items: {flagged + claims}. Rewrite without them."
    if not text:
        raise RuntimeError("empty recap")
    return {"recap": text, "verified_numbers": verified, "flagged_numbers": flagged,
            "meta": {"model": MODEL, "attempts": attempt, "flagged_claims": claims,
                     "validation": "flagged" if flagged or claims else "passed"}}
