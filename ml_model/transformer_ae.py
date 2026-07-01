import torch
import torch.nn as nn

class TransformerAutoencoder(nn.Module):
    def __init__(self, input_dim=4, embed_dim=32, num_heads=4):
        super(TransformerAutoencoder, self).__init__()

        self.embedding = nn.Linear(input_dim, embed_dim)

        self.encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim, nhead=num_heads, batch_first=True
        )
        self.encoder = nn.TransformerEncoder(self.encoder_layer, num_layers=2)

        self.decoder_layer = nn.TransformerDecoderLayer(
            d_model=embed_dim, nhead=num_heads, batch_first=True
        )
        self.decoder = nn.TransformerDecoder(self.decoder_layer, num_layers=2)

        self.output_layer = nn.Linear(embed_dim, input_dim)

    def forward(self, x):
        x = self.embedding(x)

        encoded = self.encoder(x)
        decoded = self.decoder(encoded, encoded)

        out = self.output_layer(decoded)
        return out
