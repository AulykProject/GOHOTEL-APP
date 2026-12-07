# File: models.py
# Lapisan 2: Pemetaan ORM SQLAlchemy untuk 5 Tabel Final BCNF (gohotel_db)

from sqlalchemy import (
    Column, Integer, String, Numeric, Date, Enum,
    ForeignKey, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from database import Base


class TipeKamar(Base):
    __tablename__ = "tipe_kamar"

    id_tipe = Column(Integer, primary_key=True, autoincrement=True)
    nama_tipe = Column(String(50), nullable=False)
    harga_per_malam = Column(Numeric(10, 2), nullable=False)
    kapasitas_maksimal = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("harga_per_malam > 0", name="chk_harga_positif"),
        CheckConstraint("kapasitas_maksimal > 0", name="chk_kapasitas_positif"),
    )

    daftar_kamar = relationship("Kamar", back_populates="tipe_kamar")

    def __repr__(self):
        return f"<TipeKamar(id={self.id_tipe}, nama='{self.nama_tipe}', harga={self.harga_per_malam})>"


class Kamar(Base):
    __tablename__ = "kamar"

    id_kamar = Column(Integer, primary_key=True, autoincrement=True)
    nomor_kamar = Column(String(10), nullable=False, unique=True)
    lantai = Column(Integer, nullable=False)
    status_kamar = Column(
        Enum("Tersedia", "Terisi", "Dibersihkan", name="enum_status_kamar"),
        default="Tersedia"
    )
    id_tipe = Column(
        Integer,
        ForeignKey("tipe_kamar.id_tipe", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )

    tipe_kamar = relationship("TipeKamar", back_populates="daftar_kamar")
    daftar_reservasi = relationship("Reservasi", back_populates="kamar")

    def __repr__(self):
        return f"<Kamar(id={self.id_kamar}, nomor='{self.nomor_kamar}', status='{self.status_kamar}')>"


class Tamu(Base):
    __tablename__ = "tamu"

    id_tamu = Column(Integer, primary_key=True, autoincrement=True)
    no_identitas = Column(String(20), nullable=False, unique=True)
    nama_tamu = Column(String(100), nullable=False)
    email = Column(String(100), unique=True)

    daftar_telepon = relationship("TeleponTamu", back_populates="tamu")
    daftar_reservasi = relationship("Reservasi", back_populates="tamu")

    def __repr__(self):
        return f"<Tamu(id={self.id_tamu}, nama='{self.nama_tamu}', email='{self.email}')>"


class TeleponTamu(Base):
    __tablename__ = "telepon_tamu"

    id_tamu = Column(
        Integer,
        ForeignKey("tamu.id_tamu", ondelete="RESTRICT", onupdate="CASCADE"),
        primary_key=True
    )
    no_telp = Column(String(15), primary_key=True)
    keterangan = Column(String(30), default="Utama")

    tamu = relationship("Tamu", back_populates="daftar_telepon")

    def __repr__(self):
        return f"<TeleponTamu(id_tamu={self.id_tamu}, no_telp='{self.no_telp}', ket='{self.keterangan}')>"


class Reservasi(Base):
    __tablename__ = "reservasi"

    id_reservasi = Column(Integer, primary_key=True, autoincrement=True)
    id_tamu = Column(
        Integer,
        ForeignKey("tamu.id_tamu", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )
    id_kamar = Column(
        Integer,
        ForeignKey("kamar.id_kamar", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )
    tgl_checkin = Column(Date, nullable=False)
    tgl_checkout = Column(Date, nullable=False)
    jumlah_hari = Column(Integer, nullable=False)
    status_reservasi = Column(
        Enum("Booking", "Check-In", "Check-Out", "Batal", name="enum_status_reservasi"),
        default="Booking"
    )
    total_bayar = Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        UniqueConstraint("id_tamu", "id_kamar", "tgl_checkin", name="uq_reservasi_kandidat"),
        CheckConstraint("tgl_checkout > tgl_checkin", name="chk_tanggal_valid"),
        CheckConstraint("jumlah_hari > 0", name="chk_hari_positif"),
        CheckConstraint("total_bayar >= 0", name="chk_total_bayar"),
    )

    tamu = relationship("Tamu", back_populates="daftar_reservasi")
    kamar = relationship("Kamar", back_populates="daftar_reservasi")

    def __repr__(self):
        return (f"<Reservasi(id={self.id_reservasi}, id_tamu={self.id_tamu}, "
                f"id_kamar={self.id_kamar}, status='{self.status_reservasi}')>")