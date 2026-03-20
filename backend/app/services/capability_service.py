from sqlalchemy.orm import Session

from app.models.theme import Theme
from app.models.dataset import Dataset
from app.models.resource import Resource
from app.models.raw_data import RawData


class CapabilityService:
    def __init__(self, db: Session):
        self.db = db

    def get_theme_capabilities(self, theme_name: str):
        theme = (
            self.db.query(Theme)
            .filter(Theme.name == theme_name)
            .first()
        )

        if not theme:
            return None

        datasets = (
            self.db.query(Dataset)
            .filter(Dataset.theme == theme.name)
            .all()
        )

        dataset_ids = [d.id for d in datasets]

        resources_count = (
            self.db.query(Resource)
            .filter(Resource.dataset_id.in_(dataset_ids))
            .count()
        )

        raw_rows = (
            self.db.query(RawData)
            .filter(RawData.dataset_id.in_(dataset_ids))
            .count()
        )

        # 🔍 check features
        has_year = (
            self.db.query(RawData)
            .filter(
                RawData.dataset_id.in_(dataset_ids),
                RawData.year.isnot(None),
            )
            .first()
            is not None
        )

        has_value = (
            self.db.query(RawData)
            .filter(
                RawData.dataset_id.in_(dataset_ids),
                RawData.indicator_value.isnot(None),
            )
            .first()
            is not None
        )

        has_region = (
            self.db.query(RawData)
            .filter(
                RawData.dataset_id.in_(dataset_ids),
                RawData.region.isnot(None),
            )
            .first()
            is not None
        )

        # 🧠 build capabilities
        features = []

        # always available
        features.append({"key": "explore", "label": "Explorer les données"})
        features.append({"key": "export", "label": "Exporter les données"})

        if raw_rows > 0:
            features.append({"key": "analytics", "label": "Analyse générale"})

        if has_year and has_value:
            features.append({"key": "trend", "label": "Analyse temporelle"})
            features.append({"key": "prediction", "label": "Prédiction"})

        if has_region and has_value:
            features.append({"key": "ranking", "label": "Classement régional"})
            features.append({"key": "clustering", "label": "Segmentation (clustering)"})

        return {
            "theme": theme.name,
            "summary": {
                "datasets": len(datasets),
                "resources": resources_count,
                "rows": raw_rows,
            },
            "available_features": features,
        }