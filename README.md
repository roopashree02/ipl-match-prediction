# 🏏 IPL Match Prediction & Live Score System

This project is a full-stack web application that predicts IPL match outcomes using Machine Learning and displays real-time match data including live scores, previous matches, and upcoming fixtures.

## 🚀 Features
- Predict IPL match winner using Machine Learning (XGBoost)
- Display live match scores
- Show previous matches
- Show upcoming matches
- Display win probability
- Interactive user interface

## 🧠 Technologies Used
- Frontend: React.js  
- Backend: Flask (Python)  
- Machine Learning: XGBoost  
- Libraries: Pandas, NumPy, Scikit-learn  
- API: CricAPI  

## 📁 Project Structure
```
ipl-match-prediction-system/
│
├── backend/
│   ├── app.py
│   ├── predict.py
│   ├── train_model.py
│   ├── requirements.txt
│   └── model/
│
├── frontend/
│   ├── src/
│   ├── package.json
│
└── README.md
```

## ⚙️ Setup Instructions

### 🔧 Backend Setup
```
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
brew install libomp   # Only for macOS
python app.py
```

Backend runs at: http://127.0.0.1:5000

### 💻 Frontend Setup
```
cd frontend
npm install
npm start
```

Frontend runs at: http://localhost:3000

## 🔗 API Endpoints
- /predict → Predict match winner  
- /live-score → Live match data  
- /previous-matches → Last 2 matches  
- /upcoming-matches → Next 3 matches  

## 📊 Output
- Predicted winner with probability  
- Live match score  
- Previous matches  
- Upcoming matches  

## ⚠️ Limitations
- Prediction accuracy around 50–60%  
- Depends on external API  
- No player-level analysis  

## 🔮 Future Scope
- Improve accuracy  
- Add player analysis  
- Deploy on cloud  

## 👨‍💻 Author
Roopashree B R
