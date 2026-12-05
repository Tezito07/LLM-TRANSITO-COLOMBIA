import h5py
from pathlib import Path
def test_only_assistant_targets():
 p=Path(__file__).resolve().parents[1]/'data/sft/processed/train_sft.h5'
 with h5py.File(p) as f: assert (f['target_ids'][:]!=-100).any() and f.attrs['assistant_only_loss']
