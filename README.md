# ⚽ SoccerData Analytics Platform

A comprehensive football analytics dashboard built with Streamlit, featuring advanced visualizations and statistical analysis of the 2022 FIFA World Cup Qatar.

## 🎯 Features

### 🤼‍♂️ Team Analysis
- **Passing Networks**: Visualize team formation and passing patterns
- **Passing Plots**: Analyze completed vs incomplete passes
- **Shot Analysis**: Track passes leading to shots and goals
- **Pass Flow Maps**: Understand team movement and ball distribution

### 🏃‍♂️ Player Comparison
Compare players across multiple categories:
- **Goalkeeping**: Save%, PostShotxG, defensive actions
- **Defensive Actions**: Tackles, interceptions, blocks, recoveries
- **Passing**: Assists, xA, progressive passes, key passes
- **Shooting**: Goals, xG, shot accuracy, shot efficiency
- **Possession**: Touches, carries, dribbles, progressive actions

Visualization options:
- Radar Charts
- Pizza Charts
- Interactive Data Tables

### 🥅 Expected Goals (xG) Model
- Shot quality analysis with xG metrics
- Visual shot maps with goal outcomes
- Player performance vs expected performance
- Detailed shot statistics


### Data Sources

This application uses **StatsBomb's open data** for the 2022 FIFA World Cup Qatar.

**Data includes:**
- 64 World Cup matches with complete event data
- Match-level statistics
- Event-level data (passes, shots, tackles, etc.)
- Player positions and formations
- Expected goals (xG) calculations


## 📖 Usage

1. **Login**: Enter your credentials on the login page
2. **Navigate**: Use the sidebar to access different analysis pages:
   - 🤼‍♂️ Team Analysis
   - 🏃‍♂️ Player Comparison
   - 🥅 xG Model
3. **Select Data**: Choose matches, teams, and players from dropdown menus
4. **Explore**: Interactive visualizations update automatically
5. **Compare**: Use comparison tools to analyze multiple players side-by-side


### Example Workflows

#### Analyzing a Specific Match
1. Go to Team Analysis
2. Select match from dropdown (e.g., "Argentina VS France - Final")
3. Choose "Home Team" or "Away Team" tab
4. Explore passing networks, pass plots, and flow maps

#### Comparing Two Players
1. Go to Player Comparison
2. Select category (Goalkeeping, Defensive Actions, Passing, Shooting, or Possession)
3. Choose two teams and players
4. Select visualization type (Radar or Pizza chart)
5. View detailed statistics in the data table

#### Analyzing Shot Quality
1. Go to xG Model
2. Select match and team
3. Choose player
4. View shot map with xG values
5. Analyze goals vs expected goals


## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualizations**: 
  - Plotly (interactive charts)
  - Matplotlib & Seaborn (static plots)
  - mplsoccer (football-specific visualizations)
- **Statistics**: statsmodels (xG modeling)
- **Authentication**: streamlit-authenticator
- **UI Components**: streamlit-option-menu, st-aggrid


## 📁 Project Structure

```
SoccerData-Platform/
├── pages/                          # Multi-page app sections
│   ├── 1_🤼‍♂️_Team_Analysis.py
│   ├── 2_🏃‍♂️_Player_Comparison.py
│   └── 3_🥅_xG_Model.py
├── Data/                           # Dataset directory
│   ├── World Cup Qatar 2022/      # Match and event data
│   └── *.xlsx                      # Statistical data files
├── scripts/                        # Analysis scripts (optional)
│   └── xGModel.py         # xG model training
├── README.md                       # Project documentation
└── Home.py                         # Main application entry