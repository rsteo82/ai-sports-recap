from rest_framework import serializers as s


class Player(s.Serializer):
    name = s.CharField(max_length=60)

    def to_internal_value(self, data):
        # Stat keys are open (pts, reb, ...), so keep whatever was given.
        name = super().to_internal_value(data)["name"]
        stats = {k: v for k, v in data.items() if k != "name"}
        if any(type(v) not in (int, float) or v < 0 for v in stats.values()):
            raise s.ValidationError({name: "Stats must be non-negative numbers."})
        return {"name": name, **stats}


class Count(s.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:  # rejects "112", 112.0 and true
            raise s.ValidationError("Must be an integer.")
        return super().to_internal_value(data)


class Team(s.Serializer):
    name = s.CharField(max_length=60)
    score = Count(min_value=0)
    periods = s.ListField(child=Count(min_value=0), required=False)
    stats = s.DictField(child=s.FloatField(min_value=0), required=False)
    players = Player(many=True, required=False)

    def validate(self, team):
        if team.get("periods") and sum(team["periods"]) != team["score"]:
            raise s.ValidationError({"periods": "Period scores must sum to the final score."})
        return team


class Game(s.Serializer):
    teams = Team(many=True)

    def validate_teams(self, teams):
        if len(teams) != 2:
            raise s.ValidationError("Exactly two teams are required.")
        return teams


class RecapRequest(s.Serializer):
    game = Game()
    style = s.ChoiceField(choices=["wire", "fan", "analyst"])
