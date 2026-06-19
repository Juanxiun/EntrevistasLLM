import json
import os
from datetime import datetime

from config.settings import Config
from utils.fileManager import ensure_dirs


class ReportService:

    @staticmethod
    def save(report):
        ensure_dirs()

        filename = f"report_{datetime.now().timestamp()}.json"
        filepath = os.path.join(Config.REPORT_FOLDER, filename)

        with open(filepath, "w", encoding="utf8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)

        return filename