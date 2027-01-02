"""Read-only pilot. Keep the rest of the observatory usable without research files."""
import importlib.util
import json
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/science/v3", tags=["Research pilot"])
ROOT = Path(__file__).resolve().parents[4] / "research" / "jezero"


@lru_cache(maxsize=1)
def snapshot():
    try:
        spec = importlib.util.spec_from_file_location("jezero_v3", ROOT / "science_v3.py")
        engine = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(engine)
        data, hashes = engine.load()
        catalog = engine.build(data, hashes)
        if catalog != json.loads((ROOT / "science_v3.json").read_bytes()):
            raise ValueError("Snapshot mismatch")
        return engine, data, catalog
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        raise HTTPException(503, "V3 snapshot missing or inconsistent") from exc


@router.get("/catalog")
def catalogue():
    return snapshot()[2]


@router.get("/site")
def site(target: Literal["jezero", "hadley"], earth_id: str):
    engine, data, catalog = snapshot()
    row = catalog["earth"].get(earth_id)
    if row is None:
        raise HTTPException(404, "Earth candidate outside V3 pilot")
    return {"target": target, "earth_id": earth_id, "scored_domains": ["terrain"],
            **engine.evidence(data, row, earth_id, target)}
