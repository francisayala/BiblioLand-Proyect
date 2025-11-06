# Factory Method: centraliza creación de operaciones de préstamo/reserva
from dataclasses import dataclass

@dataclass(frozen=True)
class LoanOp:
    book_id: int
    user_id: int
    kind: str  # 'loan' | 'hold'

class LoanFactory:
    @staticmethod
    def create(kind: str, book_id: int, user_id: int) -> LoanOp:
        kind = kind.lower().strip()
        if kind not in ("loan", "hold"):
            raise ValueError("Unsupported loan kind")
        return LoanOp(book_id=book_id, user_id=user_id, kind=kind)
