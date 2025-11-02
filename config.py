import os

class Config:
    # Model settings
    MODEL_PATH = "./models/saved"
    SAMPLE_SIZE = 1000
    
    # Generation settings
    MAX_LOG_LENGTH = 200
    MAX_TICKET_LENGTH = 500
    
    # Scenario settings
    SCENARIO_TYPES = [
        "cpu_spike",
        "memory_leak", 
        "network_outage",
        "database_failure",
        "security_breach",
        "service_degradation"
    ]
    
    # Export settings
    KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
    ELK_ENDPOINT = "http://localhost:9200"
    
    # Web interface
    HOST = "0.0.0.0"
    PORT = 5000