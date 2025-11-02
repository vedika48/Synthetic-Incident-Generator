import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from models.timegan import TimeGAN

class MetricGenerator:
    def __init__(self):
        self.timegan = TimeGAN(input_dim=5, sequence_length=24)
        
    def generate_cpu_spike(self, duration_hours=6, spike_intensity=1.0):
        """Generate CPU usage metrics with a spike"""
        timestamps = pd.date_range(
            start=datetime.now() - timedelta(hours=duration_hours),
            end=datetime.now(),
            freq='5min'
        )
        
        n_points = len(timestamps)
        
        # Base pattern (daily cycle)
        base = 20 + 30 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12))
        
        # Add spike
        spike_center = n_points // 2
        spike_width = duration_hours * 3  # 3 data points per hour
        spike = spike_intensity * 50 * np.exp(-0.5 * ((np.arange(n_points) - spike_center) / spike_width) ** 2)
        
        # Add noise
        noise = np.random.normal(0, 5, n_points)
        
        cpu_usage = base + spike + noise
        cpu_usage = np.clip(cpu_usage, 0, 100)
        
        metrics = []
        for i, ts in enumerate(timestamps):
            metrics.append({
                'timestamp': ts.isoformat(),
                'metric': 'cpu_usage',
                'value': float(cpu_usage[i]),
                'unit': 'percent',
                'host': f'server-{random.randint(1, 10)}.company.com'
            })
        
        return metrics
    
    def generate_memory_leak(self, duration_hours=12):
        """Generate memory usage metrics showing a leak pattern"""
        timestamps = pd.date_range(
            start=datetime.now() - timedelta(hours=duration_hours),
            end=datetime.now(),
            freq='5min'
        )
        
        n_points = len(timestamps)
        
        # Memory leak pattern (gradual increase)
        base = 40 + 0.5 * np.arange(n_points)
        
        # Add daily pattern
        daily_pattern = 10 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12))
        
        # Add noise
        noise = np.random.normal(0, 3, n_points)
        
        memory_usage = base + daily_pattern + noise
        memory_usage = np.clip(memory_usage, 0, 100)
        
        metrics = []
        for i, ts in enumerate(timestamps):
            metrics.append({
                'timestamp': ts.isoformat(),
                'metric': 'memory_usage',
                'value': float(memory_usage[i]),
                'unit': 'percent',
                'host': f'server-{random.randint(1, 10)}.company.com'
            })
        
        return metrics
    
    def generate_normal_metrics(self, duration_hours=24, metrics_list=None):
        """Generate normal operating metrics"""
        if metrics_list is None:
            metrics_list = ['cpu_usage', 'memory_usage', 'disk_io', 'network_bytes']
        
        all_metrics = []
        
        for metric_name in metrics_list:
            timestamps = pd.date_range(
                start=datetime.now() - timedelta(hours=duration_hours),
                end=datetime.now(),
                freq='5min'
            )
            
            n_points = len(timestamps)
            
            if metric_name == 'cpu_usage':
                values = 30 + 20 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12)) + np.random.normal(0, 5, n_points)
                values = np.clip(values, 0, 100)
                unit = 'percent'
            elif metric_name == 'memory_usage':
                values = 50 + 10 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12)) + np.random.normal(0, 3, n_points)
                values = np.clip(values, 0, 100)
                unit = 'percent'
            elif metric_name == 'disk_io':
                values = np.random.exponential(50, n_points) + 20 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12))
                unit = 'MB/s'
            elif metric_name == 'network_bytes':
                values = np.random.poisson(1000, n_points) + 500 * np.sin(2 * np.pi * np.arange(n_points) / (24 * 12))
                unit = 'bytes/sec'
            else:
                values = np.random.normal(50, 10, n_points)
                unit = 'count'
            
            for i, ts in enumerate(timestamps):
                all_metrics.append({
                    'timestamp': ts.isoformat(),
                    'metric': metric_name,
                    'value': float(values[i]),
                    'unit': unit,
                    'host': f'server-{random.randint(1, 10)}.company.com'
                })
        
        return all_metrics