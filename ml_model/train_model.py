import torch
import torch.nn as nn
import pandas as pd
import os
from transformer_ae import TransformerAutoencoder

# Load training data (normal traffic only)
csv_path = "../logs/api_logs.csv"

if not os.path.exists(csv_path):
    print(f"Warning: {csv_path} not found. Creating sample training data...")
    
    # Create sample training data for normal API traffic
    sample_data = {
        "method": [1, 2, 1, 2, 3, 2, 1, 2, 1, 2] * 10,  # Encoded HTTP methods
        "endpoint": [1, 1, 2, 1, 3, 1, 2, 1, 3, 2] * 10,  # Encoded endpoints
        "payload": [256, 512, 128, 384, 256, 512, 128, 256, 384, 512] * 10,  # Payload sizes
        "headers": [6, 7, 5, 8, 6, 7, 5, 6, 8, 7] * 10  # Header counts
    }
    
    os.makedirs("../logs", exist_ok=True)
    data = pd.DataFrame(sample_data)
    data.to_csv(csv_path, index=False)
    print(f"Sample training data created at {csv_path}")
else:
    data = pd.read_csv(csv_path)

X = data[["method","endpoint","payload","headers"]].values
X = torch.tensor(X, dtype=torch.float32)
X = X.unsqueeze(1)  # transformer expects 3D

model = TransformerAutoencoder()
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# Training loop
for epoch in range(20):
    optimizer.zero_grad()
    output = model(X)
    loss = criterion(output, X)
    loss.backward()
    optimizer.step()

    print(f"Epoch {epoch+1}, Loss: {loss.item()}")

# Save model
torch.save(model.state_dict(), "model.pth")

print("Model trained and saved as model.pth")
