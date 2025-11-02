import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')
from typing import Tuple, List, Optional, Dict, Any
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

class AdvancedTimeGANGenerator(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int, 
                 sequence_length: int, use_attention: bool = True, 
                 use_bidirectional: bool = False, dropout: float = 0.3):
        super(AdvancedTimeGANGenerator, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.sequence_length = sequence_length
        self.use_attention = use_attention
        self.use_bidirectional = use_bidirectional
        self.directions = 2 if use_bidirectional else 1
        
        # Enhanced GRU with more layers and dropout
        self.gru = nn.GRU(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=use_bidirectional,
            dropout=dropout
        )
        
        # Attention mechanism
        if use_attention:
            self.attention = nn.MultiheadAttention(
                embed_dim=hidden_dim * self.directions,
                num_heads=8,
                dropout=0.1,
                batch_first=True
            )
            self.layer_norm = nn.LayerNorm(hidden_dim * self.directions)
        
        # Advanced feed-forward network with residual connections
        self.fc = nn.Sequential(
            nn.Linear(hidden_dim * self.directions, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.LeakyReLU(0.2),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim // 2, hidden_dim // 4),
            nn.LayerNorm(hidden_dim // 4),
            nn.LeakyReLU(0.2),
            
            nn.Linear(hidden_dim // 4, input_dim),
            nn.Tanh()
        )
        
        # Residual connection
        self.residual = nn.Linear(input_dim, input_dim)
        
        # Initialize weights
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            nn.init.xavier_uniform_(module.weight)
            if module.bias is not None:
                nn.init.constant_(module.bias, 0)
        elif isinstance(module, nn.GRU):
            for name, param in module.named_parameters():
                if 'weight' in name:
                    nn.init.orthogonal_(param)
                elif 'bias' in name:
                    nn.init.constant_(param, 0)
    
    def forward(self, x: torch.Tensor, hidden: Optional[torch.Tensor] = None) -> Tuple[torch.Tensor, torch.Tensor]:
        # Initial processing
        residual = self.residual(x)
        
        # GRU processing
        output, hidden = self.gru(x, hidden)
        
        # Attention mechanism
        if self.use_attention:
            attended_output, _ = self.attention(output, output, output)
            output = self.layer_norm(output + attended_output)
        
        # Feed-forward network
        output = self.fc(output)
        
        # Residual connection
        output = output + residual
        
        return output, hidden

class AdvancedTimeGANDiscriminator(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int,
                 use_bidirectional: bool = True, dropout: float = 0.3):
        super(AdvancedTimeGANDiscriminator, self).__init__()
        
        self.use_bidirectional = use_bidirectional
        self.directions = 2 if use_bidirectional else 1
        
        # Enhanced GRU
        self.gru = nn.GRU(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=use_bidirectional,
            dropout=dropout
        )
        
        # Multi-scale feature extraction
        self.conv1d = nn.ModuleList([
            nn.Conv1d(input_dim, 32, kernel_size=3, padding=1),
            nn.Conv1d(input_dim, 32, kernel_size=5, padding=2),
            nn.Conv1d(input_dim, 32, kernel_size=7, padding=3)
        ])
        
        # Advanced classification head
        self.fc = nn.Sequential(
            nn.Linear(hidden_dim * self.directions + 96, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.LeakyReLU(0.2),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim // 2, 1),
            nn.Sigmoid()
        )
        
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            nn.init.xavier_uniform_(module.weight)
            if module.bias is not None:
                nn.init.constant_(module.bias, 0)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # GRU features
        gru_output, _ = self.gru(x)
        gru_features = gru_output[:, -1, :]
        
        # Multi-scale convolutional features
        x_permuted = x.permute(0, 2, 1)
        conv_features = []
        for conv in self.conv1d:
            conv_out = conv(x_permuted)
            conv_out = torch.mean(conv_out, dim=2)  # Global average pooling
            conv_features.append(conv_out)
        
        conv_combined = torch.cat(conv_features, dim=1)
        
        # Combine features
        combined_features = torch.cat([gru_features, conv_combined], dim=1)
        
        # Classification
        output = self.fc(combined_features)
        return output

class AdvancedEmbeddingNetwork(nn.Module):
    """Embedding network for TimeGAN's autoencoder component"""
    def __init__(self, input_dim: int, hidden_dim: int, output_dim: int):
        super(AdvancedEmbeddingNetwork, self).__init__()
        
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, output_dim)
        )
        
        self.decoder = nn.Sequential(
            nn.Linear(output_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, input_dim),
            nn.Tanh()
        )
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return encoded, decoded

class AdvancedTimeGAN:
    def __init__(self, input_dim: int, sequence_length: int = 24, 
                 hidden_dim: int = 128, num_layers: int = 3,
                 device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.input_dim = input_dim
        self.sequence_length = sequence_length
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.device = device
        
        # Initialize networks
        self.generator = AdvancedTimeGANGenerator(
            input_dim, hidden_dim, num_layers, sequence_length
        ).to(device)
        
        self.discriminator = AdvancedTimeGANDiscriminator(
            input_dim, hidden_dim, num_layers
        ).to(device)
        
        self.embedder = AdvancedEmbeddingNetwork(
            input_dim, hidden_dim, hidden_dim // 2
        ).to(device)
        
        self.recovery = AdvancedEmbeddingNetwork(
            hidden_dim // 2, hidden_dim, input_dim
        ).to(device)
        
        # Optimizers
        self.g_optimizer = optim.Adam(
            list(self.generator.parameters()) + 
            list(self.embedder.parameters()) +
            list(self.recovery.parameters()),
            lr=1e-4, betas=(0.5, 0.9)
        )
        
        self.d_optimizer = optim.Adam(
            self.discriminator.parameters(),
            lr=1e-4, betas=(0.5, 0.9)
        )
        
        # Loss functions
        self.mse_loss = nn.MSELoss()
        self.bce_loss = nn.BCELoss()
        
        # Scalers
        self.scaler = StandardScaler()
        self.is_fitted = False
        
        # Training history
        self.training_history = {
            'g_loss': [], 'd_loss': [], 'e_loss': [], 'supervised_loss': []
        }
    
    def _create_sequences(self, data: np.ndarray) -> np.ndarray:
        """Create sequences from time series data"""
        sequences = []
        for i in range(len(data) - self.sequence_length + 1):
            sequences.append(data[i:i + self.sequence_length])
        return np.array(sequences)
    
    def fit(self, data: np.ndarray, epochs: int = 1000, batch_size: int = 32,
            validation_split: float = 0.1, early_stopping_patience: int = 50):
        """Advanced training procedure for TimeGAN"""
        
        # Preprocess data
        if isinstance(data, pd.DataFrame):
            data = data.values
        
        # Normalize data
        data_normalized = self.scaler.fit_transform(data)
        
        # Create sequences
        sequences = self._create_sequences(data_normalized)
        
        # Split data
        split_idx = int(len(sequences) * (1 - validation_split))
        train_sequences = sequences[:split_idx]
        val_sequences = sequences[split_idx:]
        
        # Convert to tensors
        train_tensor = torch.FloatTensor(train_sequences).to(self.device)
        val_tensor = torch.FloatTensor(val_sequences).to(self.device)
        
        # Training variables
        best_val_loss = float('inf')
        patience_counter = 0
        
        # Training loop with progress bar
        for epoch in tqdm(range(epochs), desc="Training TimeGAN"):
            # Shuffle training data
            indices = torch.randperm(len(train_tensor))
            train_tensor = train_tensor[indices]
            
            epoch_g_loss = 0
            epoch_d_loss = 0
            epoch_e_loss = 0
            epoch_s_loss = 0
            
            for i in range(0, len(train_tensor), batch_size):
                batch = train_tensor[i:i + batch_size]
                
                # Train discriminator
                self.d_optimizer.zero_grad()
                
                # Real data
                real_output = self.discriminator(batch)
                real_loss = self.bce_loss(real_output, torch.ones_like(real_output))
                
                # Fake data
                noise = torch.randn_like(batch)
                fake_data, _ = self.generator(noise)
                fake_output = self.discriminator(fake_data.detach())
                fake_loss = self.bce_loss(fake_output, torch.zeros_like(fake_output))
                
                d_loss = (real_loss + fake_loss) / 2
                d_loss.backward()
                self.d_optimizer.step()
                
                # Train generator
                self.g_optimizer.zero_grad()
                
                # Generator loss
                fake_output_gen = self.discriminator(fake_data)
                g_loss_adv = self.bce_loss(fake_output_gen, torch.ones_like(fake_output_gen))
                
                # Embedding loss
                embedded_real, decoded_real = self.embedder(batch)
                embedded_fake, decoded_fake = self.embedder(fake_data)
                
                e_loss = self.mse_loss(decoded_real, batch)
                
                # Supervised loss (temporal consistency)
                s_loss = self.mse_loss(embedded_fake[:, 1:], embedded_fake[:, :-1])
                
                # Combined generator loss
                g_loss = g_loss_adv + 10 * e_loss + 0.1 * s_loss
                g_loss.backward()
                self.g_optimizer.step()
                
                epoch_g_loss += g_loss.item()
                epoch_d_loss += d_loss.item()
                epoch_e_loss += e_loss.item()
                epoch_s_loss += s_loss.item()
            
            # Store losses
            self.training_history['g_loss'].append(epoch_g_loss / (len(train_tensor) // batch_size))
            self.training_history['d_loss'].append(epoch_d_loss / (len(train_tensor) // batch_size))
            self.training_history['e_loss'].append(epoch_e_loss / (len(train_tensor) // batch_size))
            self.training_history['supervised_loss'].append(epoch_s_loss / (len(train_tensor) // batch_size))
            
            # Validation and early stopping
            if epoch % 10 == 0:
                val_loss = self._validate(val_tensor, batch_size)
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    patience_counter = 0
                    # Save best model
                    torch.save(self.generator.state_dict(), 'best_generator.pth')
                else:
                    patience_counter += 1
                
                if patience_counter >= early_stopping_patience:
                    print(f"Early stopping at epoch {epoch}")
                    break
        
        # Load best model
        self.generator.load_state_dict(torch.load('best_generator.pth'))
        self.is_fitted = True
        
        print("TimeGAN training completed!")
    
    def _validate(self, val_data: torch.Tensor, batch_size: int) -> float:
        """Calculate validation loss"""
        self.generator.eval()
        total_loss = 0
        
        with torch.no_grad():
            for i in range(0, len(val_data), batch_size):
                batch = val_data[i:i + batch_size]
                noise = torch.randn_like(batch)
                fake_data, _ = self.generator(noise)
                
                # Reconstruction loss
                _, decoded_real = self.embedder(batch)
                rec_loss = self.mse_loss(decoded_real, batch)
                total_loss += rec_loss.item()
        
        self.generator.train()
        return total_loss / (len(val_data) // batch_size)
    
    def generate(self, n_samples: int, return_sequences: bool = True) -> np.ndarray:
        """Generate synthetic time series data"""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before generating data")
        
        self.generator.eval()
        
        with torch.no_grad():
            noise = torch.randn(n_samples, self.sequence_length, self.input_dim).to(self.device)
            synthetic_data, _ = self.generator(noise)
            synthetic_data = synthetic_data.cpu().numpy()
            
            # Inverse transform
            synthetic_flat = synthetic_data.reshape(-1, self.input_dim)
            synthetic_flat = self.scaler.inverse_transform(synthetic_flat)
            synthetic_data = synthetic_flat.reshape(n_samples, self.sequence_length, self.input_dim)
        
        return synthetic_data if return_sequences else synthetic_flat
    
    def plot_training_history(self):
        """Plot training history"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        axes[0, 0].plot(self.training_history['g_loss'])
        axes[0, 0].set_title('Generator Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        
        axes[0, 1].plot(self.training_history['d_loss'])
        axes[0, 1].set_title('Discriminator Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        
        axes[1, 0].plot(self.training_history['e_loss'])
        axes[1, 0].set_title('Embedding Loss')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Loss')
        
        axes[1, 1].plot(self.training_history['supervised_loss'])
        axes[1, 1].set_title('Supervised Loss')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Loss')
        
        plt.tight_layout()
        plt.show()
    
    def evaluate_quality(self, real_data: np.ndarray, synthetic_data: np.ndarray) -> Dict[str, float]:
        """Evaluate the quality of generated data"""
        real_flat = real_data.reshape(-1, real_data.shape[-1])
        synthetic_flat = synthetic_data.reshape(-1, synthetic_data.shape[-1])
        
        metrics = {
            'mse': mean_squared_error(real_flat, synthetic_flat),
            'mae': mean_absolute_error(real_flat, synthetic_flat),
            'correlation': np.corrcoef(real_flat.flatten(), synthetic_flat.flatten())[0, 1]
        }
        
        return metrics