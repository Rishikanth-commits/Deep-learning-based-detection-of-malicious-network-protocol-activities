import torch
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau

class DummyModel(torch.nn.Module):
    def forward(self, x): return x

model = DummyModel()
optimizer = optim.Adam(model.parameters())

scheduler = ReduceLROnPlateau(optimizer, verbose=True)
print("SUCCESS: verbose=True WORKS!")