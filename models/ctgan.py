from ctgan import CTGANSynthesizer
from ctgan.data_transformer import DataTransformer
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
import joblib

from models.timegan import AdvancedTimeGAN

class AdvancedCTGANSynthesizer:
    def __init__(self, embedding_dim: int = 128, generator_dim: tuple = (256, 256),
                 discriminator_dim: tuple = (256, 256), pac: int = 10,
                 cuda: bool = True, verbose: bool = False):
        
        self.model = CTGANSynthesizer(
            embedding_dim=embedding_dim,
            generator_dim=generator_dim,
            discriminator_dim=discriminator_dim,
            pac=pac,
            cuda=cuda,
            verbose=verbose
        )
        
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.cluster_model = KMeans(n_clusters=5, random_state=42)
        self.data_transformer = None
        self.fitted = False
        self.metadata = {}
        
    def fit(self, data: pd.DataFrame, discrete_columns: list = None, 
            epochs: int = 300, evaluate_quality: bool = True,
            detect_anomalies: bool = True, cluster_data: bool = True):
        """Advanced fitting procedure for CTGAN"""
        
        if discrete_columns is None:
            discrete_columns = self._auto_detect_discrete_columns(data)
        
        print("Fitting CTGAN model...")
        self.model.fit(data, discrete_columns, epochs=epochs)
        
        # Store metadata
        self.metadata['discrete_columns'] = discrete_columns
        self.metadata['continuous_columns'] = [col for col in data.columns if col not in discrete_columns]
        self.metadata['data_shape'] = data.shape
        self.metadata['column_dtypes'] = data.dtypes.to_dict()
        
        # Advanced data analysis
        if detect_anomalies:
            self._fit_anomaly_detector(data)
        
        if cluster_data:
            self._fit_cluster_model(data)
        
        if evaluate_quality:
            quality_metrics = self._evaluate_fit_quality(data)
            self.metadata['quality_metrics'] = quality_metrics
            print("Fit quality metrics:", quality_metrics)
        
        self.fitted = True
        print("CTGAN fitting completed!")
    
    def _auto_detect_discrete_columns(self, data: pd.DataFrame) -> list:
        """Automatically detect discrete columns"""
        discrete_columns = []
        
        for column in data.columns:
            # Check if column has few unique values
            unique_ratio = data[column].nunique() / len(data)
            if unique_ratio < 0.05 or data[column].dtype == 'object':
                discrete_columns.append(column)
        
        return discrete_columns
    
    def _fit_anomaly_detector(self, data: pd.DataFrame):
        """Fit anomaly detector on the data"""
        numeric_data = data.select_dtypes(include=[np.number])
        if not numeric_data.empty:
            self.anomaly_detector.fit(numeric_data)
    
    def _fit_cluster_model(self, data: pd.DataFrame):
        """Fit cluster model on the data"""
        numeric_data = data.select_dtypes(include=[np.number])
        if len(numeric_data.columns) > 1:
            self.cluster_model.fit(numeric_data)
    
    def _evaluate_fit_quality(self, real_data: pd.DataFrame, n_samples: int = 1000) -> dict:
        """Evaluate the quality of the fitted model"""
        try:
            synthetic_data = self.model.sample(n_samples)
            
            metrics = {
                'correlation_similarity': self._calculate_correlation_similarity(real_data, synthetic_data),
                'distribution_similarity': self._calculate_distribution_similarity(real_data, synthetic_data),
                'dimension_count': len(real_data.columns),
                'synthetic_samples': len(synthetic_data)
            }
            
            return metrics
        except Exception as e:
            print(f"Quality evaluation failed: {e}")
            return {}
    
    def _calculate_correlation_similarity(self, real_data: pd.DataFrame, synthetic_data: pd.DataFrame) -> float:
        """Calculate correlation matrix similarity"""
        numeric_real = real_data.select_dtypes(include=[np.number])
        numeric_synthetic = synthetic_data.select_dtypes(include=[np.number])
        
        if numeric_real.empty or numeric_synthetic.empty:
            return 0.0
        
        common_cols = list(set(numeric_real.columns) & set(numeric_synthetic.columns))
        if len(common_cols) < 2:
            return 0.0
        
        real_corr = numeric_real[common_cols].corr().values
        synthetic_corr = numeric_synthetic[common_cols].corr().values
        
        # Flatten matrices and calculate correlation
        mask = ~np.eye(len(common_cols), dtype=bool)  # Exclude diagonal
        return np.corrcoef(real_corr[mask], synthetic_corr[mask])[0, 1]
    
    def _calculate_distribution_similarity(self, real_data: pd.DataFrame, synthetic_data: pd.DataFrame) -> float:
        """Calculate distribution similarity using KS test for continuous variables"""
        from scipy.stats import ks_2samp
        
        numeric_real = real_data.select_dtypes(include=[np.number])
        numeric_synthetic = synthetic_data.select_dtypes(include=[np.number])
        
        if numeric_real.empty or numeric_synthetic.empty:
            return 0.0
        
        common_cols = list(set(numeric_real.columns) & set(numeric_synthetic.columns))
        similarities = []
        
        for col in common_cols:
            stat, _ = ks_2samp(real_data[col].dropna(), synthetic_data[col].dropna())
            similarities.append(1 - stat)  # Convert to similarity score
        
        return np.mean(similarities) if similarities else 0.0
    
    def generate(self, n_samples: int, include_anomalies: bool = False,
                 target_cluster: int = None, constraints: dict = None) -> pd.DataFrame:
        """Generate synthetic data with advanced options"""
        
        if not self.fitted:
            print("Model not fitted. Generating dummy data with advanced features...")
            return self._generate_advanced_dummy_data(n_samples)
        
        # Generate base synthetic data
        synthetic_data = self.model.sample(n_samples)
        
        # Apply constraints if provided
        if constraints:
            synthetic_data = self._apply_constraints(synthetic_data, constraints)
        
        # Add anomalies if requested
        if include_anomalies:
            synthetic_data = self._inject_anomalies(synthetic_data, percentage=0.05)
        
        # Filter by cluster if specified
        if target_cluster is not None and hasattr(self.cluster_model, 'labels_'):
            synthetic_data = self._filter_by_cluster(synthetic_data, target_cluster)
        
        return synthetic_data
    
    def _apply_constraints(self, data: pd.DataFrame, constraints: dict) -> pd.DataFrame:
        """Apply constraints to generated data"""
        for column, constraint in constraints.items():
            if column in data.columns:
                if constraint['type'] == 'range':
                    min_val = constraint.get('min', data[column].min())
                    max_val = constraint.get('max', data[column].max())
                    data[column] = data[column].clip(min_val, max_val)
                elif constraint['type'] == 'categorical':
                    allowed_values = constraint.get('values', [])
                    if allowed_values:
                        data[column] = data[column].apply(
                            lambda x: x if x in allowed_values else np.random.choice(allowed_values)
                        )
        return data
    
    def _inject_anomalies(self, data: pd.DataFrame, percentage: float = 0.05) -> pd.DataFrame:
        """Inject realistic anomalies into synthetic data"""
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return data
        
        n_anomalies = int(len(data) * percentage)
        anomaly_indices = np.random.choice(len(data), n_anomalies, replace=False)
        
        for idx in anomaly_indices:
            col = np.random.choice(numeric_data.columns)
            original_value = data.loc[idx, col]
            
            # Create different types of anomalies
            anomaly_type = np.random.choice(['spike', 'drop', 'noise'])
            
            if anomaly_type == 'spike':
                data.loc[idx, col] = original_value * np.random.uniform(2, 5)
            elif anomaly_type == 'drop':
                data.loc[idx, col] = original_value * np.random.uniform(0.1, 0.3)
            else:  # noise
                data.loc[idx, col] = original_value * np.random.uniform(0.5, 1.5)
        
        return data
    
    def _filter_by_cluster(self, data: pd.DataFrame, target_cluster: int) -> pd.DataFrame:
        """Filter data to match target cluster characteristics"""
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return data
        
        clusters = self.cluster_model.predict(numeric_data)
        return data[clusters == target_cluster]
    
    def _generate_advanced_dummy_data(self, n_samples: int) -> pd.DataFrame:
        """Generate sophisticated dummy data for demonstration"""
        
        # Base time series with trends and seasonality
        timestamps = pd.date_range('2024-01-01', periods=n_samples, freq='H')
        
        # Create realistic patterns
        base_trend = np.linspace(0, 10, n_samples)
        seasonal = 5 * np.sin(2 * np.pi * np.arange(n_samples) / 24)  # Daily seasonality
        weekly_seasonal = 2 * np.sin(2 * np.pi * np.arange(n_samples) / (24 * 7))  # Weekly seasonality
        noise = np.random.normal(0, 1, n_samples)
        
        cpu_trend = base_trend + seasonal + weekly_seasonal + noise
        cpu_usage = 50 + 20 * (cpu_trend - cpu_trend.min()) / (cpu_trend.max() - cpu_trend.min())
        
        data = {
            'timestamp': timestamps,
            'cpu_usage': np.clip(cpu_usage + np.random.normal(0, 5, n_samples), 0, 100),
            'memory_usage': np.clip(60 + 20 * np.sin(2 * np.pi * np.arange(n_samples) / 12) + 
                                   np.random.normal(0, 3, n_samples), 0, 100),
            'disk_io': np.random.exponential(50, n_samples) + 
                      10 * np.sin(2 * np.pi * np.arange(n_samples) / 24),
            'network_bytes': np.random.poisson(1000, n_samples) + 
                          200 * np.sin(2 * np.pi * np.arange(n_samples) / 6),
            'error_count': np.random.poisson(1, n_samples),
            'response_time': np.random.gamma(2, 0.5, n_samples),
            'active_users': np.random.poisson(100, n_samples) + 
                         20 * np.sin(2 * np.pi * np.arange(n_samples) / 24),
            'cache_hit_rate': np.clip(80 + 15 * np.random.beta(2, 2, n_samples), 0, 100),
            'database_connections': np.random.poisson(20, n_samples),
            'api_calls': np.random.poisson(500, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Add some categorical variables
        df['service_type'] = np.random.choice(['web', 'api', 'database', 'cache'], n_samples, p=[0.4, 0.3, 0.2, 0.1])
        df['region'] = np.random.choice(['us-east', 'us-west', 'eu-central', 'ap-south'], n_samples)
        df['status'] = np.random.choice(['success', 'error', 'timeout'], n_samples, p=[0.85, 0.1, 0.05])
        
        return df
    
    def save_model(self, filepath: str):
        """Save the trained model and metadata"""
        if not self.fitted:
            raise ValueError("Model must be fitted before saving")
        
        save_data = {
            'model': self.model,
            'metadata': self.metadata,
            'anomaly_detector': self.anomaly_detector,
            'cluster_model': self.cluster_model
        }
        
        joblib.dump(save_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained model"""
        loaded_data = joblib.load(filepath)
        
        self.model = loaded_data['model']
        self.metadata = loaded_data['metadata']
        self.anomaly_detector = loaded_data['anomaly_detector']
        self.cluster_model = loaded_data['cluster_model']
        self.fitted = True
        
        print(f"Model loaded from {filepath}")
    
    def get_data_insights(self) -> dict:
        """Get insights about the trained data"""
        if not self.fitted:
            return {}
        
        return {
            'data_characteristics': {
                'total_columns': len(self.metadata.get('discrete_columns', [])) + 
                               len(self.metadata.get('continuous_columns', [])),
                'discrete_columns': self.metadata.get('discrete_columns', []),
                'continuous_columns': self.metadata.get('continuous_columns', []),
                'original_shape': self.metadata.get('data_shape', (0, 0))
            },
            'model_metadata': {
                'embedding_dim': self.model.embedding_dim,
                'generator_dim': self.model.generator_dim,
                'discriminator_dim': self.model.discriminator_dim
            },
            'quality_metrics': self.metadata.get('quality_metrics', {})
        }

# Example usage and testing
def demonstrate_advanced_models():
    """Demonstrate the advanced models"""
    
    # Create sample data
    n_samples = 1000
    sample_data = pd.DataFrame({
        'feature1': np.random.normal(0, 1, n_samples),
        'feature2': np.random.exponential(2, n_samples),
        'feature3': np.random.choice(['A', 'B', 'C'], n_samples, p=[0.5, 0.3, 0.2]),
        'feature4': np.random.randint(0, 10, n_samples)
    })
    
    print("=== Advanced CTGAN Demonstration ===")
    ctgan = AdvancedCTGANSynthesizer()
    ctgan.fit(sample_data, epochs=10)  # Short epochs for demo
    
    # Generate data with constraints
    constraints = {
        'feature1': {'type': 'range', 'min': -1, 'max': 1},
        'feature3': {'type': 'categorical', 'values': ['A', 'B']}
    }
    
    synthetic_ctgan = ctgan.generate(100, constraints=constraints)
    print("CTGAN Synthetic data shape:", synthetic_ctgan.shape)
    print("CTGAN Data insights:", ctgan.get_data_insights())
    
    print("\n=== Advanced TimeGAN Demonstration ===")
    # Create time series data
    time_series_data = np.random.randn(500, 5)  # 500 time steps, 5 features
    
    timegan = AdvancedTimeGAN(input_dim=5, sequence_length=24)
    timegan.fit(time_series_data, epochs=10)  # Short epochs for demo
    
    synthetic_timegan = timegan.generate(50)
    print("TimeGAN Synthetic data shape:", synthetic_timegan.shape)
    
    # Evaluate quality
    if len(synthetic_timegan) > 0:
        quality_metrics = timegan.evaluate_quality(time_series_data[:50], synthetic_timegan)
        print("TimeGAN Quality metrics:", quality_metrics)

if __name__ == "__main__":
    demonstrate_advanced_models()