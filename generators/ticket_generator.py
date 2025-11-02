import random
from datetime import datetime, timedelta
from faker import Faker

class TicketGenerator:
    def __init__(self):
        self.fake = Faker()
        
        self.issue_types = [
            "Performance Degradation",
            "Service Outage", 
            "Security Incident",
            "Configuration Error",
            "Hardware Failure",
            "Network Issue",
            "Database Problem",
            "Application Bug"
        ]
        
        self.priorities = ["Low", "Medium", "High", "Critical"]
        
        self.resolution_steps = [
            "Restart the affected service",
            "Apply configuration changes",
            "Scale up resources",
            "Rollback recent deployment",
            "Patch security vulnerability",
            "Replace faulty hardware",
            "Update firewall rules",
            "Clear cache and temporary files"
        ]
    
    def generate_ticket(self, incident_data=None):
        """Generate a support ticket based on incident data"""
        if incident_data and 'severity' in incident_data:
            if incident_data['severity'] in ['ERROR', 'CRITICAL']:
                priority = random.choice(['High', 'Critical'])
            elif incident_data['severity'] == 'WARN':
                priority = 'Medium'
            else:
                priority = 'Low'
        else:
            priority = random.choice(self.priorities)
        
        issue_type = random.choice(self.issue_types)
        
        # Generate ticket content based on issue type
        if issue_type == "Performance Degradation":
            title = f"Performance issues detected in {random.choice(['API', 'database', 'web service'])}"
            description = f"Users reporting slow response times for {random.choice(['login', 'search', 'checkout'])} functionality. Current latency is {random.randint(2000, 10000)}ms compared to normal {random.randint(100, 500)}ms."
        elif issue_type == "Service Outage":
            title = f"Service outage: {random.choice(['Auth Service', 'Payment Gateway', 'Database'])} unavailable"
            description = f"Complete service outage detected. Error rate: 100%. First reported: {self.fake.date_time_this_month().isoformat()}"
        elif issue_type == "Security Incident":
            title = "Potential security breach detected"
            description = f"Suspicious activity from IP {self.fake.ipv4()}. Multiple failed login attempts and unusual data access patterns."
        else:
            title = f"{issue_type} reported"
            description = self.fake.paragraph(nb_sentences=3)
        
        ticket = {
            'ticket_id': f"TKT-{random.randint(10000, 99999)}",
            'title': title,
            'description': description,
            'issue_type': issue_type,
            'priority': priority,
            'status': random.choice(['Open', 'In Progress', 'Resolved']),
            'assignee': self.fake.name(),
            'reporter': self.fake.name(),
            'created_date': (datetime.now() - timedelta(hours=random.randint(1, 72))).isoformat(),
            'last_updated': datetime.now().isoformat(),
            'affected_services': random.sample([
                'auth-service', 'api-gateway', 'user-service', 'payment-service',
                'database', 'cache-service', 'notification-service'
            ], random.randint(1, 3)),
            'resolution_steps': random.sample(self.resolution_steps, random.randint(1, 3))
        }
        
        # Add estimated resolution time based on priority
        if priority == 'Critical':
            ticket['eta'] = (datetime.now() + timedelta(hours=2)).isoformat()
        elif priority == 'High':
            ticket['eta'] = (datetime.now() + timedelta(hours=6)).isoformat()
        elif priority == 'Medium':
            ticket['eta'] = (datetime.now() + timedelta(days=1)).isoformat()
        else:
            ticket['eta'] = (datetime.now() + timedelta(days=3)).isoformat()
        
        return ticket
    
    def generate_tickets(self, count=5, incident_data_list=None):
        """Generate multiple tickets"""
        tickets = []
        
        for i in range(count):
            incident_data = incident_data_list[i] if incident_data_list and i < len(incident_data_list) else None
            ticket = self.generate_ticket(incident_data)
            tickets.append(ticket)
        
        return tickets