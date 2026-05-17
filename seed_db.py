import firebase_admin
from firebase_admin import credentials, db

def seed_database():
    cred = credentials.Certificate('google-services-key.json')
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://ipl-spicy-dashboard-default-rtdb.firebaseio.com/'
    })

    root_ref = db.reference('/')

    starter_data = {
        'points_table': {
            'MI': {'matches': 0, 'won': 0, 'points': 0, 'nrr': 0.0},
            'CSK': {'matches': 0, 'won': 0, 'points': 0, 'nrr': 0.0},
            'RCB': {'matches': 0, 'won': 0, 'points': 0, 'nrr': 0.0},
            'KKR': {'matches': 0, 'won': 0, 'points': 0, 'nrr': 0.0}
        },
        'historical_insights': {
            'Virat Kohli': {'auction_price_crores': 17.0, 'overall_runs': 8004},
            'Rohit Sharma': {'auction_price_crores': 16.0, 'overall_runs': 6628}
        }
    }

    root_ref.update(starter_data)
    print("Database seeded successfully with starter data.")

if __name__ == "__main__":
    seed_database()
