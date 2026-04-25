from flask import Flask, render_template, jsonify, request
import json
import os
import random
from datetime import datetime

app = Flask(__name__)

LEADERBOARD_FILE = 'leaderboard.json'
STATS_FILE = 'stats.json'

def init_files():
    if not os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, 'w') as f:
            json.dump([], f)
    if not os.path.exists(STATS_FILE):
        with open(STATS_FILE, 'w') as f:
            json.dump({}, f)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_questions')
def get_questions():
    cat = request.args.get('category')
    diff = request.args.get('difficulty')
    try:
        with open('questions.json', 'r') as f:
            all_qs = json.load(f)
        filtered = [q for q in all_qs if q['category'] == cat and q['difficulty'] == diff]
        random.shuffle(filtered)
        return jsonify(filtered[:10])
    except Exception as e:
        return jsonify([])

@app.route('/save_score', methods=['POST'])
def save_score():
    data = request.json
    data['timestamp'] = datetime.now().isoformat()
    try:
        with open(LEADERBOARD_FILE, 'r') as f:
            scores = json.load(f)
        scores.append(data)
        scores = sorted(scores, key=lambda x: x['score'], reverse=True)[:10]
        with open(LEADERBOARD_FILE, 'w') as f:
            json.dump(scores, f, indent=2)

        # Update player stats
        username = data.get('username', 'anonymous')
        try:
            with open(STATS_FILE, 'r') as f:
                all_stats = json.load(f)
        except:
            all_stats = {}

        if username not in all_stats:
            all_stats[username] = {
                'games_played': 0,
                'total_score': 0,
                'highest_score': 0,
                'total_correct': 0,
                'total_questions': 0,
                'best_category': {},
                'total_time': 0
            }

        ps = all_stats[username]
        ps['games_played'] += 1
        ps['total_score'] += data.get('score', 0)
        ps['highest_score'] = max(ps['highest_score'], data.get('score', 0))
        ps['total_correct'] += data.get('correct', 0)
        ps['total_questions'] += data.get('total', 10)
        cat = data.get('category', 'ML')
        ps['best_category'][cat] = ps['best_category'].get(cat, 0) + data.get('score', 0)
        ps['total_time'] += data.get('time_taken', 0)

        with open(STATS_FILE, 'w') as f:
            json.dump(all_stats, f, indent=2)

        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route('/get_leaderboard')
def get_leaderboard():
    try:
        with open(LEADERBOARD_FILE, 'r') as f:
            return jsonify(json.load(f))
    except:
        return jsonify([])

@app.route('/get_stats/<username>')
def get_stats(username):
    try:
        with open(STATS_FILE, 'r') as f:
            all_stats = json.load(f)
        stats = all_stats.get(username, {})
        return jsonify(stats)
    except:
        return jsonify({})

if __name__ == '__main__':
    init_files()
    app.run(debug=True)