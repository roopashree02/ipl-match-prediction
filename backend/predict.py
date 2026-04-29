import joblib
import pandas as pd

# Load saved model and encoders
model = joblib.load("../model/match_predictor.pkl")
label_encoders = joblib.load("../model/label_encoders.pkl")

# -----------------------------
# Manual Input Example
# -----------------------------

team1 = "Royal Challengers Bangalore"
team2 = "Chennai Super Kings"
city = "Bangalore"
toss_winner = "Royal Challengers Bangalore"
toss_decision = "field"
venue = "M Chinnaswamy Stadium"
season = "2024"

# Example recent form scores (out of last 5 matches)
team1_recent_form = 4
team2_recent_form = 2

# -----------------------------
# Encode Input Data
# -----------------------------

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

# -----------------------------
# ML Prediction
# -----------------------------

prediction = model.predict_proba(input_data)[0]

team_names = label_encoders['winner'].classes_

print("\n=== ML Prediction ===")

for i, prob in enumerate(prediction):
    print(f"{team_names[i]} : {prob * 100:.2f}%")

# -----------------------------
# Rule-Based Strength Logic
# -----------------------------

print("\n=== Final Winning Confidence ===")

team1_score = prediction[
    label_encoders['winner'].transform([team1])[0]
] * 100

team2_score = prediction[
    label_encoders['winner'].transform([team2])[0]
] * 100

# Add recent form bonus
team1_score += team1_recent_form * 2
team2_score += team2_recent_form * 2

# Toss winner bonus
if toss_winner == team1:
    team1_score += 5
else:
    team2_score += 5

# Normalize
total = team1_score + team2_score

team1_final = (team1_score / total) * 100
team2_final = (team2_score / total) * 100

print(f"{team1} → {team1_final:.2f}%")
print(f"{team2} → {team2_final:.2f}%")

if team1_final > team2_final:
    print(f"\nPredicted Winner → {team1}")
else:
    print(f"\nPredicted Winner → {team2}")