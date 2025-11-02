from flask import Flask, render_template, request, jsonify, send_file
import json
import os
import random
from datetime import datetime, timedelta

app = Flask(__name__)

# Simple test data generators
def generate_test_logs(count=10):
    logs = []
    for i in range(count):
        logs.append({
            'timestamp': datetime.now().isoformat(),
            'severity': random.choice(['INFO', 'WARN', 'ERROR']),
            'service': f"service-{random.randint(1, 5)}",
            'message': f"Test log message {i} - This is a synthetic log entry",
            'host': f"server-{random.randint(1, 10)}.company.com"
        })
    return logs

def generate_test_metrics():
    metrics = []
    for i in range(24):  # 24 hours of data
        metrics.append({
            'timestamp': (datetime.now() - timedelta(hours=i)).isoformat(),
            'metric': 'cpu_usage',
            'value': random.uniform(10, 90),
            'unit': 'percent',
            'host': f"server-{random.randint(1, 5)}.company.com"
        })
    return metrics

def generate_test_scenario():
    return {
        'scenario_id': f"SCN-{random.randint(10000, 99999)}",
        'name': 'Test CPU Spike Scenario',
        'type': 'cpu_spike',
        'description': 'Test scenario for demonstration',
        'root_cause': 'Memory leak in application',
        'severity': 'High',
        'events': [
            {'type': 'metric', 'timestamp': datetime.now().isoformat()},
            {'type': 'log', 'timestamp': datetime.now().isoformat()}
        ],
        'affected_services': ['auth-service', 'api-gateway']
    }

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate/logs', methods=['POST'])
def generate_logs():
    try:
        data = request.get_json() or {}
        count = data.get('count', 10)
        
        # Convert count to integer if it's a string
        if isinstance(count, str):
            count = int(count)
        
        logs = generate_test_logs(count)
        
        return jsonify({
            'success': True,
            'data': logs,
            'count': len(logs)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate/metrics', methods=['POST'])
def generate_metrics():
    try:
        data = request.get_json() or {}
        metric_type = data.get('type', 'normal')
        duration_hours = data.get('duration_hours', 24)
        
        # Convert duration to integer if it's a string
        if isinstance(duration_hours, str):
            duration_hours = int(duration_hours)
        
        # Generate metrics based on duration
        metrics = []
        for i in range(duration_hours):
            metrics.append({
                'timestamp': (datetime.now() - timedelta(hours=i)).isoformat(),
                'metric': 'cpu_usage',
                'value': random.uniform(10, 90),
                'unit': 'percent',
                'host': f"server-{random.randint(1, 5)}.company.com"
            })
        
        return jsonify({
            'success': True,
            'data': metrics,
            'count': len(metrics)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate/scenario', methods=['POST'])
def generate_scenario():
    try:
        data = request.get_json() or {}
        scenario_type = data.get('type')
        intensity = data.get('intensity', 1.0)
        
        # Handle different scenario types
        if scenario_type == 'cpu_spike':
            scenario_name = 'CPU Spike Incident'
            description = 'Sudden CPU usage spike causing service degradation'
            root_cause = 'Memory leak in application service'
        elif scenario_type == 'memory_leak':
            scenario_name = 'Memory Leak Incident'
            description = 'Gradual memory consumption increase leading to OOM'
            root_cause = 'Unreleased database connections'
        elif scenario_type == 'network_outage':
            scenario_name = 'Network Outage'
            description = 'Partial network connectivity loss affecting services'
            root_cause = 'Router configuration error'
        elif scenario_type == 'security_breach':
            scenario_name = 'Security Breach Attempt'
            description = 'Multiple failed login attempts and suspicious activity'
            root_cause = 'Credential stuffing attack'
        else:
            scenario_name = 'Random Incident'
            description = 'General system incident for testing purposes'
            root_cause = 'Unknown system issue'
        
        scenario = {
            'scenario_id': f"SCN-{random.randint(10000, 99999)}",
            'name': scenario_name,
            'type': scenario_type or 'random',
            'description': description,
            'root_cause': root_cause,
            'severity': 'High',
            'intensity': intensity,
            'start_time': datetime.now().isoformat(),
            'events': [
                {'type': 'metric', 'timestamp': datetime.now().isoformat()},
                {'type': 'log', 'timestamp': datetime.now().isoformat()}
            ],
            'affected_services': ['auth-service', 'api-gateway'],
            'estimated_impact': 'High'
        }
        
        scenario_data = {
            'scenario': scenario,
            'logs': generate_test_logs(random.randint(5, 15)),
            'metrics': generate_test_metrics(),
            'network_flows': [],
            'tickets': []
        }
        
        return jsonify({
            'success': True,
            'scenario': scenario,
            'data': scenario_data
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export', methods=['POST'])
def export_data():
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Create exports directory if it doesn't exist
        export_dir = "./exports"
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"synthetic_data_{timestamp}.json"
        filepath = os.path.join(export_dir, filename)
        
        # Write data to file
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return jsonify({
            'success': True,
            'filepath': filepath,
            'filename': filename,
            'message': 'Data exported successfully'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    try:
        filepath = os.path.join("./exports", filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({
                'success': False,
                'error': 'File not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

if __name__ == '__main__':
    print("Starting SuperOps SiG on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)