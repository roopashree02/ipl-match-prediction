from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd

app = Flask(__name__)
CORS(app)

# Load model and encoders
model = joblib.load("../model/match_predictor.pkl")
label_encoders = joblib.load("../model/label_encoders.pkl")


@app.route("/")
def home():
    return "IPL Match Prediction API Running Successfully"


@app.route("/predict", methods=["POST"])
def predict():

    data = request.json

    team1 = data["team1"]
    team2 = data["team2"]
    city = data["city"]
    toss_winner = data["toss_winner"]
    toss_decision = data["toss_decision"]
    venue = data["venue"]
    season = data["season"]
    team1_recent_form = int(data["team1_recent_form"])
    team2_recent_form = int(data["team2_recent_form"])

    # Encode input
    input_data = pd.DataFrame({
        'team1': [label_encoders['team1'].transform([team1])[0]],
        'team2': [label_encoders['team2'].transform([team2])[0]],
        'city': [label_encoders['city'].transform([city])[0]],
        'toss_winner': [label_encoders['toss_winner'].transform([toss_winner])[0]],
        'toss_decision': [label_encoders['toss_decision'].transform([toss_decision])[0]],
        'venue': [label_encoders['venue'].transform([venue])[0]],
        'season': [label_encoders['season'].transform([season])[0]],
        'team1_recent_form': [team1_recent_form],
        'team2_recent_form': [team2_recent_form]
    })

    # ML prediction
    prediction = model.predict_proba(input_data)[0]

    team1_score = prediction[
        label_encoders['winner'].transform([team1])[0]
    ] * 100

    team2_score = prediction[
        label_encoders['winner'].transform([team2])[0]
    ] * 100

    # Rule-based bonus
    team1_score += team1_recent_form * 2
    team2_score += team2_recent_form * 2

    if toss_winner == team1:
        team1_score += 5
    else:
        team2_score += 5

    # Normalize
    total = team1_score + team2_score

    team1_final = float(round((team1_score / total) * 100, 2))
    team2_final = float(round((team2_score / total) * 100, 2))

    winner = team1 if team1_final > team2_final else team2

    return jsonify({
        "team1": team1,
        "team2": team2,
        "team1_win_probability": team1_final,
        "team2_win_probability": team2_final,
        "predicted_winner": winner
    })

@app.route("/live-score", methods=["GET"])
def live_score():
    import requests

    API_KEY = "f51ea276-71bd-4043-a454-159d25245fb3"

    url = f"https://api.cricapi.com/v1/currentMatches?apikey={API_KEY}&offset=0"

    response = requests.get(url)
    data = response.json()

    if data["status"] != "success":
        return jsonify({
            "message": "No live IPL match available"
        })

    matches = data["data"]

    for match in matches:
        if "Indian Premier League" in match.get("name", ""):

            # Only truly live matches
            if "won" in match.get("status", "").lower():
                continue

            live_match = {
                "match_name": match.get("name"),
                "status": match.get("status"),
                "venue": match.get("venue"),
                "date": match.get("date"),
                "teams": match.get("teams"),
                "score": []
            }

            if "score" in match and match["score"]:
                for s in match["score"]:
                    live_match["score"].append({
                        "inning": s.get("inning"),
                        "runs": s.get("r"),
                        "wickets": s.get("w"),
                        "overs": s.get("o")
                    })

            return jsonify(live_match)

    return jsonify({
        "message": "No live IPL match available right now"
    })

@app.route("/upcoming-matches", methods=["GET"])
def upcoming_matches():
    import requests
    from datetime import datetime

    API_KEY = "f51ea276-71bd-4043-a454-159d25245fb3"

    url = f"https://api.cricapi.com/v1/cricScore?apikey={API_KEY}"

    response = requests.get(url)
    data = response.json()

    if data["status"] != "success":
        return jsonify({
            "error": "Unable to fetch upcoming matches"
        })

    upcoming = []
    now = datetime.utcnow()

    for match in data["data"]:
        if "Indian Premier League" in match.get("series", ""):

            match_date = match.get("dateTimeGMT", "")

            if not match_date:
                continue

            try:
                match_datetime = datetime.strptime(
                    match_date,
                    "%Y-%m-%dT%H:%M:%S"
                )
            except:
                continue

            # Only FUTURE matches
            if match_datetime > now:
                upcoming.append({
                    "match_name": match.get("t1", "") + " vs " + match.get("t2", ""),
                    "date": match_date,
                    "venue": match.get("venue", ""),
                    "status": match.get("status", "Upcoming")
                })

    # Sort nearest upcoming first
    upcoming = sorted(
        upcoming,
        key=lambda x: x["date"]
    )

    return jsonify(upcoming[:3])


@app.route("/previous-matches", methods=["GET"])
def previous_matches():
    import requests
    from datetime import datetime

    API_KEY = "f51ea276-71bd-4043-a454-159d25245fb3"

    url = f"https://api.cricapi.com/v1/cricScore?apikey={API_KEY}"

    response = requests.get(url)

    try:
        data = response.json()
    except:
        return jsonify({
            "error": "CricAPI response invalid"
        })

    if data.get("status") != "success":
        return jsonify({
            "error": "Unable to fetch previous matches"
        })

    previous = []
    now = datetime.utcnow()

    for match in data["data"]:
        if "Indian Premier League" in match.get("series", ""):

            match_date = match.get("dateTimeGMT", "")
            status = match.get("status", "")

            if not match_date:
                continue

            try:
                match_datetime = datetime.strptime(
                    match_date,
                    "%Y-%m-%dT%H:%M:%S"
                )
            except:
                continue

            # Only completed matches
            if match_datetime < now and "won" in status.lower():
                previous.append({
                    "match_name": match.get("t1", "") + " vs " + match.get("t2", ""),
                    "date": match_date,
                    "status": status
                })

    # Sort by latest completed first
    previous = sorted(
        previous,
        key=lambda x: x["date"],
        reverse=True
    )

    # Take only latest 2
    return jsonify(previous[:2])


if __name__ == "__main__":
    app.run(debug=True)