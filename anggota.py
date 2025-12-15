import pymysql.cursors
from connection import get_connection

class Anggota:
    def __init__(self, id_anggota, username, nama, alamat, no_telp, password, jenis_kelamin, level):
        self.id_anggota = id_anggota
        self.username = username
        self.nama = nama
        self.alamat = alamat
        self.no_telp = no_telp
        self.password = password
        self.jenis_kelamin = jenis_kelamin
        self.level = level

    @staticmethod
    def get_profil_by_username(username):
        sql = """SELECT a.nama, a.username, a.alamat, a.no_telp, a.jenis_kelamin, a.level, a.id_anggota, m.prodi, k.divisi FROM anggota a LEFT JOIN mahasiswa m ON a.id_anggota = m.id_anggota_fk
                 LEFT JOIN karyawan k ON a.id_anggota = k.id_anggota_fk WHERE a.username = %s"""
        conn = get_connection()
        if not conn: return None
        cursor = conn.cursor(pymysql.cursors.DictCursor) 
        try:
            cursor.execute(sql, (username,))
            return cursor.fetchone()
        except Exception:
            return None
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def tambahAnggota(cls, nama, username, password, alamat, no_telp, jenis_kelamin, level, cursor=None):
        if cursor:
            sql = """INSERT INTO anggota (username, password, nama, alamat, no_telp, jenis_kelamin, level) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (username, password, nama, alamat, no_telp, jenis_kelamin, level))
            return cursor.lastrowid

        conn = get_connection()
        if not conn: 
            return None, "Koneksi gagal"
        local_cursor = conn.cursor()
        try:
            sql = """INSERT INTO anggota (username, password, nama, alamat, no_telp, jenis_kelamin, level) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            local_cursor.execute(sql, (username, password, nama, alamat, no_telp, jenis_kelamin, level))
            id_anggota_baru = local_cursor.lastrowid
            conn.commit()
            return id_anggota_baru, f"Data anggota '{nama}' berhasil ditambahkan."
        except Exception as e:
            conn.rollback()
            return None, f"Error: {e}"
        finally:
            local_cursor.close()
            conn.close()
                                                
    @classmethod
    def update_data(cls, id_anggota, nama=None, alamat=None, no_telp=None, password=None, level=None, data_spesifik=None, username=None, jenis_kelamin=None):
        conn = get_connection()
        if not conn:
            return False, "Koneksi gagal"

        cursor = conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute("SELECT level FROM anggota WHERE id_anggota = %s", (id_anggota,))
            current_data = cursor.fetchone()
            if not current_data:
                return False, "Anggota dengan ID tersebut tidak ditemukan."
            
            current_level = current_data['level'].lower()
            new_level = level.lower() if level and level.strip() else current_level
            if new_level != current_level:
                if current_level == 'karyawan':
                    cursor.execute("DELETE FROM karyawan WHERE id_anggota_fk = %s", (id_anggota,))
                elif current_level == 'mahasiswa':
                    cursor.execute("DELETE FROM mahasiswa WHERE id_anggota_fk = %s", (id_anggota,))

                if data_spesifik and data_spesifik.strip():
                    if new_level == 'karyawan':
                        Karyawan._simpan_data_spesifik(cursor, id_anggota, data_spesifik.strip())
                    elif new_level == 'mahasiswa':
                        Mahasiswa._simpan_data_spesifik(cursor, id_anggota, data_spesifik.strip())

            updates = {}
            if nama is not None and nama.strip(): updates['nama'] = nama.strip()
            if alamat is not None and alamat.strip(): updates['alamat'] = alamat.strip()
            if no_telp is not None and no_telp.strip(): updates['no_telp'] = no_telp.strip()
            if password is not None and password.strip(): updates['password'] = password.strip()
            if username is not None and username.strip(): updates['username'] = username.strip()
            if jenis_kelamin is not None and jenis_kelamin.strip(): updates['jenis_kelamin'] = jenis_kelamin.strip()
            
            if new_level != current_level:
                updates['level'] = new_level
            if updates:
                set_clauses = [f"{key} = %s" for key in updates.keys()]
                query = "UPDATE anggota SET " + ", ".join(set_clauses) + " WHERE id_anggota = %s"
                params = list(updates.values()) + [id_anggota]
                cursor.execute(query, params)

            conn.commit()
            return True, "Data anggota berhasil diperbarui."
        except Exception as e:
            conn.rollback()
            import traceback
            print(f"Error saat update data: {e}\n{traceback.format_exc()}")
            return False, f"Terjadi kesalahan database: {e}"
        finally:
            cursor.close()
            conn.close()
                                    
    @classmethod
    def hapus_data(cls, id_anggota):
        conn = get_connection()
        if not conn: 
            return False, "Koneksi gagal"
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_mahasiswa FROM mahasiswa WHERE id_anggota_fk = %s", (id_anggota,))
            mahasiswa_result = cursor.fetchone()
            if mahasiswa_result:
                id_mahasiswa = mahasiswa_result['id_mahasiswa']
                cursor.execute("DELETE FROM peminjaman WHERE id_mahasiswa_fk = %s", (id_mahasiswa,))

            cursor.execute("DELETE FROM karyawan WHERE id_anggota_fk = %s", (id_anggota,))
            cursor.execute("DELETE FROM mahasiswa WHERE id_anggota_fk = %s", (id_anggota,))
            cursor.execute("DELETE FROM anggota WHERE id_anggota = %s", (id_anggota,))
            if cursor.rowcount == 0:
                conn.rollback()
                return False, "Tidak ada anggota dengan ID tersebut yang dihapus."
            conn.commit()
            return True, f"Data anggota dengan ID {id_anggota} berhasil dihapus."
            
        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan saat menghapus data: {e}"
        finally:
            cursor.close()
            conn.close()
                                
    @staticmethod
    def otentikasi(username, password):
        sql = """SELECT a.*, k.id_karyawan, k.divisi, m.id_mahasiswa, m.prodi FROM anggota a LEFT JOIN karyawan k ON a.id_anggota = k.id_anggota_fk
                 LEFT JOIN mahasiswa m ON a.id_anggota = m.id_anggota_fk WHERE a.username = %s AND a.password = %s"""
        conn = get_connection()
        if not conn: return None
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute(sql, (username, password))
            data = cursor.fetchone()
            if not data: return None
            if data['level'].lower() == 'karyawan':
                return Karyawan(data['id_anggota'], data['id_karyawan'], data['username'], data['password'], data['nama'], data['alamat'], data['no_telp'], data['jenis_kelamin'], data['level'], data['divisi'])
            elif data['level'].lower() == 'mahasiswa':
                return Mahasiswa(data['id_anggota'], data['id_mahasiswa'], data['username'], data['password'], data['nama'], data['alamat'], data['no_telp'], data['jenis_kelamin'], data['level'], data['prodi'])
            return None
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def get_all_anggota(cls):
        conn = get_connection()
        if not conn: return []
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        sql = """SELECT a.id_anggota, a.nama, a.username, a.level, a.jenis_kelamin,m.prodi, k.divisi FROM anggota a
            LEFT JOIN mahasiswa m ON a.id_anggota = m.id_anggota_fk LEFT JOIN karyawan k ON a.id_anggota = k.id_anggota_fk ORDER BY a.nama"""
        try:
            cursor.execute(sql)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error mengambil semua data anggota: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
            
    @classmethod
    def get_by_id(cls, anggota_id):
        conn = get_connection()
        if not conn: return None
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        sql = """SELECT a.id_anggota, a.nama, a.username, a.level, a.jenis_kelamin, a.alamat, a.no_telp, m.prodi, k.divisi FROM anggota a LEFT JOIN mahasiswa m ON a.id_anggota = m.id_anggota_fk
            LEFT JOIN karyawan k ON a.id_anggota = k.id_anggota_fk WHERE a.id_anggota = %s"""
        try:
            cursor.execute(sql, (anggota_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Error mengambil data anggota by ID: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

class Karyawan(Anggota):
    def __init__(self, id_anggota, id_karyawan, username, password, nama, alamat, no_telp, jenis_kelamin, level, divisi):
        super().__init__(id_anggota, username, nama, alamat, no_telp, password, jenis_kelamin, level)
        self.id_karyawan = id_karyawan
        self.divisi = divisi

    @classmethod
    def tambahKaryawan(cls, nama, username, password, alamat, no_telp, jenis_kelamin, divisi):
        conn = get_connection()
        if not conn:
            return False, "Koneksi database gagal."

        conn.autocommit(False)
        cursor = conn.cursor()
        try:
            id_anggota_baru = Anggota.tambahAnggota(
                nama, username, password, alamat, no_telp, jenis_kelamin, 'karyawan', cursor=cursor
            )
            cursor.execute("INSERT INTO karyawan (id_anggota_fk, divisi) VALUES (%s, %s)", (id_anggota_baru, divisi))
            conn.commit()
            return True, f"Karyawan '{nama}' berhasil ditambahkan."

        except Exception as e:
            import traceback
            traceback.print_exc()          
            conn.rollback()
            
            error_message = str(e)
            if "Duplicate entry" in error_message and "username" in error_message:
                return False, f"Error: Username '{username}' sudah digunakan. Silakan pilih username lain."
            else:
                return False, f"Terjadi kesalahan sistem: {e}"
        
        finally:
            cursor.close()
            conn.close()
                            
    def editProfil(self, nama=None, alamat=None, no_telp=None, password=None, divisi=None):
        conn = get_connection()
        if not conn: 
            return False, "Koneksi gagal"
        cursor = conn.cursor()
        try:
            updates = {}
            if nama is not None and nama != self.nama: updates['nama'] = nama
            if alamat is not None and alamat != self.alamat: updates['alamat'] = alamat
            if no_telp is not None and no_telp != self.no_telp: updates['no_telp'] = no_telp
            if password is not None and password != self.password: updates['password'] = password

            if updates:
                set_clauses = [f"{k} = %s" for k in updates.keys()]
                query = "UPDATE anggota SET " + ", ".join(set_clauses) + " WHERE id_anggota = %s"
                params = list(updates.values()) + [self.id_anggota]
                cursor.execute(query, params)
                for key, value in updates.items():
                    setattr(self, key, value)

            update_divisi = False
            if divisi is not None and divisi.strip() and divisi != self.divisi:
                update_divisi = True
                cursor.execute("UPDATE karyawan SET divisi = %s WHERE id_karyawan = %s", (divisi.strip(), self.id_karyawan))
                self.divisi = divisi.strip()
            
            if not updates and not update_divisi:
                return False, "Tidak ada data yang diubah."

            conn.commit()
            return True, "Data karyawan berhasil diperbarui."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()
            
    def catatPeminjaman(self, id_mahasiswa, id_buku):
        from perpustakaan import Peminjaman
        return Peminjaman.catatPeminjaman(id_mahasiswa, id_buku)

    def ubahStatusPengembalian(self, id_peminjaman):
        from perpustakaan import Peminjaman
        return Peminjaman.prosesPengembalian(id_peminjaman)

    def lihatSemuaPeminjaman(self):
        from perpustakaan import Peminjaman
        return Peminjaman.lihatSemuaPeminjaman()

    def tambahBuku(self, judul, penulis, penerbit, tahun, stok):
        from perpustakaan import Buku
        return Buku.tambahBuku(judul, penulis, penerbit, tahun, stok)

    def editDataBuku(self, id_buku, judul_buku=None, penulis=None, penerbit=None, tahun_terbit=None, jumlah_stok=None):
        from perpustakaan import Buku
        return Buku.editDataBuku(id_buku, judul_buku, penulis, penerbit, tahun_terbit, jumlah_stok)

    def hapusBuku(self, id_buku):
        from perpustakaan import Buku
        return Buku.hapusBuku(id_buku)
    
    @classmethod
    def _simpan_data_spesifik(cls, cursor, id_anggota_fk, divisi):
        try:
            query = """INSERT INTO karyawan (id_anggota_fk, divisi) VALUES (%s, %s) ON DUPLICATE KEY UPDATE divisi = %s"""
            cursor.execute(query, (id_anggota_fk, divisi, divisi))
        except Exception as e:
            raise Exception(f"Gagal memperbarui data karyawan: {e}")
            
            
class Mahasiswa(Anggota):
    def __init__(self, id_anggota, id_mahasiswa, username, password, nama, alamat, no_telp, jenis_kelamin, level, prodi):
        super().__init__(id_anggota, username, nama, alamat, no_telp, password, jenis_kelamin, level)
        self.id_mahasiswa = id_mahasiswa
        self.prodi = prodi

    @classmethod
    def tambahMahasiswa(cls, nama, username, password, alamat, no_telp, jenis_kelamin, prodi):
        conn = get_connection()
        if not conn:
            return False, "Koneksi database gagal."

        conn.autocommit(False)
        cursor = conn.cursor()
        try:
            id_anggota_baru = Anggota.tambahAnggota(
                nama, username, password, alamat, no_telp, jenis_kelamin, 'mahasiswa', cursor=cursor
            )
            cursor.execute("INSERT INTO mahasiswa (id_anggota_fk, prodi) VALUES (%s, %s)", (id_anggota_baru, prodi))
            conn.commit()
            return True, f"Mahasiswa '{nama}' berhasil ditambahkan."

        except Exception as e:
            import traceback
            traceback.print_exc() 
            conn.rollback()
            
            error_message = str(e)
            if "Duplicate entry" in error_message and "username" in error_message:
                return False, f"Error: Username '{username}' sudah digunakan. Silakan pilih username lain."
            else:
                return False, f"Terjadi kesalahan sistem: {e}"
        
        finally:
            cursor.close()
            conn.close()
            
    def editProfil(self, nama=None, alamat=None, no_telp=None, password=None, prodi=None):
        conn = get_connection()
        if not conn: 
            return False, "Koneksi gagal"
        cursor = conn.cursor()
        try:
            updates_anggota = {}
            if nama is not None and nama.strip() and nama.strip() != self.nama:
                updates_anggota['nama'] = nama.strip()
            if alamat is not None and alamat.strip() and alamat.strip() != self.alamat:
                updates_anggota['alamat'] = alamat.strip()
            if no_telp is not None and no_telp.strip() and no_telp.strip() != self.no_telp:
                updates_anggota['no_telp'] = no_telp.strip()
            if password is not None and password.strip() and password.strip() != self.password:
                updates_anggota['password'] = password.strip()

            prodi_changed = False
            if prodi is not None and prodi.strip() and prodi.strip() != self.prodi:
                prodi_changed = True
            if not updates_anggota and not prodi_changed:
                return False, "Tidak ada data yang diubah."
            if updates_anggota:
                set_clauses = [f"{k} = %s" for k in updates_anggota.keys()]
                query = "UPDATE anggota SET " + ", ".join(set_clauses) + " WHERE id_anggota = %s"
                params = list(updates_anggota.values()) + [self.id_anggota]
                cursor.execute(query, params)
            if prodi_changed:
                query_mhs = """INSERT INTO mahasiswa (id_anggota_fk, prodi) VALUES (%s, %s) ON DUPLICATE KEY UPDATE prodi = %s"""
                cursor.execute(query_mhs, (self.id_anggota, prodi.strip(), prodi.strip()))

            if 'nama' in updates_anggota: self.nama = updates_anggota['nama']
            if 'alamat' in updates_anggota: self.alamat = updates_anggota['alamat']
            if 'no_telp' in updates_anggota: self.no_telp = updates_anggota['no_telp']
            if 'password' in updates_anggota: self.password = updates_anggota['password']
            if prodi_changed: self.prodi = prodi.strip()

            conn.commit()
            return True, "Profil mahasiswa berhasil diperbarui."
        except Exception as e:
            conn.rollback()
            return False, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()
                        
    def lihatRiwayat(self):
        from perpustakaan import Peminjaman
        return Peminjaman.tampilkan_untuk_mahasiswa(self.id_anggota)
    
    def pinjamBuku(self, id_buku):
        from perpustakaan import Peminjaman
        return Peminjaman.catatPeminjaman(self.id_mahasiswa, id_buku)

    @staticmethod
    def cekAda(id_mahasiswa):
        conn = get_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT 1 FROM mahasiswa WHERE id_mahasiswa = %s LIMIT 1", (id_mahasiswa,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()
            conn.close()
            
    @classmethod
    def _simpan_data_spesifik(cls, cursor, id_anggota_fk, prodi):
        try:
            query = """INSERT INTO mahasiswa (id_anggota_fk, prodi) VALUES (%s, %s) ON DUPLICATE KEY UPDATE prodi = %s"""
            cursor.execute(query, (id_anggota_fk, prodi, prodi))
        except Exception as e:
            raise Exception(f"Gagal memperbarui data mahasiswa: {e}")