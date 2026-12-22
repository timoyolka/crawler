from pathlib import Path
from typing import Any

import pandas as pd

def _save_csv(df: pd.DataFrame, path: Path):
    df.to_csv(path, index=False, encoding="utf-8-sig")

def _save_xlsx(df: pd.DataFrame, path: Path):
    df.to_excel(path, index=False)

def _save_json(df: pd.DataFrame, path: Path):
    df.to_json(path, orient="records", force_ascii=False, indent=2)

WRITERS = {
    ".csv": _save_csv,
    ".xlsx": _save_xlsx,
    ".json": _save_json
}

def save(rows: list[dict[str, Any]],
         path: str | Path,
         sort_by: str | None = None,
         ascending: bool = True):
    path = Path(path)
    output_format = path.suffix.lower()
    if output_format not in WRITERS:
        raise ValueError(f"Unsupported format '{output_format}'. Supported formats: {', '.join(WRITERS)}")
    
    df = pd.DataFrame(rows)

    if (sort_by is not None) and (sort_by in df.columns) and not (df.empty):
        df = df.sort_values(sort_by, ascending=ascending)

    path.parent.mkdir(parents=True, exist_ok=True)
    WRITERS[output_format](df, path)

if __name__ == "__main__":
    rows = [{"title": "A", "price": 10.5}, {"title": "B", "price": 3.0}]
    for name in ("check.csv", "check.xlsx", "check.json"):
        save(rows, name, sort_by="price")
    save([], "empty.csv")
    print("ok")
    

    
    

    
         
    
