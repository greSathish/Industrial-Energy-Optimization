from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

# Initialize the database architect
db = SQLAlchemy()

# ==========================================
# 1. USER TABLE (Stores Logins & Passwords)
# ==========================================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    
    # Stores the securely hashed password (NEVER plain text)
    password = db.Column(db.String(255), nullable=False) 
    
    # Establishes a relationship: 1 User can have multiple Reports
    # It also adds an 'author' pseudo-column to the Report table
    reports = db.relationship('Report', backref='author', lazy=True)


# ==========================================
# 2. REPORT TABLE (Stores Historical Runs)
# ==========================================
class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # A unique short string (like 'A1B2C3') used for the URL of the specific report
    run_id = db.Column(db.String(20), unique=True, nullable=False) 
    
    # Foreign Key linking this report to a specific user
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Automatically records when this prediction was run
    timestamp = db.Column(db.DateTime, default=datetime.now)
    
    # --- The Input Parameters (From Dashboard) ---
    prod_units = db.Column(db.Integer, nullable=False)
    max_power = db.Column(db.Float, nullable=False)
    shift_type = db.Column(db.String(50), nullable=True)
    
    # --- The Core AI Output Metrics ---
    savings = db.Column(db.String(20), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    efficiency = db.Column(db.Integer, nullable=False)
    peak_time = db.Column(db.String(10), nullable=False)
    
    # --- Sustainability Metrics (SDG 13) ---
    co2_reduction = db.Column(db.Float, nullable=False)
    trees_planted = db.Column(db.Integer, nullable=False)
    
    # --- Dynamic JSON Data (Charts & Extended Metrics) ---
    # We store the complex arrays for Chart.js, as well as flexible data 
    # like anomalies and optimization goals, as a single JSON string. 
    # This prevents the need to constantly rebuild the database schema.
    chart_data = db.Column(db.Text, nullable=False) 

    def get_chart_data(self):
        """Helper function to parse the JSON string back into a Python dictionary."""
        return json.loads(self.chart_data)