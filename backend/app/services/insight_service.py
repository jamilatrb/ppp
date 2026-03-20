from sqlalchemy.orm import Session

from app.models.theme import Theme
from app.models.dataset import Dataset
from app.models.resource import Resource
from app.models.raw_data import RawData


class InsightService:
    def __init__(self, db: Session):
        self.db = db

    def get_theme_insights(self, theme_name: str):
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

        # checks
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

        insights = []

        # 🔹 no data
        if raw_rows == 0:
            insights.append({
                "type": "warning",
                "message": "Aucune donnée exploitable pour ce thème."
            })
            return {
                "theme": theme.name,
                "insights": insights
            }

        # 🔹 general
        insights.append({
            "type": "summary",
            "message": f"Le thème contient {raw_rows} lignes de données exploitables."
        })

        # 🔹 temporal
        if has_year:
            insights.append({
                "type": "trend",
                "message": "Des données temporelles sont disponibles (analyse d'évolution possible)."
            })

        # 🔹 regional
        if has_region:
            insights.append({
                "type": "regional",
                "message": "Une analyse régionale est possible (comparaison entre régions)."
            })

        # 🔹 prediction
        if has_year and has_value:
            insights.append({
                "type": "prediction",
                "message": "Les données permettent de faire des prédictions."
            })

        # 🔹 clustering
        if has_region and has_value:
            insights.append({
                "type": "clustering",
                "message": "Une segmentation (clustering) des régions est possible."
            })

        # 🔹 fallback
        if not (has_year or has_region or has_value):
            insights.append({
                "type": "info",
                "message": "Les données sont limitées à l'exploration et l'export."
            })

        return {
            "theme": theme.name,
            "summary": {
                "datasets": len(datasets),
                "resources": resources_count,
                "rows": raw_rows,
            },
            "insights": insights,
        }