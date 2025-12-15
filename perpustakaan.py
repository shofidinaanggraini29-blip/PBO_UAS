import pymysql.cursors
from datetime import date, timedelta
from connection import get_connection
from anggota import Mahasiswa

class Buku:
    def __init__(self, id_buku=None, judul_buku=None, penulis=None, penerbit=None, tahun_terbit=None, jumlah_stok=None):
        self.id_buku = id_buku
        self.judul_buku = judul_buku
        self.penulis = penulis
        self.penerbit = penerbit
        self.tahun_terbit = tahun_terbit
        self.jumlah_stok = jumlah_stok

    @classmethod
    def getBukuById(cls, id_buku):
        conn = get_connection()
        if not conn: return None
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute("SELECT * FROM buku WHERE id_buku = %s", (id_buku,))
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def tambahBuku(cls, judul, penulis, penerbit, tahun, stok):
        conn = get_connection()
        if not conn: return False, "Koneksi gagal"
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO buku (judul_buku, penulis, penerbit, tahun_terbit, jumlah_stok) VALUES (%s, %s, %s, %s, %s)",
                           (judul, penulis, penerbit, tahun, stok))
            conn.commit()
            return True, "Buku berhasil ditambahkan."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def editDataBuku(cls, id_buku, judul_buku=None, penulis=None, penerbit=None, tahun_terbit=None, jumlah_stok=None):
        conn = get_connection()
        if not conn: return False, "Koneksi gagal"
        cursor = conn.cursor()
        
        updates = {}
        if judul_buku is not None: updates['judul_buku'] = judul_buku
        if penulis is not None: updates['penulis'] = penulis
        if penerbit is not None: updates['penerbit'] = penerbit
        if tahun_terbit is not None: updates['tahun_terbit'] = tahun_terbit
        if jumlah_stok is not None: updates['jumlah_stok'] = jumlah_stok

        if not updates: return False, "Tidak ada data yang diubah."
        
        set_parts = [f"{k} = %s" for k in updates.keys()]
        values = list(updates.values())
        sql = f"UPDATE buku SET {', '.join(set_parts)} WHERE id_buku = %s"
        values.append(id_buku)
        
        try:
            cursor.execute(sql, tuple(values))
            conn.commit()
            return True, "Data buku berhasil diupdate."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def hapusBuku(cls, id_buku):
        conn = get_connection()
        if not conn: return False, "Koneksi gagal"
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM buku WHERE id_buku = %s", (id_buku,))
            conn.commit()
            return True, "Buku berhasil dihapus."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def ubahStok(cls, id_buku, perubahan, cursor):
        cursor.execute("SELECT jumlah_stok FROM buku WHERE id_buku = %s FOR UPDATE", (id_buku,))
        buku = cursor.fetchone()
        if not buku: return False, "Buku tidak ditemukan."
        
        stok_lama = buku['jumlah_stok']
        stok_baru = stok_lama + perubahan
        
        if stok_baru < 0: 
            return False, "Stok tidak mencukupi."
            
        cursor.execute("UPDATE buku SET jumlah_stok = %s WHERE id_buku = %s", (stok_baru, id_buku))
        return True, "Stok berhasil diperbarui."

    @classmethod
    def getAllBuku(cls):
        conn = get_connection()
        if not conn: return []
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute("SELECT * FROM buku ORDER BY judul_buku")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error mengambil semua data buku: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
                        
class Peminjaman:
    def __init__(self, id_peminjaman=None, id_mahasiswa_fk=None, id_buku_fk=None, tgl_pinjam=None, status_pinjam=None):
        self.id_peminjaman = id_peminjaman
        self.id_mahasiswa_fk = id_mahasiswa_fk
        self.id_buku_fk = id_buku_fk
        self.tgl_pinjam = tgl_pinjam
        self.status_pinjam = status_pinjam

    @staticmethod
    def hitungDeadline(tgl_pinjam):
        return tgl_pinjam + timedelta(days=7)

    @classmethod
    def catatPeminjaman(cls, id_mahasiswa, id_buku):
        if not Mahasiswa.cekAda(id_mahasiswa):
            return False, "ID Mahasiswa tidak ditemukan."
        buku_data = Buku.getBukuById(id_buku)
        if not buku_data or int(buku_data.get('jumlah_stok', 0)) <= 0:
            return False, "Buku tidak tersedia atau stok habis."
        conn = get_connection()
        if not conn: return False, "Koneksi gagal"
        
        cursor = conn.cursor(pymysql.cursors.DictCursor) 
        try:
            result, msg = Buku.ubahStok(id_buku, -1, cursor)
            if not result:
                conn.rollback()
                return False, f"Peminjaman gagal: {msg}"
            cursor.execute("INSERT INTO peminjaman (id_mahasiswa_fk, id_buku_fk, tgl_pinjam, status_pinjam) VALUES (%s, %s, %s, %s)",
                           (id_mahasiswa, id_buku, date.today(), 'Dipinjam'))
            conn.commit()
            return True, "Peminjaman berhasil dicatat."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def prosesPengembalian(cls, id_peminjaman):
        conn = get_connection()
        if not conn: return False, "Koneksi gagal"
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute("SELECT id_buku_fk, status_pinjam FROM peminjaman WHERE id_peminjaman = %s FOR UPDATE", (id_peminjaman,))
            peminjaman = cursor.fetchone()     
            if not peminjaman or peminjaman['status_pinjam'] == 'Dikembalikan': 
                return False, "Peminjaman tidak valid atau sudah dikembalikan."
            cursor.execute("UPDATE peminjaman SET tgl_pengembalian = %s, status_pinjam = 'Dikembalikan' WHERE id_peminjaman = %s", (date.today(), id_peminjaman))
            result, msg = Buku.ubahStok(peminjaman['id_buku_fk'], 1, cursor)
            if not result:
                conn.rollback()
                return False, f"Pengembalian gagal: {msg}"
            conn.commit()
            return True, "Pengembalian berhasil diproses."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def lihatSemuaPeminjaman(cls):
        conn = get_connection()
        if not conn: return []
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        sql = """SELECT p.id_peminjaman, a.nama AS nama_mahasiswa, b.judul_buku, p.tgl_pinjam, p.tgl_pengembalian, p.status_pinjam FROM peminjaman p JOIN buku b ON p.id_buku_fk = b.id_buku JOIN mahasiswa m ON p.id_mahasiswa_fk = m.id_mahasiswa
                 JOIN anggota a ON m.id_anggota_fk = a.id_anggota ORDER BY p.id_peminjaman DESC"""
        try:
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def tampilkan_untuk_mahasiswa(id_anggota):
        conn = get_connection()
        if not conn: return []
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        sql = """SELECT p.id_peminjaman, b.judul_buku, p.tgl_pinjam, p.tgl_pengembalian, p.status_pinjam FROM peminjaman p JOIN mahasiswa m ON p.id_mahasiswa_fk = m.id_mahasiswa JOIN buku b ON p.id_buku_fk = b.id_buku
            WHERE m.id_anggota_fk = %s ORDER BY p.tgl_pinjam DESC"""
        try:
            cursor.execute(sql, (id_anggota,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error mengambil riwayat peminjaman: {e}")
            return []
        finally:
            cursor.close()
            conn.close()