# AI Sports Recap
An NBA recap writer (Django REST + React + Claude) whose guardrails are in code, not just the prompt.

## Guardrails
- Every number in a recap (digits or words up to ninety-nine) must exist in the input.
- A failed draft is regenerated once; a second failure is returned with the items flagged.
- Unsupported claims (season-high, injuries, streaks, betting terms) are flagged.
- A player listed with no stat line cannot share a sentence with a number.

## Run
    cd backend && pip install -r requirements.txt
    export ANTHROPIC_API_KEY=...
    python manage.py runserver
    # second terminal
    cd frontend && npm install && npm run dev

Tests: `cd backend && python manage.py test recap`

## API
`POST /api/recap/` with `{"game": {"teams": [...]}, "style": "wire|fan|analyst"}` returns
`{recap, verified_numbers, flagged_numbers, meta}`. Numbers are returned as written in the recap;
`meta.flagged_claims` lists unsupported wording. Bad input is 400; a model failure is 502.
See `backend/recap/fixtures/` for the game shape.

## Control cases
| Sample | Expected | Live result |
|---|---|---|
| Full box score | passes | not yet run |
| Final score only | short, no padding | not yet run |
| Missing star line | no numbers for Andre Cole | not yet run |

## Limits
- The check proves a number is in the input, not that it is attached to the right player, team or stat.
- Lone "one" counts as a number, so ordinary wording can be flagged.
- The no-line rule matches by last name; a pronoun in the next sentence gets past it.
- Claim detection is a fixed word list.

## Screenshots
_To add: clean pass, flagged recap._
![Final score only](image.png)
![Missing Star Line](image-1.png)
![Full Box score](image-2.png)
