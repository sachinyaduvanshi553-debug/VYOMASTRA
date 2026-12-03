"""PyTorch model definitions for Kaggle GPU training (LSTM, GRU, Transformer, PINN, Autoencoder)."""
try:
    import torch
    import torch.nn as nn
except ImportError:  # Allow importing metadata/configs on workstations without PyTorch
    torch = None  # type: ignore
    nn = None  # type: ignore


if nn is not None:

    class LSTMTrajectoryModel(nn.Module):
        def __init__(self, input_dim: int = 3, hidden_dim: int = 64, num_layers: int = 2, output_dim: int = 2):
            super().__init__()
            self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True, dropout=0.1)
            self.head = nn.Linear(hidden_dim, output_dim)

        def forward(self, x):
            out, _ = self.lstm(x)
            return self.head(out[:, -1, :])

    class GRUTrajectoryModel(nn.Module):
        def __init__(self, input_dim: int = 3, hidden_dim: int = 64, num_layers: int = 2, output_dim: int = 2):
            super().__init__()
            self.gru = nn.GRU(input_dim, hidden_dim, num_layers=num_layers, batch_first=True, dropout=0.1)
            self.head = nn.Linear(hidden_dim, output_dim)

        def forward(self, x):
            out, _ = self.gru(x)
            return self.head(out[:, -1, :])

    class TransformerTrajectoryModel(nn.Module):
        def __init__(self, input_dim: int = 3, d_model: int = 64, nhead: int = 4, num_layers: int = 2, output_dim: int = 2):
            super().__init__()
            self.proj = nn.Linear(input_dim, d_model)
            enc_layer = nn.TransformerEncoderLayer(d_model=d_model, nhead=nhead, batch_first=True)
            self.encoder = nn.TransformerEncoder(enc_layer, num_layers=num_layers)
            self.head = nn.Linear(d_model, output_dim)

        def forward(self, x):
            z = self.proj(x)
            seq_len = z.size(1)
            mask = torch.triu(torch.ones(seq_len, seq_len, device=z.device), diagonal=1).bool()
            h = self.encoder(z, mask=mask)
            return self.head(h[:, -1, :])

    class PINNTrajectoryModel(nn.Module):
        """1D vertical kinematics PINN scaffold: dh/dt = v_z (for sparse altitude/velocity data)."""
        def __init__(self, hidden_dim: int = 64):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(1, hidden_dim), nn.Tanh(),
                nn.Linear(hidden_dim, hidden_dim), nn.Tanh(),
                nn.Linear(hidden_dim, 2),  # [altitude_m, vertical_velocity_m_s]
            )

        def forward(self, t):
            return self.net(t)

    class TelemetryAutoencoder(nn.Module):
        def __init__(self, input_dim: int = 3, latent_dim: int = 8):
            super().__init__()
            self.encoder = nn.Sequential(nn.Linear(input_dim, 16), nn.ReLU(), nn.Linear(16, latent_dim))
            self.decoder = nn.Sequential(nn.Linear(latent_dim, 16), nn.ReLU(), nn.Linear(16, input_dim))

        def forward(self, x):
            return self.decoder(self.encoder(x))
