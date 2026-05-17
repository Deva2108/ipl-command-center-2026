import firebase_admin
from firebase_admin import credentials, db
import pandas as pd
import time
import os

def run_pipeline():
    # Initialize Firebase
    cred = credentials.Certificate('google-services-key.json')
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://ipl-spicy-dashboard-default-rtdb.firebaseio.com/'
    })

    # Firebase References
    ref_live = db.reference('live_match_carousel')
    ref_hist = db.reference('historical_insights')

    # Path configuration
    DATA_FOLDER = 'our_data'
    live_path = os.path.join(DATA_FOLDER, 'batter_stats_yearly.csv')
    hist_path = os.path.join(DATA_FOLDER, 'bowler_stats_yearly.csv')

    print(f"Pipeline active. Listening for files in {DATA_FOLDER}...")

    while True:
        try:
            # Sync Live Balls
            if os.path.exists(live_path):
                df_live = pd.read_csv(live_path)
                # Clean strings
                for col in df_live.select_dtypes(include=['object']):
                    df_live[col] = df_live[col].str.strip()
                
                # Calculate Strike Rate if applicable
                if 'runs' in df_live.columns and 'balls_faced' in df_live.columns:
                    df_live['strike_rate'] = (df_live['runs'] / df_live['balls_faced'].replace(0, 1)) * 100
                
                data_live = df_live.to_dict(orient='records')
                ref_live.set(data_live)
                print(f"Synced {len(data_live)} live records to Firebase.")

            # Sync Historical Players
            if os.path.exists(hist_path):
                df_hist = pd.read_csv(hist_path)
                # Clean strings
                for col in df_hist.select_dtypes(include=['object']):
                    df_hist[col] = df_hist[col].str.strip()
                
                data_hist = df_hist.to_dict(orient='records')
                ref_hist.set(data_hist)
                print(f"Synced {len(data_hist)} historical records to Firebase.")

        except Exception as e:
            print(f"Error: {e}")

        time.sleep(0.5)

if __name__ == "__main__":
    run_pipeline()
