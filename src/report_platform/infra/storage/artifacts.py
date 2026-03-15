from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

@dataclass
class ArtifactStore:
    artifacts_dir: str

    def out_dir(self) -> Path:
        return Path(self.artifacts_dir)
    
