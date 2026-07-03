import json
import pandas as pd
from typing import List, Dict, Any
from pathlib import Path
from .schemas import Asset, UserProfile, Vulnerability, SecurityControls

class DataLoader:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = Path(__file__).resolve().parent.parent.parent / "data"
        else:
            self.data_dir = Path(data_dir)

    def load_assets(self) -> List[Asset]:
        with open(self.data_dir / "assets.json", "r") as f:
            data = json.load(f)
        return [Asset(**item) for item in data]

    def load_users(self) -> List[UserProfile]:
        with open(self.data_dir / "users.json", "r") as f:
            data = json.load(f)
        return [UserProfile(**item) for item in data]

    def load_vulnerabilities(self) -> List[Vulnerability]:
        df = pd.read_csv(self.data_dir / "vulnerabilities.csv")
        vulns = []
        for _, row in df.iterrows():
            vulns.append(Vulnerability(
                cve_id=row['CVE_ID'],
                cvss_score=row['CVSS_Score'],
                description=row['Description']
            ))
        return vulns

    def load_controls(self) -> SecurityControls:
        with open(self.data_dir / "controls.json", "r") as f:
            data = json.load(f)
        return SecurityControls(**data)

    def load_all(self) -> Dict[str, Any]:
        return {
            "assets": self.load_assets(),
            "users": self.load_users(),
            "vulnerabilities": self.load_vulnerabilities(),
            "controls": self.load_controls()
        }
