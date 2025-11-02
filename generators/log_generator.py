import random
import json
from datetime import datetime, timedelta
from faker import Faker

class LogGenerator:
    def __init__(self):
        self.fake = Faker()
        self.log_templates = [
            "ERROR: Database connection failed for user {user} - {error}",
            "WARN: High memory usage detected on {hostname} - {memory_usage}%",
            "INFO: User {user} logged in from {ip_address}",
            "DEBUG: Query executed in {duration}ms: {query}",
            "CRITICAL: Service {service} is down - {reason}",
            "ERROR: File {filename} not found in {directory}",
            "WARN: SSL certificate expiring in {days} days for {domain}",
            "INFO: Backup completed successfully for {database}",
            "ERROR: Authentication failed for user {user} from {ip_address}",
            "DEBUG: Cache hit ratio: {ratio}%"
        ]
        
        self.services = [
            "auth-service", "database", "api-gateway", "payment-service",
            "user-service", "inventory-service", "notification-service"
        ]
        
        self.error_messages = [
            "Connection timeout", "Out of memory", "Permission denied",
            "File not found", "Network unreachable", "SSL handshake failed",
            "Database locked", "Invalid credentials", "Resource busy"
        ]
    
    def generate_log(self, severity=None, service=None, include_pii=False):
        template = random.choice(self.log_templates)
        
        # Determine severity from template if not provided
        if not severity:
            if template.startswith("ERROR"):
                severity = "ERROR"
            elif template.startswith("WARN"):
                severity = "WARN"
            elif template.startswith("CRITICAL"):
                severity = "CRITICAL"
            elif template.startswith("DEBUG"):
                severity = "DEBUG"
            else:
                severity = "INFO"
        
        service = service or random.choice(self.services)
        
        placeholders = {
            'user': self.fake.user_name() if include_pii else f"user_{random.randint(1000, 9999)}",
            'hostname': f"server-{random.randint(1, 100)}.company.com",
            'ip_address': self.fake.ipv4() if include_pii else f"192.168.1.{random.randint(1, 255)}",
            'error': random.choice(self.error_messages),
            'memory_usage': random.randint(85, 99),
            'duration': random.randint(1000, 10000),
            'query': f"SELECT * FROM table_{random.randint(1, 10)}",
            'service': service,
            'reason': random.choice(self.error_messages),
            'filename': f"file_{random.randint(1, 100)}.log",
            'directory': f"/var/log/{service}",
            'days': random.randint(1, 30),
            'domain': f"service{random.randint(1, 20)}.company.com",
            'database': f"db_{random.randint(1, 5)}",
            'ratio': random.randint(70, 95)
        }
        
        log_message = template.format(**placeholders)
        
        timestamp = datetime.now() - timedelta(
            hours=random.randint(0, 24),
            minutes=random.randint(0, 60)
        )
        
        return {
            'timestamp': timestamp.isoformat(),
            'severity': severity,
            'service': service,
            'message': log_message,
            'host': placeholders['hostname']
        }
    
    def generate_logs(self, count=10, severity_distribution=None):
        if severity_distribution is None:
            severity_distribution = {
                'INFO': 0.5,
                'DEBUG': 0.2,
                'WARN': 0.15,
                'ERROR': 0.1,
                'CRITICAL': 0.05
            }
        
        logs = []
        for _ in range(count):
            severity = random.choices(
                list(severity_distribution.keys()),
                weights=list(severity_distribution.values())
            )[0]
            
            log = self.generate_log(severity=severity)
            logs.append(log)
        
        return logs