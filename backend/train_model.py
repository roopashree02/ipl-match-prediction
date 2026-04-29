import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
import joblib
import os

# Load dataset
data = pd.read_csv("../dataset/matches.csv")

print("Dataset Loaded Successfully")

# Select useful columns
data = data[
    [
        'team1',
        'team2',
        'city',
        'toss_winner',
        'toss_decision',
        'venue',
        'season',
        'winner',
        'date'
    ]
]

# Remove missing values
data.dropna(inplace=True)

# Convert date column
data['date'] = pd.to_datetime(data['date'])

# Standardize old team names
team_replacements = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings'
}

for col in ['team1', 'team2', 'toss_winner', 'winner']:
    data[col] = data[col].replace(team_replacements)

# Keep only modern IPL teams
valid_teams = [
    'Mumbai Indians',
    'Chennai Super Kings',
    'Royal Challengers Bangalore',
    'Kolkata Knight Riders',
    'Delhi Capitals',
    'Punjab Kings',
    'Rajasthan Royals',
    'Sunrisers Hyderabad',
    'Lucknow Super Giants',
    'Gujarat Titans'
]

data = data[
    data['team1'].isin(valid_teams) &
    data['team2'].isin(valid_teams) &
    data['winner'].isin(valid_teams)
]

print("Old teams cleaned successfully")

# Sort by date for recent form calculation
data = data.sort_values('date')

# ----------------------------------
# Feature Engineering: Recent Form
# ----------------------------------

def recent_form(team, current_date, full_data):
    previous_matches = full_data[
        (
            (
                (full_data['team1'] == team) |
                (full_data['team2'] == team)
            ) &
            (full_data['date'] < current_date)
        )
    ].tail(5)

    wins = (previous_matches['winner'] == team).sum()
    return wins


print("Calculating Recent Form Features...")

data['team1_recent_form'] = data.apply(
    lambda row: recent_form(
        row['team1'],
        row['date'],
        data
    ),
    axis=1
)

data['team2_recent_form'] = data.apply(
    lambda row: recent_form(
        row['team2'],
        row['date'],
        data
    ),
    axis=1
)

print("Recent Form Features Added")

# ----------------------------------
# Label Encoding
# ----------------------------------

label_encoders = {}

columns_to_encode = [
    'team1',
    'team2',
    'city',
    'toss_winner',
    'toss_decision',
    'venue',
    'season',
    'winner'
]

for column in columns_to_encode:
    le = LabelEncoder()
    data[column] = le.fit_transform(data[column].astype(str))
    label_encoders[column] = le

# ----------------------------------
# Features and Target
# ----------------------------------

X = data[
    [
        'team1',
        'team2',
        'city',
        'toss_winner',
        'toss_decision',
        'venue',
        'season',
        'team1_recent_form',
        'team2_recent_form'
    ]
]

y = data['winner']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# XGBoost model
model = XGBClassifier(
    n_estimators=400,
    max_depth=8,
    learning_rate=0.05,
    random_state=42
)

print("Training Model...")

model.fit(X_train, y_train)

# Accuracy
accuracy = model.score(X_test, y_test)

print(f"\nImproved Accuracy: {accuracy * 100:.2f}%")

# Save model
os.makedirs("../model", exist_ok=True)

joblib.dump(model, "../model/match_predictor.pkl")
joblib.dump(label_encoders, "../model/label_encoders.pkl")

print("\nModel Saved Successfully")
print("Label Encoders Saved Successfully")