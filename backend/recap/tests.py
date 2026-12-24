import json
from pathlib import Path
from unittest.mock import patch

from django.test import SimpleTestCase

from .validator import validate

FIX = Path(__file__).parent / "fixtures"
load = lambda n: json.loads((FIX / f"{n}.json").read_text())


class ValidatorTests(SimpleTestCase):
    def test_clean_recap_passes(self):
        text = "Harbor City won 112-104. Marcus Bell had thirty-one points and hit a three-pointer in Q4."
        self.assertEqual(validate(text, load("normal"))[1:], ([], []))

    def test_invented_numbers_and_claims(self):
        _, flagged, claims = validate("They won by 8 with a season-high forty.", load("normal"))
        self.assertEqual((flagged, claims), (["8", "forty"], ["season-high"]))

    def test_missing_star_line(self):
        _, flagged, _ = validate("Andre Cole added 31 points.", load("trap"))
        self.assertEqual(flagged, ["31"])


class ApiTests(SimpleTestCase):
    def post(self, game):
        return self.client.post("/api/recap/", {"game": game, "style": "wire"}, content_type="application/json")

    def test_bad_periods_is_400(self):
        game = load("normal")
        game["teams"][0]["score"] = 1
        self.assertEqual(self.post(game).status_code, 400)

    @patch("recap.service.generate", return_value="The final was 99-1.")
    def test_retries_once_then_flags(self, gen):
        body = self.post(load("blowout")).json()
        self.assertEqual((gen.call_count, body["meta"]["attempts"]), (2, 2))
        self.assertEqual(body["flagged_numbers"], ["99", "1"])
