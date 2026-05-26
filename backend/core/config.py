import json
import os
from typing import Dict, List, Optional


class ConfigLoader:
    _instance = None
    _data = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_all()
        return cls._instance

    def _load_all(self):
        data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        self._data = {}
        
        for file in ["cards.json", "skills.json", "statuses.json", "stages.json", "gacha_pools.json", "factions.json", "events.json"]:
            path = os.path.join(data_dir, file)
            if os.path.exists(path):
                key = file.replace(".json", "")
                with open(path, "r", encoding="utf-8") as f:
                    self._data[key] = json.load(f)

    def get_cards(self) -> List[Dict]:
        return self._data.get("cards", {}).get("cards", [])

    def get_card(self, card_id: str) -> Optional[Dict]:
        cards = self.get_cards()
        for card in cards:
            if card["id"] == card_id:
                return card
        return None

    def get_skills(self) -> Dict:
        return self._data.get("skills", {}).get("skills", {})

    def get_statuses(self) -> List[Dict]:
        return self._data.get("statuses", {}).get("statuses", [])

    def get_status(self, status_id: str) -> Optional[Dict]:
        statuses = self.get_statuses()
        for s in statuses:
            if s["id"] == status_id:
                return s
        return None

    def get_stages(self) -> List[Dict]:
        return self._data.get("stages", {}).get("chapters", [])

    def get_stage(self, stage_id: str) -> Optional[Dict]:
        chapters = self.get_stages()
        for chapter in chapters:
            for stage in chapter.get("stages", []):
                if stage["id"] == stage_id:
                    return stage
        return None

    def get_gacha_pools(self) -> Dict:
        return self._data.get("gacha_pools", {}).get("gacha_pools", {})

    def get_pool(self, pool_name: str) -> Optional[Dict]:
        pools = self.get_gacha_pools()
        return pools.get(pool_name)

    def get_factions(self) -> Dict:
        return self._data.get("factions", {}).get("factions", {})

    def get_events(self) -> List[Dict]:
        return self._data.get("events", {}).get("events", [])

    def reload(self):
        self._load_all()


config = ConfigLoader()