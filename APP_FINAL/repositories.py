# File: repositories.py
# Lapisan 3: Repository Pattern (Full CRUD per Entitas tanpa Auto-Commit)

from sqlalchemy.orm import Session, joinedload
from models import TipeKamar, Kamar, Tamu, TeleponTamu, Reservasi


class TipeKamarRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.query(TipeKamar).order_by(TipeKamar.id_tipe).all()

    def get_by_id(self, id_tipe: int):
        return self.session.query(TipeKamar).filter(TipeKamar.id_tipe == id_tipe).first()

    def add(self, tipe_kamar: TipeKamar):
        self.session.add(tipe_kamar)
        self.session.flush()
        return tipe_kamar

    def update(self, tipe_kamar: TipeKamar, nama_tipe: str, harga_per_malam, kapasitas_maksimal: int):
        tipe_kamar.nama_tipe = nama_tipe
        tipe_kamar.harga_per_malam = harga_per_malam
        tipe_kamar.kapasitas_maksimal = kapasitas_maksimal
        self.session.flush()

    def delete(self, tipe_kamar: TipeKamar):
        self.session.delete(tipe_kamar)
        self.session.flush()


class KamarRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return (
            self.session.query(Kamar)
            .options(joinedload(Kamar.tipe_kamar))
            .order_by(Kamar.id_kamar)
            .all()
        )

    def get_by_id(self, id_kamar: int, for_update: bool = False):
        query = self.session.query(Kamar).filter(Kamar.id_kamar == id_kamar)
        if for_update:
            query = query.with_for_update()
        return query.first()

    def add(self, kamar: Kamar):
        self.session.add(kamar)
        self.session.flush()
        return kamar

    def update(self, kamar: Kamar, nomor_kamar: str, lantai: int, id_tipe: int, status_kamar: str):
        kamar.nomor_kamar = nomor_kamar
        kamar.lantai = lantai
        kamar.id_tipe = id_tipe
        kamar.status_kamar = status_kamar
        self.session.flush()

    def update_status(self, kamar: Kamar, status_baru: str):
        kamar.status_kamar = status_baru
        self.session.flush()

    def delete(self, kamar: Kamar):
        self.session.delete(kamar)
        self.session.flush()


class TamuRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return (
            self.session.query(Tamu)
            .options(joinedload(Tamu.daftar_telepon))
            .order_by(Tamu.id_tamu)
            .all()
        )

    def get_by_id(self, id_tamu: int):
        return (
            self.session.query(Tamu)
            .options(joinedload(Tamu.daftar_telepon))
            .filter(Tamu.id_tamu == id_tamu)
            .first()
        )

    def add(self, tamu: Tamu):
        self.session.add(tamu)
        self.session.flush()
        return tamu

    def update(self, tamu: Tamu, no_identitas: str, nama_tamu: str, email):
        tamu.no_identitas = no_identitas
        tamu.nama_tamu = nama_tamu
        tamu.email = email
        self.session.flush()

    def delete(self, tamu: Tamu):
        self.session.delete(tamu)
        self.session.flush()


class TeleponTamuRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_one(self, id_tamu: int, no_telp: str):
        return (
            self.session.query(TeleponTamu)
            .filter(TeleponTamu.id_tamu == id_tamu, TeleponTamu.no_telp == no_telp)
            .first()
        )

    def add(self, telepon: TeleponTamu):
        self.session.add(telepon)
        self.session.flush()
        return telepon

    def delete(self, telepon: TeleponTamu):
        self.session.delete(telepon)
        self.session.flush()


class ReservasiRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return (
            self.session.query(Reservasi)
            .options(joinedload(Reservasi.tamu), joinedload(Reservasi.kamar))
            .order_by(Reservasi.id_reservasi)
            .all()
        )

    def get_by_id(self, id_reservasi: int):
        return (
            self.session.query(Reservasi)
            .options(joinedload(Reservasi.tamu), joinedload(Reservasi.kamar))
            .filter(Reservasi.id_reservasi == id_reservasi)
            .first()
        )

    def add(self, reservasi: Reservasi):
        self.session.add(reservasi)
        self.session.flush()
        return reservasi

    def update(self, reservasi: Reservasi, id_tamu: int, id_kamar: int,
               tgl_checkin, tgl_checkout, jumlah_hari: int, status_reservasi: str, total_bayar):
        reservasi.id_tamu = id_tamu
        reservasi.id_kamar = id_kamar
        reservasi.tgl_checkin = tgl_checkin
        reservasi.tgl_checkout = tgl_checkout
        reservasi.jumlah_hari = jumlah_hari
        reservasi.status_reservasi = status_reservasi
        reservasi.total_bayar = total_bayar
        self.session.flush()

    def update_status(self, reservasi: Reservasi, status_baru: str):
        reservasi.status_reservasi = status_baru
        self.session.flush()

    def delete(self, reservasi: Reservasi):
        self.session.delete(reservasi)
        self.session.flush()