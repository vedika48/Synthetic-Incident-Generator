import random
import json
from datetime import datetime, timedelta
from faker import Faker

class NetworkGenerator:
    def __init__(self):
        self.fake = Faker()
        
    def generate_network_flow(self, anomaly_type=None):
        """Generate network flow data"""
        src_ip = self.fake.ipv4()
        dst_ip = self.fake.ipv4()
        
        # Base flow characteristics
        flow = {
            'timestamp': (datetime.now() - timedelta(minutes=random.randint(0, 60))).isoformat(),
            'src_ip': src_ip,
            'dst_ip': dst_ip,
            'src_port': random.randint(1024, 65535),
            'dst_port': random.choice([80, 443, 22, 53, 3389, 5432, 27017]),
            'protocol': random.choice(['TCP', 'UDP']),
            'bytes_sent': random.randint(100, 10000),
            'bytes_received': random.randint(100, 5000),
            'duration': random.randint(1, 300),
            'flags': random.choice(['SYN', 'ACK', 'FIN', 'RST']),
            'service': random.choice(['HTTP', 'HTTPS', 'SSH', 'DNS', 'RDP', 'PostgreSQL', 'MongoDB'])
        }
        
        # Add anomalies if specified
        if anomaly_type == "ddos":
            flow.update(self._generate_ddos_flow())
        elif anomaly_type == "port_scan":
            flow.update(self._generate_port_scan_flow())
        elif anomaly_type == "data_exfiltration":
            flow.update(self._generate_data_exfiltration_flow())
        
        return flow
    
    def _generate_ddos_flow(self):
        """Generate DDoS-like network flow"""
        return {
            'bytes_sent': random.randint(100000, 1000000),
            'bytes_received': random.randint(1000, 5000),
            'duration': random.randint(1, 10),
            'flags': 'SYN',
            'anomaly_type': 'ddos',
            'anomaly_score': random.uniform(0.8, 1.0)
        }
    
    def _generate_port_scan_flow(self):
        """Generate port scan-like network flow"""
        return {
            'dst_port': random.randint(1, 1024),
            'bytes_sent': random.randint(10, 100),
            'bytes_received': 0,
            'duration': 1,
            'flags': 'SYN',
            'anomaly_type': 'port_scan',
            'anomaly_score': random.uniform(0.7, 0.9)
        }
    
    def _generate_data_exfiltration_flow(self):
        """Generate data exfiltration-like network flow"""
        return {
            'dst_port': random.choice([21, 22, 25, 53, 80, 443, 993, 995]),
            'bytes_sent': random.randint(1000, 5000),
            'bytes_received': random.randint(1000000, 5000000),  # Large incoming data
            'duration': random.randint(300, 3600),
            'anomaly_type': 'data_exfiltration',
            'anomaly_score': random.uniform(0.6, 0.8)
        }
    
    def generate_network_flows(self, count=10, anomaly_ratio=0.1):
        """Generate multiple network flows"""
        flows = []
        anomaly_types = [None, "ddos", "port_scan", "data_exfiltration"]
        
        for _ in range(count):
            if random.random() < anomaly_ratio:
                anomaly_type = random.choice(anomaly_types[1:])  # Exclude None
            else:
                anomaly_type = None
                
            flow = self.generate_network_flow(anomaly_type)
            flows.append(flow)
        
        return flows