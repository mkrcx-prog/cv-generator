import json
from pathlib import Path
from src.models import ExperienceStore, Experience, Profile
import uuid

DATA_FILE = Path(__file__).parent.parent / "data" / "experiences.json"


def load() -> ExperienceStore:
    if not DATA_FILE.exists():
        return ExperienceStore()
    return ExperienceStore.model_validate_json(DATA_FILE.read_text())


def save(store: ExperienceStore) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(store.model_dump_json(indent=2))


def add_experience(exp: Experience) -> Experience:
    store = load()
    if not exp.id:
        exp.id = str(uuid.uuid4())[:8]
    store.experiences.append(exp)
    save(store)
    return exp


def remove_experience(exp_id: str) -> bool:
    store = load()
    before = len(store.experiences)
    store.experiences = [e for e in store.experiences if e.id != exp_id]
    save(store)
    return len(store.experiences) < before


def update_profile(profile: Profile) -> None:
    store = load()
    store.profile = profile
    save(store)
