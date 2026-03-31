import os
import webview
from threading import Thread
import re
import json
import uuid
import sys 
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

# Import project-specific modules
from models import db, User, Report
from ml_engine import EMSformerEngine

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

app = Flask(__name__, 
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))

app.secret_key = "industrial_emsformer_secure_key" 

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
# Ensure instance folder exists for SQLite storage
instance_path = os.path.join(basedir, 'instance')
if not os.path.exists(instance_path):
    os.makedirs(instance_path)

# This ensures the database is found inside the bundled 'instance' folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + resource_path('instance/energy_track.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Initialize the EMSformer ML Engine
engine = EMSformerEngine()

with app.app_context():
    db.create_all()

# --- HELPERS ---

def validate_logic(username, password):
    """Specific industrial security validation for usernames and passwords."""
    # FIXED REGEX - Ensure these 2 lines are indented by 4 spaces
    u_regex = r"^(?=.*[_@!*&#$-]).{7,}$"
    p_regex = r"^(?=.*[0-9])(?=.*[_@!*&#$-]).{7,}$"
    
    # Ensure this 'if' starts at the exact same vertical line as u_regex
    if not re.match(u_regex, username):
        return False, "Username must be 7+ chars with at least 1 symbol (_@!*&#$-)."
    
    if not re.match(p_regex, password):
        return False, "Password must be 7+ chars with at least 1 symbol and 1 number."
        
    return True, ""

def login_required(f):
    """Decorator to protect industrial dashboard routes from unauthenticated access."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- AUTH ROUTES ---

@app.route('/')
def login():
    """Initial portal entry. Redirects to home if already authenticated."""
    if 'user_id' in session:
        return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/api/register', methods=['POST'])
def register_api():
    """API endpoint for plant operator registration."""
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')

    is_valid, err_msg = validate_logic(username, password)
    if not is_valid:
        return jsonify({"message": err_msg}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 400
    
    hashed_pw = generate_password_hash(password)
    new_user = User(username=username, password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    
    session['user_id'] = new_user.id
    session['username'] = new_user.username
    return jsonify({"message": "Success", "redirect": url_for('home')}), 201

@app.route('/api/login', methods=['POST'])
def login_api():
    """API endpoint for operator authentication."""
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
    
    user = User.query.filter_by(username=username).first()
    if user and check_password_hash(user.password, password):
        session['user_id'] = user.id
        session['username'] = user.username
        return jsonify({"redirect": url_for('home')})
    
    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/logout')
def logout():
    """Clears session and exits the dashboard."""
    session.clear() 
    return redirect(url_for('login'))

# --- MAIN DASHBOARD ROUTES ---

@app.route('/home')
@login_required
def home():
    """Industrial Plant Optimization Home Page."""
    return render_template('home.html')

@app.route('/input_analytics')
@login_required
def input_analytics():
    """System Data Input Page for telemetry uploads."""
    return render_template('input.html')

@app.route('/history')
@login_required
def history():
    """Logs of previous industrial optimization runs."""
    user_id = session.get('user_id')
    runs = Report.query.filter_by(user_id=user_id).order_by(Report.timestamp.desc()).all()
    return render_template('history.html', runs=runs)

@app.route('/live_analytics')
@login_required
def live_analytics():
    """The Live Analytics and Output dashboard."""
    run_id = request.args.get('run_id')
    
    # NEW: Check if run_id is missing or invalid
    if not run_id:
        return render_template('output.html', no_data=True)
    
    report = Report.query.filter_by(id=run_id).first()
    if not report:
        # If the ID doesn't exist in the database, show the blank state
        return render_template('output.html', no_data=True)

    # If data exists, fetch it and show the dashboard
    chart_json = report.get_chart_data()
    return render_template('output.html', run_data=report, graph_data=chart_json, no_data=False)
# --- API & PROCESSING ROUTES ---

@app.route('/api/analyze_file', methods=['POST'])
@login_required
def analyze_file():
    """Simulates extraction of industrial telemetry from uploaded files."""
    mock_rows = []
    current_date = datetime.now().strftime("%Y-%m-%d")
    slots = ["09:00", "12:00", "15:00", "18:00", "21:00"]
    
    import random
    for slot in slots:
        mock_rows.append({
            "date": current_date,
            "time_slot": slot,
            "temp": random.randint(22, 31),
            "humidity": random.randint(40, 65),
            "usage": random.randint(150, 480)
        })
    
    return jsonify({"rows": mock_rows})

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    """Triggers the EMSformer model inference and saves results to history."""
    data = request.json
    
    # Process inputs from the configuration panel
    prod_units = int(data.get('prod_units', 1500))
    max_power = float(data.get('max_power', 500))
    shift_type = data.get('shift_type', 'Day Shift')
    detect_anomalies = data.get('detect_anomalies', True)

    # Run the Neural Network logic
    results = engine.run_prediction(
        prod_units=prod_units, 
        max_power=max_power, 
        shift_type=shift_type, 
        detect_anomalies=detect_anomalies
    )

    # Construct the JSON payload for persistent charting
    chart_payload = {
        "run_id": str(uuid.uuid4())[:8],
        "labels": ["09:00", "12:00", "15:00", "18:00", "21:00"],
        "historical": results['historical_data'],
        "optimal": results['optimal_data'],
        "limit": results['limit_line'],
        "extra_metrics": {
            "anomaly_count": results['anomaly_count'],
            "anomaly_text": results['anomaly_text'],
            "co2_reduction": results['co2_reduction']
        }
    }

    # Record the session results into the Database
    new_report = Report(
        run_id=chart_payload['run_id'],
        user_id=session['user_id'],
        prod_units=prod_units,
        max_power=max_power,
        shift_type=shift_type,
        savings=results['savings'],
        confidence=results['confidence'],
        efficiency=results['efficiency'],
        peak_time=results['peak_time'],
        co2_reduction=results['co2_reduction'],
        trees_planted=results['trees_planted'],
        chart_data=json.dumps(chart_payload)
    )
    
    db.session.add(new_report)
    db.session.commit()

    # Move the user automatically to the Live Analytics view
    return jsonify({"redirect": url_for('live_analytics', run_id=new_report.id)})

@app.route('/download_pdf/<int:run_id>')
@login_required
def download_pdf(run_id):
    """Fallback hook for PDF generation requests."""
    return jsonify({"message": "Please use the 'Download Visual Dashboard' button for high-fidelity PDF capture."})

def run_flask():
    # Change from default to explicitly using 127.0.0.1
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False, threaded=True)
    
if __name__ == "__main__":
    import time

    # 1. Start the Flask background thread
    t = Thread(target=run_flask)
    t.daemon = True
    t.start()

    # 2. Give Flask 1 second to initialize before opening the window
    print("Initializing EMSformer Engine and Flask Server...")
    time.sleep(1)

    # 3. Start the UI
    webview.create_window('Energy Track - Industrial Optimizer', 'http://127.0.0.1:5000')
    webview.start()