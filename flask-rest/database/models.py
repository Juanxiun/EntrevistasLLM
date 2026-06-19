from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, JSON, String, Text

from database.db import Base


class Entrevista(Base):
    __tablename__ = "entrevistas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(255), nullable=True)
    titulo = Column(String(255), nullable=True)
    cv_filename = Column(String(500), nullable=True)
    candidate_profile = Column(JSON, nullable=True)
    questions = Column(JSON, nullable=True)
    answers = Column(JSON, nullable=True)
    evaluation = Column(JSON, nullable=True)
    score_general = Column(Float, nullable=True)
    veredicto = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_list_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre or "Sin nombre",
            "titulo": self.titulo or "",
            "score_general": self.score_general,
            "veredicto": self.veredicto or "",
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def to_detail_dict(self):
        data = self.to_list_dict()
        data.update({
            "candidate_profile": self.candidate_profile,
            "questions": self.questions,
            "answers": self.answers,
            "evaluation": self.evaluation,
            "cv_filename": self.cv_filename,
        })
        return data
