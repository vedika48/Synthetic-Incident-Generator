import json
import csv
import os
from datetime import datetime

class DataExporter:
    def __init__(self, export_dir="./exports"):
        self.export_dir = export_dir
        os.makedirs(export_dir, exist_ok=True)
    
    def export_json(self, data, filename=None):
        """Export data to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"synthetic_data_{timestamp}.json"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return filepath
    
    def export_csv(self, data, filename=None):
        """Export data to CSV file"""
        if not isinstance(data, list) or len(data) == 0:
            raise ValueError("Data must be a non-empty list")
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"synthetic_data_{timestamp}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        # Extract all possible fieldnames
        fieldnames = set()
        for item in data:
            fieldnames.update(item.keys())
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(fieldnames))
            writer.writeheader()
            writer.writerows(data)
        
        return filepath
    
    def export_kafka(self, data, topic, bootstrap_servers="localhost:9092"):
        """Export data to Kafka topic (simulated)"""
        try:
            from kafka import KafkaProducer
            producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            
            if isinstance(data, list):
                for item in data:
                    producer.send(topic, value=item)
            else:
                producer.send(topic, value=data)
            
            producer.flush()
            return True, f"Data sent to Kafka topic: {topic}"
            
        except Exception as e:
            return False, f"Kafka export failed: {str(e)}"
    
    def export_elasticsearch(self, data, index_name, es_endpoint="http://localhost:9200"):
        """Export data to Elasticsearch (simulated)"""
        # This is a simulation - in production you'd use the elasticsearch library
        print(f"Simulating Elasticsearch export to index: {index_name}")
        print(f"Endpoint: {es_endpoint}")
        print(f"Documents: {len(data) if isinstance(data, list) else 1}")
        
        return True, f"Data exported to Elasticsearch index: {index_name}"
    
    def export_multiple_formats(self, data, base_name=None):
        """Export data in multiple formats"""
        if base_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = f"synthetic_data_{timestamp}"
        
        results = {}
        
        # Export JSON
        json_file = self.export_json(data, f"{base_name}.json")
        results['json'] = json_file
        
        # Export CSV if data is a list of dictionaries
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            csv_file = self.export_csv(data, f"{base_name}.csv")
            results['csv'] = csv_file
        
        return results