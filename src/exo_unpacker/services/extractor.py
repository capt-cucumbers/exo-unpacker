import logging
from pathlib import Path
from typing import Any

from exo_unpacker.core.config import Settings
from exo_unpacker.services.database import MetadataDatabase
from exo_unpacker.services.extractors.base import BaseExtractor
from exo_unpacker.services.extractors.exoappleiigs import EXoAppleIIGSExtractor
from exo_unpacker.services.extractors.exodos import EXoDOSExtractor
from exo_unpacker.services.extractors.exodreamm import EXoDREAMMExtractor
from exo_unpacker.services.extractors.exoscummvm import EXoScummVMExtractor
from exo_unpacker.services.extractors.exowin3x import EXoWin3xExtractor
from exo_unpacker.services.extractors.exowin9x import EXoWin9xExtractor

logger = logging.getLogger(__name__)

EXTRACTOR_REGISTRY: dict[str, type[BaseExtractor]] = {
    "exodos": EXoDOSExtractor,
    "exowin3x": EXoWin3xExtractor,
    "exoappleiigs": EXoAppleIIGSExtractor,
    "exoscummvm": EXoScummVMExtractor,
    "exodreamm": EXoDREAMMExtractor,
    "exowin9x": EXoWin9xExtractor,
}


class GameExtractor:
    """Main orchestrator for extracting games."""

    def __init__(self, config: Settings, db: MetadataDatabase, release_id: str | None = None) -> None:
        self.config: Settings = config
        self.db: MetadataDatabase = db
        self.release_id: str = release_id or self.config.default_release_id

    def _get_extractor_strategy(self) -> BaseExtractor:
        release_config = self.config.get_release_config(self.release_id)
        source_id = str(release_config.get("source_id") or "").strip().lower()
        if not source_id:
            raise ValueError(f"Release '{self.release_id}' must define 'source_id'")

        extractor_class = EXTRACTOR_REGISTRY.get(source_id)
        if not extractor_class:
            raise ValueError(f"Unknown source_id extractor: {source_id}")

        logger.debug(f"  Using extractor strategy '{source_id}' for release '{self.release_id}'")
        return extractor_class(self.config, self.db, self.release_id)

    def extract_game(
        self,
        game_id_or_title: str,
        games_root: Path | None = None,
        metadata_root: Path | None = None,
        media_root: Path | None = None,
    ) -> dict[str, Any] | None:
        """
        Extract a game by its ID or title.
        Args:
            game_id_or_title: The game ID or exact title.
            games_root: Root directory for game files.
            metadata_root: Root directory for metadata.
            media_root: Root directory for media.
        Returns:
            The manifest entry for the extracted game.
        """
        strategy = self._get_extractor_strategy()
        return strategy.extract_game(
            game_id_or_title=game_id_or_title,
            games_root=games_root,
            metadata_root=metadata_root,
            media_root=media_root,
        )

    def clear_game(self, game_id_or_title: str) -> None:
        """
        Clear a game's extracted files and manifest entry.
        Args:
            game_id_or_title: The game ID or exact title.
        """
        strategy = self._get_extractor_strategy()
        return strategy.clear_game(game_id_or_title)
