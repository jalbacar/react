from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import logging
from datetime import datetime
import csv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Define severity levels and their impact on tower status
SEVERITY_LEVELS = {
    'INFO': 0,
    'WARNING': 1,
    'ERROR': 2,
    'CRITICAL': 3
}

# Define the path to the log file
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), 'logs', 'telco_anomalies.log')

def parse_log_file():
    """
    Parse the telecom log file and extract latest anomalies per tower
    Returns a dictionary mapping tower IDs to their current status and disfunctionality
    """
    tower_anomalies = {}
    
    try:
        with open(LOG_FILE_PATH, 'r') as f:
            lines = f.readlines()
            
        for line in lines:
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
                
            try:
                # Parse log format: timestamp|tower_id|component|severity|description
                parts = line.split('|')
                if len(parts) >= 5:
                    timestamp_str = parts[0]
                    tower_id = int(parts[1])
                    component = parts[2]
                    severity = parts[3]
                    description = '|'.join(parts[4:])  # In case description has pipes
                    
                    # Convert timestamp to datetime
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                    
                    # Get severity level
                    severity_level = SEVERITY_LEVELS.get(severity, 0)
                    
                    # If this is a newer entry or first entry for this tower
                    if tower_id not in tower_anomalies or tower_anomalies[tower_id]['timestamp'] < timestamp:
                        tower_anomalies[tower_id] = {
                            'timestamp': timestamp,
                            'severity': severity,
                            'severity_level': severity_level,
                            'component': component,
                            'description': description
                        }
            except Exception as e:
                logger.warning(f"Error parsing log line '{line}': {e}")
                
        return tower_anomalies
        
    except FileNotFoundError:
        logger.error(f"Log file not found: {LOG_FILE_PATH}")
        return {}
    except Exception as e:
        logger.error(f"Error reading log file: {e}")
        return {}

def get_tower_status_from_logs():
    """
    Determine tower status based on latest log entries
    """
    # Get latest anomalies from log file
    latest_anomalies = parse_log_file()
    
    # Initialize tower data with fixed positions
    towers_data = [
        {
            "id": 1,
            "name": "Tower Barcelona Center",
            "latitude": 41.3851,
            "longitude": 2.1734,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 2,
            "name": "Tower Barcelona East",
            "latitude": 41.3909,
            "longitude": 2.1614,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 3,
            "name": "Tower Barcelona West",
            "latitude": 41.3767,
            "longitude": 2.1425,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 4,
            "name": "Tower Barcelona North",
            "latitude": 41.4000,
            "longitude": 2.1500,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 5,
            "name": "Tower Barcelona South",
            "latitude": 41.3600,
            "longitude": 2.1800,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 6,
            "name": "Tower Barcelona Downtown",
            "latitude": 41.3833,
            "longitude": 2.1833,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 7,
            "name": "Tower Barcelona Port",
            "latitude": 41.3780,
            "longitude": 2.1910,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 8,
            "name": "Tower Barcelona Airport",
            "latitude": 41.2971,
            "longitude": 2.0783,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 9,
            "name": "Tower Barcelona Park",
            "latitude": 41.3800,
            "longitude": 2.1500,
            "status": "operational",
            "disfunctionality": "None"
        },
        {
            "id": 10,
            "name": "Tower Barcelona Hospital",
            "latitude": 41.3870,
            "longitude": 2.1670,
            "status": "operational",
            "disfunctionality": "None"
        }
    ]
    
    # Analyze each tower's latest anomaly (if any)
    for tower in towers_data:
        tower_id = tower["id"]
        
        # Check if there's an anomaly for this tower
        if tower_id in latest_anomalies:
            anomaly = latest_anomalies[tower_id]
            severity = anomaly['severity']
            description = anomaly['description']
            
            # Determine status based on severity
            if severity == 'CRITICAL':
                tower["status"] = "offline"  # Red marker
                tower["disfunctionality"] = description
            elif severity == 'ERROR':
                tower["status"] = "offline"  # Red marker
                tower["disfunctionality"] = description
            elif severity == 'WARNING':
                tower["status"] = "warning"  # Yellow marker
                tower["disfunctionality"] = description
            else:
                # INFO level or other levels don't affect operational status
                tower["status"] = "operational"
                tower["disfunctionality"] = "None"
        else:
            # No recent anomalies, so operational
            tower["status"] = "operational"
            tower["disfunctionality"] = "None"
    
    return towers_data

@app.route('/api/towers', methods=['GET'])
def get_towers():
    """Get all towers with their current status based on log analysis"""
    towers_data = get_tower_status_from_logs()
    return jsonify(towers_data)

@app.route('/api/towers/<int:tower_id>', methods=['PUT'])
def update_tower_status(tower_id):
    """Update the status of a specific tower (for manual override)"""
    data = request.get_json()
    
    # In a real implementation, this would update the database
    # For now, just return success for demonstration
    return jsonify({"message": f"Tower {tower_id} status updated", "data": data})

@app.route('/api/towers/<int:tower_id>/status', methods=['GET'])
def get_tower_status(tower_id):
    """Get the status of a specific tower"""
    towers_data = get_tower_status_from_logs()
    tower = next((t for t in towers_data if t["id"] == tower_id), None)
    
    if not tower:
        return jsonify({"error": "Tower not found"}), 404
    
    return jsonify({
        "id": tower["id"],
        "name": tower["name"],
        "status": tower["status"],
        "disfunctionality": tower["disfunctionality"]
    })

@app.route('/api/logs/analyze', methods=['GET'])
def analyze_logs():
    """Analyze and return the parsed log data"""
    latest_anomalies = parse_log_file()
    return jsonify({
        "anomalies": latest_anomalies,
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
