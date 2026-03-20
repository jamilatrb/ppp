import io
from datetime import datetime

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from app.repositories.dataset_repository import DatasetRepository


class ExportService:
    def __init__(self, db):
        self.repo = DatasetRepository(db)

    # -----------------------------
    # 📊 Excel export
    # -----------------------------
    def export_datasets_excel(self):
        datasets, _ = self.repo.list(page=1, limit=2000)

        data = []
        for d in datasets:
            data.append({
                "Name": d.name,
                "Theme": getattr(d, "theme", None),
                "Organization": getattr(d, "organization", None),
                "Tags": ", ".join(getattr(d, "tags", [])),
            })

        df = pd.DataFrame(data)

        output = io.BytesIO()
        df.to_excel(output, index=False)
        output.seek(0)

        return output

    # -----------------------------
    # 📄 PDF summary
    # -----------------------------
    def export_summary_pdf(self, summary: dict):
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)

        y = 750

        p.drawString(200, y, "SmartMedina Report")
        y -= 40

        for key, value in summary.items():
            p.drawString(50, y, f"{key}: {value}")
            y -= 20

        p.drawString(50, y - 20, f"Generated at: {datetime.now()}")

        p.save()
        buffer.seek(0)

        return buffer