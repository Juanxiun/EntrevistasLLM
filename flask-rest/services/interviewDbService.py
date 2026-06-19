import json
import datetime
from pathlib import Path

from database.db import SessionLocal
from database.models import Entrevista

# Ruta para guardar entrevistas localmente si la base de datos MySQL no está disponible.
FALLBACK_JSON_PATH = Path(__file__).resolve().parent.parent / "storage" / "interviews_fallback.json"


def _load_fallback_interviews() -> list[dict]:
    if not FALLBACK_JSON_PATH.exists():
        return []
    try:
        return json.loads(FALLBACK_JSON_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[WARN] No se pudo leer el archivo JSON de respaldo: {exc}")
        return []


def _save_fallback_interviews(interviews: list[dict]):
    try:
        FALLBACK_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
        FALLBACK_JSON_PATH.write_text(
            json.dumps(interviews, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception as exc:
        print(f"[ERROR] No se pudo escribir en el archivo JSON de respaldo: {exc}")


class InterviewDbService:

    @staticmethod
    def save_interview(
        candidate_profile,
        questions,
        answers,
        evaluation,
        cv_filename=None,
    ):
        profile = candidate_profile if isinstance(candidate_profile, dict) else {}
        eval_data = evaluation if isinstance(evaluation, dict) else {}

        nombre = profile.get("nombre")
        titulo = profile.get("titulo")
        score = eval_data.get("score_general")
        veredicto = eval_data.get("veredicto")

        # Intentar persistir en MySQL primero
        try:
            session = SessionLocal()
            try:
                record = Entrevista(
                    nombre=nombre,
                    titulo=titulo,
                    cv_filename=cv_filename,
                    candidate_profile=profile,
                    questions=questions,
                    answers=answers,
                    evaluation=eval_data,
                    score_general=float(score) if score is not None else None,
                    veredicto=veredicto,
                )
                session.add(record)
                session.commit()
                session.refresh(record)
                print(f"[INFO] Entrevista guardada exitosamente en MySQL (ID: {record.id}).")
                return record.to_detail_dict()
            finally:
                session.close()
        except Exception as exc:
            print(f"[WARN] Error al conectar con MySQL: {exc}. Persistiendo en archivo JSON local de respaldo...")
            
            # Persistir en JSON local como fallback
            fallback_list = _load_fallback_interviews()
            new_id = 1000 + len(fallback_list) + 1
            created_at_str = datetime.datetime.utcnow().isoformat()

            record_dict = {
                "id": new_id,
                "nombre": nombre or "Sin nombre",
                "titulo": titulo or "",
                "score_general": float(score) if score is not None else None,
                "veredicto": veredicto or "",
                "created_at": created_at_str,
                "candidate_profile": profile,
                "questions": questions,
                "answers": answers,
                "evaluation": eval_data,
                "cv_filename": cv_filename,
            }
            fallback_list.append(record_dict)
            _save_fallback_interviews(fallback_list)
            return record_dict

    @staticmethod
    def list_interviews():
        # Intentar obtener de MySQL
        try:
            session = SessionLocal()
            try:
                rows = (
                    session.query(Entrevista)
                    .order_by(Entrevista.created_at.desc())
                    .all()
                )
                return [row.to_list_dict() for row in rows]
            finally:
                session.close()
        except Exception as exc:
            print(f"[WARN] Error al consultar MySQL: {exc}. Recuperando historial desde el archivo JSON de respaldo...")
            fallback_list = _load_fallback_interviews()
            
            # Devolver formato de lista reducido
            return [
                {
                    "id": item["id"],
                    "nombre": item["nombre"],
                    "titulo": item["titulo"],
                    "score_general": item["score_general"],
                    "veredicto": item["veredicto"],
                    "created_at": item["created_at"],
                }
                for item in reversed(fallback_list)
            ]

    @staticmethod
    def get_interview(interview_id):
        # Intentar consultar en MySQL
        try:
            session = SessionLocal()
            try:
                row = session.query(Entrevista).filter(Entrevista.id == interview_id).first()
                if not row:
                    return None
                return row.to_detail_dict()
            finally:
                session.close()
        except Exception as exc:
            print(f"[WARN] Error al consultar MySQL para la entrevista {interview_id}: {exc}. Buscando en JSON de respaldo...")
            fallback_list = _load_fallback_interviews()
            for item in fallback_list:
                if item["id"] == interview_id:
                    return item
            return None
