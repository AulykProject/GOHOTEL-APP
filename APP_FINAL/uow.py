# File: uow.py
# Lapisan 4: Unit of Work (Manajemen Transaction Boundary, Commit, & Rollback Otomatis)

from database import SessionLocal
from repositories import (
    TipeKamarRepository,
    KamarRepository,
    TamuRepository,
    TeleponTamuRepository,
    ReservasiRepository,
)


class SqlAlchemyUnitOfWork:
    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    def __enter__(self):
        self.session = self.session_factory()
        self.tipe_kamar = TipeKamarRepository(self.session)
        self.kamar = KamarRepository(self.session)
        self.tamu = TamuRepository(self.session)
        self.telepon_tamu = TeleponTamuRepository(self.session)
        self.reservasi = ReservasiRepository(self.session)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
        self.session.close()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()