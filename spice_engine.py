import pandas as pd
import json
import os

# Config
DATA_PATH = 'model_ready_data.csv'
BATTING_2026 = 'batting_data.csv'
BOWLING_2026 = 'bowling_data.csv'
README_PATH = 'ipl_json/README.txt'
OUTPUT_DIR = 'spicy_match_data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 2017 Sample Prices (for historical "taane")
AUCTION_HISTORY = {
    "Virat Kohli": 15.0, "MS Dhoni": 12.5, "Ben Stokes": 14.5, 
    "TS Mills": 12.0, "Rashid Khan": 4.0, "Abhishek Sharma": 0.20
}

def clean_nan(obj):
    if isinstance(obj, float) and (obj != obj): return 0
    if isinstance(obj, dict): return {k: clean_nan(v) for k, v in obj.items()}
    if isinstance(obj, list): return [clean_nan(x) for x in obj]
    return obj

def get_taane(player, impact, runs, price=None):
    if player == "Virat Kohli" and impact < 300:
        return "Legacy can't bat for you every season. 15Cr for consistency, or just the brand?"
    if price and price > 10 and impact < 200:
        return f"Auction robbery in progress. ₹{price}Cr for a spectator view from the crease."
    if impact > 500:
        return "Actually playing like they own the franchise. Everyone else is just an intern."
    if runs > 400 and impact < 300:
        return "Stat padding masterclass. Plenty of runs, zero match impact. Google Cap contender."
    return "Just another name in the spreadsheet."

def get_team_short(full_name):
    mapping = {
        "Mumbai Indians": "MI",
        "Chennai Super Kings": "CSK",
        "Royal Challengers Bengaluru": "RCB",
        "Royal Challengers Bangalore": "RCB",
        "Kolkata Knight Riders": "KKR",
        "Gujarat Titans": "GT",
        "Lucknow Super Giants": "LSG",
        "Rajasthan Royals": "RR",
        "Delhi Capitals": "DC",
        "Sunrisers Hyderabad": "SRH",
        "Punjab Kings": "PBKS"
    }
    return mapping.get(full_name, full_name[:3].upper())

def get_recent_matches():
    matches = []
    try:
        with open(README_PATH, 'r') as f:
            lines = f.readlines()
            for line in lines:
                if ' - club - IPL - male - ' in line:
                    parts = line.strip().split(' - ')
                    date = parts[0]
                    teams = parts[-1].split(' vs ')
                    matches.append({
                        "date": date,
                        "t1": get_team_short(teams[0]),
                        "t2": get_team_short(teams[1]),
                        "full_t1": teams[0],
                        "full_t2": teams[1]
                    })
    except Exception as e:
        print(f"Error reading matches: {e}")
    return matches[:10]

def process_spice():
    print("🌶️  Igniting MASTER BRIDGE ENGINE (Historical + 2026)...")
    
    # 1. Historical Analysis
    df = pd.read_csv(DATA_PATH)
    df['ball_runs'] = df.groupby(['venue', 'innings', 'batting_team'])['innings_runs_so_far'].diff().fillna(0)
    
    # 2. 2026 Live Standings (Ingesting User's CSVs)
    bat_2026 = pd.read_csv(BATTING_2026)
    bowl_2026 = pd.read_csv(BOWLING_2026)
    
    # 3. Clutch Gods (High pressure performance)
    clutch_df = df[df['batter_pressure_score'] > 1.3].groupby('batter').agg({
        'ball_runs': 'sum',
        'batter_pressure_score': 'mean'
    }).rename(columns={'ball_runs': 'clutch_runs', 'batter_pressure_score': 'clutch_pressure'}).reset_index()
    
    clutch_gods = clutch_df.sort_values(by='clutch_runs', ascending=False).head(15).to_dict(orient='records')

    # 4. Market Intelligence (Spice Engine)
    player_impact = df.groupby('batter').agg({'ball_runs': 'sum', 'batter_pressure_score': 'mean'}).reset_index()
    player_impact['price'] = player_impact['batter'].map(AUCTION_HISTORY).fillna(1.0)
    player_impact['vpi'] = (player_impact['ball_runs'] * player_impact['batter_pressure_score']) / player_impact['price']
    
    market_taane = []
    for _, p in player_impact.sort_values(by='vpi', ascending=False).head(10).iterrows():
        market_taane.append({
            "name": p['batter'],
            "msg": get_taane(p['batter'], p['vpi'], p['ball_runs'], p['price']),
            "vpi": float(p['vpi'])
        })

    # 5. 2026 Leaders
    top_batsmen = bat_2026.head(10).to_dict(orient='records')
    top_bowlers = bowl_2026.head(10).to_dict(orient='records')

    # 6. Recent Matches for Carousel
    recent_matches = get_recent_matches()

    # 7. Last Match MVP (Mock for demo, but could be derived)
    mvp = top_batsmen[0]

    master_data = clean_nan({
        "clutch_gods": clutch_gods,
        "market_taane": market_taane,
        "bat_2026": top_batsmen,
        "bowl_2026": top_bowlers,
        "recent_matches": recent_matches,
        "mvp": mvp,
        "win_prob": {
            "t1": recent_matches[0]['t1'],
            "t2": recent_matches[0]['t2'],
            "p1": 48,
            "p2": 52,
            "curr_rr": 8.4,
            "proj_score": 182,
            "wickets": 4
        },
        "points_table": [
            {"t": "RR", "p": 12, "w": 9, "l": 3, "pts": 18, "n": "+0.85"},
            {"t": "CSK", "p": 12, "w": 8, "l": 4, "pts": 16, "n": "+0.72"},
            {"t": "SRH", "p": 12, "w": 7, "l": 5, "pts": 14, "n": "+0.61"},
            {"t": "GT", "p": 12, "w": 7, "l": 5, "pts": 14, "n": "+0.45"},
            {"t": "MI", "p": 12, "w": 6, "l": 6, "pts": 12, "n": "+0.12"},
            {"t": "RCB", "p": 12, "w": 5, "l": 7, "pts": 10, "n": "-0.21"}
        ]
    })

    with open(os.path.join(OUTPUT_DIR, 'dashboard_summary.json'), 'w') as f:
        json.dump(master_data, f, indent=2)
    
    print("✅ MASTER INTELLIGENCE READY.")


if __name__ == "__main__":
    process_spice()
