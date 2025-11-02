import random
from datetime import datetime, timedelta

class ScenarioComposer:
    def __init__(self):
        self.scenario_templates = {
            'cpu_spike': {
                'name': 'CPU Spike Incident',
                'description': 'Sudden CPU usage spike causing service degradation',
                'root_cause': 'Memory leak in application service',
                'severity': 'High',
                'events': [
                    {'type': 'metric', 'subtype': 'cpu_usage', 'anomaly': 'spike'},
                    {'type': 'log', 'severity': 'WARN', 'pattern': 'high cpu'},
                    {'type': 'log', 'severity': 'ERROR', 'pattern': 'service slow'},
                    {'type': 'ticket', 'priority': 'High'}
                ]
            },
            'memory_leak': {
                'name': 'Memory Leak Incident', 
                'description': 'Gradual memory consumption increase leading to OOM',
                'root_cause': 'Unreleased database connections',
                'severity': 'High',
                'events': [
                    {'type': 'metric', 'subtype': 'memory_usage', 'anomaly': 'leak'},
                    {'type': 'log', 'severity': 'WARN', 'pattern': 'high memory'},
                    {'type': 'log', 'severity': 'ERROR', 'pattern': 'out of memory'},
                    {'type': 'ticket', 'priority': 'Critical'}
                ]
            },
            'network_outage': {
                'name': 'Network Outage',
                'description': 'Partial network connectivity loss affecting services',
                'root_cause': 'Router configuration error',
                'severity': 'Critical', 
                'events': [
                    {'type': 'network_flow', 'anomaly': 'outage'},
                    {'type': 'log', 'severity': 'ERROR', 'pattern': 'connection refused'},
                    {'type': 'metric', 'subtype': 'network_bytes', 'anomaly': 'drop'},
                    {'type': 'ticket', 'priority': 'Critical'}
                ]
            },
            'security_breach': {
                'name': 'Security Breach Attempt',
                'description': 'Multiple failed login attempts and suspicious activity',
                'root_cause': 'Credential stuffing attack',
                'severity': 'High',
                'events': [
                    {'type': 'network_flow', 'anomaly': 'port_scan'},
                    {'type': 'log', 'severity': 'WARN', 'pattern': 'failed login'},
                    {'type': 'log', 'severity': 'CRITICAL', 'pattern': 'security breach'},
                    {'type': 'ticket', 'priority': 'High'}
                ]
            }
        }
    
    def compose_scenario(self, scenario_type, intensity=1.0):
        """Compose a complete incident scenario"""
        if scenario_type not in self.scenario_templates:
            scenario_type = random.choice(list(self.scenario_templates.keys()))
        
        template = self.scenario_templates[scenario_type]
        
        # Generate timeline
        start_time = datetime.now() - timedelta(hours=random.randint(1, 24))
        events = []
        
        for event_template in template['events']:
            event_time = start_time + timedelta(minutes=random.randint(5, 60 * len(events)))
            
            event = {
                'timestamp': event_time.isoformat(),
                'type': event_template['type'],
                'description': f"{template['name']} - {event_template['type']} event"
            }
            
            # Add type-specific details
            if event_template['type'] == 'log':
                event.update({
                    'severity': event_template.get('severity', 'INFO'),
                    'pattern': event_template.get('pattern', '')
                })
            elif event_template['type'] == 'metric':
                event.update({
                    'metric_type': event_template.get('subtype', 'cpu_usage'),
                    'anomaly_type': event_template.get('anomaly', 'spike')
                })
            elif event_template['type'] == 'network_flow':
                event.update({
                    'anomaly_type': event_template.get('anomaly', 'ddos')
                })
            elif event_template['type'] == 'ticket':
                event.update({
                    'priority': event_template.get('priority', 'Medium')
                })
            
            events.append(event)
        
        scenario = {
            'scenario_id': f"SCN-{random.randint(10000, 99999)}",
            'name': template['name'],
            'type': scenario_type,
            'description': template['description'],
            'root_cause': template['root_cause'],
            'severity': template['severity'],
            'intensity': intensity,
            'start_time': start_time.isoformat(),
            'events': events,
            'affected_services': random.sample([
                'auth-service', 'api-gateway', 'user-service', 'payment-service',
                'database', 'cache-service'
            ], random.randint(1, 3)),
            'estimated_impact': random.choice(['Low', 'Medium', 'High', 'Critical'])
        }
        
        return scenario
    
    def generate_scenario_data(self, scenario):
        """Generate actual data for a scenario"""
        from generators.log_generator import LogGenerator
        from generators.metric_generator import MetricGenerator
        from generators.network_generator import NetworkGenerator
        from generators.ticket_generator import TicketGenerator
        
        log_gen = LogGenerator()
        metric_gen = MetricGenerator()
        network_gen = NetworkGenerator()
        ticket_gen = TicketGenerator()
        
        scenario_data = {
            'scenario': scenario,
            'logs': [],
            'metrics': [],
            'network_flows': [],
            'tickets': []
        }
        
        for event in scenario['events']:
            if event['type'] == 'log':
                logs = log_gen.generate_logs(
                    count=random.randint(5, 20),
                    severity_distribution=self._get_severity_distribution(event.get('severity', 'INFO'))
                )
                scenario_data['logs'].extend(logs)
            
            elif event['type'] == 'metric':
                if event.get('anomaly_type') == 'spike':
                    metrics = metric_gen.generate_cpu_spike(
                        duration_hours=6,
                        spike_intensity=scenario.get('intensity', 1.0)
                    )
                elif event.get('anomaly_type') == 'leak':
                    metrics = metric_gen.generate_memory_leak(duration_hours=12)
                elif event.get('anomaly_type') == 'drop':
                    # Generate normal metrics but with network drop pattern
                    metrics = metric_gen.generate_normal_metrics(
                        duration_hours=6,
                        metrics_list=['network_bytes']
                    )
                else:
                    metrics = metric_gen.generate_normal_metrics(duration_hours=6)
                
                scenario_data['metrics'].extend(metrics)
            
            elif event['type'] == 'network_flow':
                anomaly_type = event.get('anomaly_type')
                flows = network_gen.generate_network_flows(
                    count=random.randint(10, 50),
                    anomaly_ratio=0.3 if anomaly_type else 0.1
                )
                scenario_data['network_flows'].extend(flows)
            
            elif event['type'] == 'ticket':
                ticket = ticket_gen.generate_ticket(scenario)
                scenario_data['tickets'].append(ticket)
        
        return scenario_data
    
    def _get_severity_distribution(self, primary_severity):
        """Get log severity distribution based on primary severity"""
        base_distribution = {
            'INFO': 0.5, 'DEBUG': 0.2, 'WARN': 0.15, 'ERROR': 0.1, 'CRITICAL': 0.05
        }
        
        if primary_severity == 'ERROR':
            return {'INFO': 0.3, 'DEBUG': 0.1, 'WARN': 0.2, 'ERROR': 0.3, 'CRITICAL': 0.1}
        elif primary_severity == 'CRITICAL':
            return {'INFO': 0.2, 'DEBUG': 0.05, 'WARN': 0.15, 'ERROR': 0.3, 'CRITICAL': 0.3}
        elif primary_severity == 'WARN':
            return {'INFO': 0.4, 'DEBUG': 0.2, 'WARN': 0.3, 'ERROR': 0.08, 'CRITICAL': 0.02}
        else:
            return base_distribution