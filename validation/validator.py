import re
import json

class Validator:
    def __init__(self):
        self.schemas = {
            'log': {
                'required': ['timestamp', 'severity', 'service', 'message', 'host'],
                'types': {
                    'timestamp': 'datetime',
                    'severity': 'string',
                    'service': 'string', 
                    'message': 'string',
                    'host': 'string'
                }
            },
            'metric': {
                'required': ['timestamp', 'metric', 'value', 'unit', 'host'],
                'types': {
                    'timestamp': 'datetime',
                    'metric': 'string',
                    'value': 'float',
                    'unit': 'string',
                    'host': 'string'
                }
            },
            'network_flow': {
                'required': ['timestamp', 'src_ip', 'dst_ip', 'src_port', 'dst_port', 'protocol'],
                'types': {
                    'timestamp': 'datetime',
                    'src_ip': 'ip',
                    'dst_ip': 'ip',
                    'src_port': 'integer',
                    'dst_port': 'integer',
                    'protocol': 'string'
                }
            },
            'ticket': {
                'required': ['ticket_id', 'title', 'description', 'priority', 'status'],
                'types': {
                    'ticket_id': 'string',
                    'title': 'string',
                    'description': 'string',
                    'priority': 'string',
                    'status': 'string'
                }
            }
        }
    
    def validate_schema(self, data, data_type):
        """Validate data against schema"""
        if data_type not in self.schemas:
            return True, "Unknown schema type"
        
        schema = self.schemas[data_type]
        errors = []
        
        # Check required fields
        for field in schema['required']:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Check field types
        for field, expected_type in schema['types'].items():
            if field in data:
                validation_method = getattr(self, f'_validate_{expected_type}', None)
                if validation_method and not validation_method(data[field]):
                    errors.append(f"Invalid {expected_type} for field {field}: {data[field]}")
        
        return len(errors) == 0, errors
    
    def _validate_datetime(self, value):
        """Validate datetime string"""
        try:
            from datetime import datetime
            datetime.fromisoformat(value.replace('Z', '+00:00'))
            return True
        except:
            return False
    
    def _validate_string(self, value):
        """Validate string"""
        return isinstance(value, str) and len(value) > 0
    
    def _validate_float(self, value):
        """Validate float"""
        try:
            float(value)
            return True
        except:
            return False
    
    def _validate_integer(self, value):
        """Validate integer"""
        try:
            int(value)
            return True
        except:
            return False
    
    def _validate_ip(self, value):
        """Validate IP address"""
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ip_pattern, value):
            octets = value.split('.')
            return all(0 <= int(octet) <= 255 for octet in octets)
        return False
    
    def validate_causality(self, scenario):
        """Validate causal relationships in a scenario"""
        # Basic causality validation - check timestamps are logical
        events = scenario.get('events', [])
        
        if len(events) < 2:
            return True, []
        
        errors = []
        previous_time = None
        
        for event in events:
            current_time = event.get('timestamp')
            if current_time and previous_time:
                try:
                    from datetime import datetime
                    current_dt = datetime.fromisoformat(current_time.replace('Z', '+00:00'))
                    previous_dt = datetime.fromisoformat(previous_time.replace('Z', '+00:00'))
                    
                    if current_dt < previous_dt:
                        errors.append(f"Causality violation: {current_time} is before {previous_time}")
                
                except:
                    errors.append(f"Invalid timestamp in causality check: {current_time}")
            
            previous_time = current_time
        
        return len(errors) == 0, errors