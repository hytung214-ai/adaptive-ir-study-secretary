from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path


class BackupManager:
    def __init__(self, backup_dir: str = "backups") -> None:
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def backup_note(self, note_path: str | Path) -> Path:
        source = Path(note_path)
        if not source.exists():
            raise FileNotFoundError(f"Cannot back up missing note: {source}")

        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        safe_stem = source.with_suffix("").as_posix().replace("/", "__")
        backup_name = f"{safe_stem}_{timestamp}{source.suffix}"
        backup_path = self.backup_dir / backup_name
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, backup_path)
        return backup_path

    def list_backups(self, note_path: str | Path) -> list[Path]:
        source = Path(note_path)
        safe_stem = source.with_suffix("").as_posix().replace("/", "__")
        pattern = f"{safe_stem}_*{source.suffix}"
        return sorted(self.backup_dir.glob(pattern), reverse=True)

    def rollback_latest(self, note_path: str | Path) -> Path:
        source = Path(note_path)
        backups = self.list_backups(source)
        if not backups:
            raise FileNotFoundError(f"No backup found for {source}")

        current_backup = self.backup_note(source) if source.exists() else None
        latest = backups[0]
        shutil.copy2(latest, source)
        return current_backup or latest
