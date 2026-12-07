# File: services.py
# Lapisan 5: Business Process Layer (Full CRUD + Aturan Bisnis + Orkestrasi UoW)

from datetime import date
from decimal import Decimal
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import TipeKamar, Kamar, Tamu, TeleponTamu, Reservasi
from uow import SqlAlchemyUnitOfWork


class GoHotelBusinessService:
    # =========================================================================
    # A. OPERASI READ (ORM Eager Loading)
    # =========================================================================
    def ambil_semua_tipe_kamar(self):
        with SqlAlchemyUnitOfWork() as uow:
            return uow.tipe_kamar.get_all()

    def ambil_semua_kamar(self):
        with SqlAlchemyUnitOfWork() as uow:
            return uow.kamar.get_all()

    def ambil_semua_tamu(self):
        with SqlAlchemyUnitOfWork() as uow:
            return uow.tamu.get_all()

    def ambil_semua_reservasi(self):
        with SqlAlchemyUnitOfWork() as uow:
            return uow.reservasi.get_all()

    # =========================================================================
    # B. CRUD TIPE KAMAR
    # =========================================================================
    def tambah_tipe_kamar(self, nama_tipe: str, harga_per_malam: float, kapasitas_maksimal: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                if harga_per_malam <= 0 or kapasitas_maksimal <= 0:
                    raise ValueError("Harga per malam dan kapasitas maksimal harus lebih dari 0!")
                tipe_baru = TipeKamar(
                    nama_tipe=nama_tipe,
                    harga_per_malam=Decimal(str(harga_per_malam)),
                    kapasitas_maksimal=kapasitas_maksimal
                )
                uow.tipe_kamar.add(tipe_baru)
                uow.commit()
                return True, f"Kategori kamar '{nama_tipe}' berhasil ditambahkan."
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL TAMBAH TIPE KAMAR] {err}"

    def edit_tipe_kamar(self, id_tipe: int, nama_tipe: str, harga_per_malam: float, kapasitas_maksimal: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tipe = uow.tipe_kamar.get_by_id(id_tipe)
                if not tipe:
                    raise ValueError(f"Kategori kamar ID {id_tipe} tidak ditemukan.")
                if harga_per_malam <= 0 or kapasitas_maksimal <= 0:
                    raise ValueError("Harga dan kapasitas harus bernilai positif!")
                uow.tipe_kamar.update(tipe, nama_tipe, Decimal(str(harga_per_malam)), kapasitas_maksimal)
                uow.commit()
                return True, f"Kategori kamar '{nama_tipe}' berhasil diperbarui."
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL UPDATE TIPE KAMAR] {err}"

    def hapus_tipe_kamar(self, id_tipe: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tipe = uow.tipe_kamar.get_by_id(id_tipe)
                if not tipe:
                    raise ValueError(f"Kategori kamar ID {id_tipe} tidak ditemukan.")
                nama = tipe.nama_tipe
                uow.tipe_kamar.delete(tipe)
                uow.commit()
                return True, f"Kategori kamar '{nama}' berhasil dihapus."
        except IntegrityError as ie:
            return False, f"[ON DELETE RESTRICT] Kategori '{id_tipe}' tidak dapat dihapus karena masih digunakan oleh unit kamar! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL HAPUS] {err}"

    # =========================================================================
    # C. CRUD UNIT KAMAR
    # =========================================================================
    def tambah_kamar(self, nomor_kamar: str, lantai: int, id_tipe: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                if not uow.tipe_kamar.get_by_id(id_tipe):
                    raise ValueError("Kategori kamar tidak ditemukan.")
                kamar_baru = Kamar(
                    nomor_kamar=nomor_kamar,
                    lantai=lantai,
                    status_kamar="Tersedia",
                    id_tipe=id_tipe
                )
                uow.kamar.add(kamar_baru)
                uow.commit()
                return True, f"Kamar {nomor_kamar} (Lantai {lantai}) berhasil ditambahkan."
        except IntegrityError as ie:
            return False, f"[UNIQUE CONSTRAINT] Nomor kamar '{nomor_kamar}' sudah terdaftar! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL TAMBAH KAMAR] {err}"

    def edit_kamar(self, id_kamar: int, nomor_kamar: str, lantai: int, id_tipe: int, status_kamar: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                kamar = uow.kamar.get_by_id(id_kamar, for_update=True)
                if not kamar:
                    raise ValueError(f"Kamar ID {id_kamar} tidak ditemukan.")
                uow.kamar.update(kamar, nomor_kamar, lantai, id_tipe, status_kamar)
                uow.commit()
                return True, f"Data Kamar {nomor_kamar} berhasil diperbarui."
        except IntegrityError as ie:
            return False, f"[UNIQUE CONSTRAINT] Nomor kamar '{nomor_kamar}' sudah digunakan kamar lain! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL UPDATE KAMAR] {err}"

    def hapus_kamar(self, id_kamar: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                kamar = uow.kamar.get_by_id(id_kamar)
                if not kamar:
                    raise ValueError(f"Kamar ID {id_kamar} tidak ditemukan.")
                nomor = kamar.nomor_kamar
                uow.kamar.delete(kamar)
                uow.commit()
                return True, f"Unit Kamar {nomor} berhasil dihapus."
        except IntegrityError as ie:
            return False, f"[ON DELETE RESTRICT] Kamar tidak dapat dihapus karena memiliki riwayat reservasi! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL HAPUS KAMAR] {err}"

    # =========================================================================
    # D. CRUD TAMU & KONTAK MULTIVALUED
    # =========================================================================
    def registrasi_tamu_baru(self, no_identitas: str, nama_tamu: str,
                             email: str, daftar_kontak: list[tuple[str, str]]):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                if not daftar_kontak:
                    raise ValueError("Tamu baru wajib menyertakan minimal 1 nomor telepon.")

                tamu_baru = Tamu(
                    no_identitas=no_identitas,
                    nama_tamu=nama_tamu,
                    email=email if email.strip() != "" else None
                )
                uow.tamu.add(tamu_baru)

                for no_telp, keterangan in daftar_kontak:
                    kontak = TeleponTamu(
                        id_tamu=tamu_baru.id_tamu,
                        no_telp=no_telp.strip(),
                        keterangan=keterangan.strip() or "Utama"
                    )
                    uow.telepon_tamu.add(kontak)

                uow.commit()
                return True, f"Data tamu '{nama_tamu}' beserta {len(daftar_kontak)} nomor kontak berhasil disimpan."
        except ValueError as ve:
            return False, f"[VALIDASI BISNIS] {ve}"
        except IntegrityError as ie:
            return False, f"[INTEGRITAS DB] Duplikasi/Pelanggaran Constraint: {ie.orig}"
        except SQLAlchemyError as se:
            return False, f"[ORM / DB INTEGRITY] Duplikasi identitas kunci utama ditolak UoW: {se}"

    def edit_tamu(self, id_tamu: int, no_identitas: str, nama_tamu: str, email: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tamu = uow.tamu.get_by_id(id_tamu)
                if not tamu:
                    raise ValueError(f"Tamu ID {id_tamu} tidak ditemukan.")
                email_bersih = email.strip() if email.strip() != "" else None
                uow.tamu.update(tamu, no_identitas, nama_tamu, email_bersih)
                uow.commit()
                return True, f"Profil tamu '{nama_tamu}' berhasil diperbarui."
        except IntegrityError as ie:
            return False, f"[UNIQUE CONSTRAINT] No. Identitas atau Email sudah dipakai tamu lain! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL UPDATE TAMU] {err}"

    def tambah_kontak_tamu(self, id_tamu: int, no_telp: str, keterangan: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tamu = uow.tamu.get_by_id(id_tamu)
                if not tamu:
                    raise ValueError(f"Tamu ID {id_tamu} tidak ditemukan.")
                if not no_telp.strip():
                    raise ValueError("Nomor telepon tidak boleh kosong.")
                kontak_baru = TeleponTamu(
                    id_tamu=id_tamu,
                    no_telp=no_telp.strip(),
                    keterangan=keterangan.strip() or "Utama"
                )
                uow.telepon_tamu.add(kontak_baru)
                uow.commit()
                return True, f"Nomor '{no_telp}' ({keterangan}) berhasil ditambahkan ke {tamu.nama_tamu}."
        except IntegrityError as ie:
            return False, f"[COMPOSITE PRIMARY KEY] Nomor '{no_telp}' sudah terdaftar pada tamu ini! ({ie.orig})"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL TAMBAH KONTAK] {err}"

    def hapus_kontak_tamu(self, id_tamu: int, no_telp: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                kontak = uow.telepon_tamu.get_one(id_tamu, no_telp)
                if not kontak:
                    raise ValueError("Nomor telepon tidak ditemukan.")
                uow.telepon_tamu.delete(kontak)
                uow.commit()
                return True, f"Nomor telepon '{no_telp}' berhasil dihapus."
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL HAPUS KONTAK] {err}"

    def hapus_tamu_lengkap(self, id_tamu: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tamu = uow.tamu.get_by_id(id_tamu)
                if not tamu:
                    raise ValueError(f"Tamu ID {id_tamu} tidak ditemukan.")

                nama = tamu.nama_tamu
                for telp in list(tamu.daftar_telepon):
                    uow.telepon_tamu.delete(telp)

                uow.tamu.delete(tamu)
                uow.commit()
                return True, f"Profil tamu '{nama}' dan seluruh kontaknya berhasil dihapus."
        except ValueError as ve:
            return False, f"[VALIDASI] {ve}"
        except IntegrityError as ie:
            return False, (
                f"[ON DELETE RESTRICT] Tamu '{id_tamu}' tidak dapat dihapus karena masih memiliki riwayat reservasi! ({ie.orig})"
            )

    # =========================================================================
    # E. CRUD RESERVASI (Create, Update Status Bebas Koreksi, Full Edit, Delete)
    # =========================================================================
    def buat_reservasi_uow(self, id_tamu: int, id_kamar: int, tgl_checkin_str: str,
                           tgl_checkout_str: str, status_awal: str = "Check-In"):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                tamu = uow.tamu.get_by_id(id_tamu)
                if not tamu:
                    raise ValueError(f"Tamu dengan ID {id_tamu} tidak ditemukan.")

                if len(tamu.daftar_telepon) == 0:
                    raise ValueError(f"Tamu '{tamu.nama_tamu}' belum memiliki nomor telepon.")

                kamar = uow.kamar.get_by_id(id_kamar, for_update=True)
                if not kamar:
                    raise ValueError(f"Kamar dengan ID {id_kamar} tidak ditemukan.")

                if kamar.status_kamar != "Tersedia":
                    raise ValueError(f"Kamar {kamar.nomor_kamar} sedang berstatus '{kamar.status_kamar}'.")

                tgl_in = date.fromisoformat(tgl_checkin_str)
                tgl_out = date.fromisoformat(tgl_checkout_str)
                jumlah_hari = (tgl_out - tgl_in).days
                if jumlah_hari <= 0:
                    raise ValueError("Tanggal check-out harus setelah tanggal check-in.")

                tipe = uow.tipe_kamar.get_by_id(kamar.id_tipe)
                total_bayar = Decimal(jumlah_hari) * tipe.harga_per_malam

                reservasi_baru = Reservasi(
                    id_tamu=tamu.id_tamu,
                    id_kamar=kamar.id_kamar,
                    tgl_checkin=tgl_in,
                    tgl_checkout=tgl_out,
                    jumlah_hari=jumlah_hari,
                    status_reservasi=status_awal,
                    total_bayar=total_bayar
                )
                uow.reservasi.add(reservasi_baru)

                if status_awal == "Check-In":
                    uow.kamar.update_status(kamar, "Terisi")

                uow.commit()
                return True, (
                    f"Reservasi #{reservasi_baru.id_reservasi:03d} ({status_awal}) berhasil disimpan untuk {tamu.nama_tamu} "
                    f"di Kamar {kamar.nomor_kamar} (Total: Rp {total_bayar:,.0f})."
                )
        except ValueError as ve:
            return False, f"[VALIDASI] {ve}"
        except IntegrityError as ie:
            return False, f"[CONSTRAINT DB] Pelanggaran keunikan kandidat kunci / aturan tabel: {ie.orig}"
        except SQLAlchemyError as se:
            return False, f"[SQL ERROR] {se}"

    def ubah_status_reservasi(self, id_reservasi: int, status_baru: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                reservasi = uow.reservasi.get_by_id(id_reservasi)
                if not reservasi:
                    raise ValueError(f"Reservasi #{id_reservasi:03d} tidak ditemukan.")

                if status_baru not in ("Booking", "Check-In", "Check-Out", "Batal"):
                    raise ValueError("Status tujuan hanya boleh: Booking, Check-In, Check-Out, atau Batal.")

                kamar = uow.kamar.get_by_id(reservasi.id_kamar, for_update=True)
                status_lama = reservasi.status_reservasi

                # Cegah revert ke Check-In apabila kamar sudah terlanjur dipakai tamu lain
                if status_baru == "Check-In" and status_lama != "Check-In":
                    if kamar.status_kamar == "Terisi":
                        raise ValueError(f"Kamar {kamar.nomor_kamar} saat ini sedang terisi oleh reservasi lain.")

                uow.reservasi.update_status(reservasi, status_baru)

                if status_baru == "Check-In":
                    uow.kamar.update_status(kamar, "Terisi")
                elif status_baru == "Check-Out":
                    uow.kamar.update_status(kamar, "Dibersihkan")
                elif status_baru in ("Batal", "Booking"):
                    if status_lama in ("Check-In", "Check-Out"):
                        uow.kamar.update_status(kamar, "Tersedia")

                uow.commit()
                return True, f"Status Reservasi #{id_reservasi:03d} diubah menjadi '{status_baru}' (Kamar {kamar.nomor_kamar}: {kamar.status_kamar})."
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL UPDATE] {err}"

    def edit_reservasi_uow(self, id_reservasi: int, id_tamu: int, id_kamar_baru: int,
                           tgl_checkin_str: str, tgl_checkout_str: str, status_baru: str):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                reservasi = uow.reservasi.get_by_id(id_reservasi)
                if not reservasi:
                    raise ValueError(f"Reservasi #{id_reservasi:03d} tidak ditemukan.")

                tamu = uow.tamu.get_by_id(id_tamu)
                if not tamu:
                    raise ValueError("Data tamu tidak ditemukan.")

                tgl_in = date.fromisoformat(tgl_checkin_str)
                tgl_out = date.fromisoformat(tgl_checkout_str)
                jumlah_hari = (tgl_out - tgl_in).days
                if jumlah_hari <= 0:
                    raise ValueError("Tanggal check-out harus setelah tanggal check-in.")

                id_kamar_lama = reservasi.id_kamar
                status_lama = reservasi.status_reservasi

                kamar_lama = uow.kamar.get_by_id(id_kamar_lama, for_update=True)
                kamar_baru = (
                    kamar_lama if id_kamar_baru == id_kamar_lama
                    else uow.kamar.get_by_id(id_kamar_baru, for_update=True)
                )
                if not kamar_baru:
                    raise ValueError("Kamar tujuan tidak ditemukan.")

                # Validasi ketersediaan jika pindah kamar atau mengaktifkan Check-In
                if id_kamar_baru != id_kamar_lama:
                    if status_baru == "Check-In" and kamar_baru.status_kamar != "Tersedia":
                        raise ValueError(f"Kamar {kamar_baru.nomor_kamar} sedang berstatus '{kamar_baru.status_kamar}'.")
                    if status_lama == "Check-In" and kamar_lama:
                        uow.kamar.update_status(kamar_lama, "Tersedia")
                else:
                    if status_baru == "Check-In" and status_lama != "Check-In" and kamar_baru.status_kamar == "Terisi":
                        raise ValueError(f"Kamar {kamar_baru.nomor_kamar} saat ini sedang terisi oleh tamu lain.")

                tipe = uow.tipe_kamar.get_by_id(kamar_baru.id_tipe)
                total_bayar = Decimal(jumlah_hari) * tipe.harga_per_malam

                uow.reservasi.update(
                    reservasi, id_tamu, id_kamar_baru,
                    tgl_in, tgl_out, jumlah_hari, status_baru, total_bayar
                )

                if status_baru == "Check-In":
                    uow.kamar.update_status(kamar_baru, "Terisi")
                elif status_baru == "Check-Out":
                    uow.kamar.update_status(kamar_baru, "Dibersihkan")
                elif status_baru in ("Batal", "Booking"):
                    if id_kamar_baru == id_kamar_lama and status_lama in ("Check-In", "Check-Out"):
                        uow.kamar.update_status(kamar_baru, "Tersedia")

                uow.commit()
                return True, f"Data Reservasi #{id_reservasi:03d} berhasil diperbarui (Total: Rp {total_bayar:,.0f})."
        except IntegrityError as ie:
            return False, f"[CONSTRAINT DB] Pelanggaran keunikan kandidat kunci: {ie.orig}"
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL EDIT RESERVASI] {err}"

    def hapus_reservasi(self, id_reservasi: int):
        try:
            with SqlAlchemyUnitOfWork() as uow:
                reservasi = uow.reservasi.get_by_id(id_reservasi)
                if not reservasi:
                    raise ValueError(f"Reservasi #{id_reservasi:03d} tidak ditemukan.")

                kamar = uow.kamar.get_by_id(reservasi.id_kamar, for_update=True)
                if reservasi.status_reservasi == "Check-In" and kamar:
                    uow.kamar.update_status(kamar, "Tersedia")

                uow.reservasi.delete(reservasi)
                uow.commit()
                return True, f"Data Reservasi #{id_reservasi:03d} berhasil dihapus."
        except (ValueError, SQLAlchemyError) as err:
            return False, f"[GAGAL HAPUS RESERVASI] {err}"