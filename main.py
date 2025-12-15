from anggota import Anggota, Karyawan, Mahasiswa
from perpustakaan import Buku, Peminjaman
from connection import get_connection

def show_main_menu():
    print("\n==================================")
    print("  SISTEM INFORMASI PERPUSTAKAAN PBO")
    print("==================================")
    print("1) Login sebagai Karyawan/Mahasiswa") 
    print("2) Keluar")
    print("==================================")

def tampilkan_buku(filter_stok=False):
    buku_list = Buku.getAllBuku()  
    if not buku_list:
        print("Tidak ada data buku.")
        return
        
    print("\n--- DATA BUKU ---")
    print(f"{'ID':<5}{'Judul':<25}{'Penulis':<20}{'Stok':<10}")
    print("-" * 60)
    
    for buku in buku_list:
        if filter_stok and int(buku.get('jumlah_stok', 0)) <= 0:
            continue
        print(f"{buku['id_buku']:<5}{buku['judul_buku'][:24]:<25}{buku['penulis'][:19]:<20}{buku['jumlah_stok']:<10}")

def tampilkan_data_peminjaman():
    peminjaman_list = Peminjaman.lihatSemuaPeminjaman()
    
    if not peminjaman_list:
        print("Tidak ada data peminjaman.")
        return
        
    print("\n--- DATA PEMINJAMAN ---")
    print(f"{'ID':<5}{'Nama Mahasiswa':<20}{'Judul Buku':<25}{'Tgl Pinjam':<12}{'Status':<15}")
    print("-" * 80)
    
    for p in peminjaman_list:
        print(f"{p['id_peminjaman']:<5}{p['nama_mahasiswa'][:19]:<20}{p['judul_buku'][:24]:<25}{str(p['tgl_pinjam']):<12}{p['status_pinjam']:<15}")

def tampilkan_semua_anggota():
    anggota_list = Anggota.get_all_anggota()
    if not anggota_list:
        print("Tidak ada data anggota.")
        return
        
    print("\n--- DATA ANGGOTA ---")
    print(f"{'ID':<5}{'Nama':<20}{'Username':<15}{'Level':<10}{'Jenis Kelamin':<12}{'Divisi/Prodi':<15}")
    print("-" * 80)
    for anggota in anggota_list:
        if anggota.get('level', '').lower() == 'mahasiswa':
            detail = anggota.get('prodi') or '-'
        else:
            detail = anggota.get('divisi') or '-'
            
        print(f"{anggota['id_anggota']:<5}{anggota['nama'][:19]:<20}{anggota['username'][:14]:<15}{anggota['level']:<10}{anggota['jenis_kelamin']:<12}{str(detail)[:14]:<15}")

def menu_kelola_anggota(karyawan_obj):
    while True:
        print("\n--- Sub-Menu Kelola Anggota ---")
        print("1. Tampilkan Semua Anggota")
        print("2. Tambah Anggota")
        print("3. Update Data Anggota")
        print("4. Hapus Anggota")
        print("5. Kembali ke Menu Karyawan")      
        pilihan = input("Pilih menu kelola anggota (1-5): ")

        if pilihan == '1':
            tampilkan_semua_anggota()

        elif pilihan == '2':
            print("\n--- TAMBAH ANGGOTA BARU ---")
            nama = input("Nama: ")
            username = input("Username: ")
            password = input("Password: ")
            alamat = input("Alamat: ")
            no_telp = input("No. Telp: ")
            jenis_kelamin = input("Jenis Kelamin (Laki-laki/Perempuan): ")
            
            print("\nPilih Level Anggota:")
            print("1. Karyawan")
            print("2. Mahasiswa")
            level_pilihan = input("Masukkan pilihan level (1/2): ")
            
            level = 'karyawan' if level_pilihan == '1' else 'mahasiswa'
            data_spesifik = None

            if level == 'karyawan':
                data_spesifik = input("Divisi: ")
            else:
                data_spesifik = input("Prodi: ")

            id_anggota_baru, msg = Anggota.tambahAnggota(nama, username, password, alamat, no_telp, jenis_kelamin, level)
            print(msg)

            if id_anggota_baru:
                if level == 'karyawan':
                    result, msg = Karyawan.tambahKaryawan(id_anggota_baru, data_spesifik)
                    print(msg)
                elif level == 'mahasiswa':
                    result, msg = Mahasiswa.tambahMahasiswa(id_anggota_baru, data_spesifik)
                    print(msg)

        elif pilihan == '3':
            print("\n--- UPDATE DATA ANGGOTA ---")
            tampilkan_semua_anggota()
            try:
                id_anggota = int(input("Masukkan ID Anggota yang akan diubah: "))
                
                data_lama = Anggota.get_by_id(id_anggota)
                if not data_lama:
                    print("Anggota tidak ditemukan.")
                    continue

                print(f"\nData Lama: Nama={data_lama['nama']}, Level={data_lama['level']}")
                
                nama = input(f"Nama baru ({data_lama['nama']}): ").strip() or None
                alamat = input(f"Alamat baru ({data_lama['alamat']}): ").strip() or None
                no_telp = input(f"No. Telp baru ({data_lama['no_telp']}): ").strip() or None
                password = input("Password baru (kosongkan jika tidak diubah): ").strip() or None
                username = input(f"Username baru ({data_lama['username']}): ").strip() or None
                jenis_kelamin = input(f"Jenis Kelamin baru ({data_lama['jenis_kelamin']}): ").strip() or None
                
                print("\nPilih Level Baru:")
                print("1. Karyawan")
                print("2. Mahasiswa")
                print("3. Tidak Ubah Level")
                level_pilihan = input("Masukkan pilihan (1/2/3): ")
                
                level = None
                data_spesifik = None
                if level_pilihan == '1':
                    level = 'karyawan'
                    data_spesifik = input("Divisi baru: ").strip() or None
                elif level_pilihan == '2':
                    level = 'mahasiswa'
                    data_spesifik = input("Prodi baru: ").strip() or None

                result, message = Anggota.update_data(
                    id_anggota, nama=nama, alamat=alamat, no_telp=no_telp, 
                    password=password, level=level, data_spesifik=data_spesifik, username=username, jenis_kelamin=jenis_kelamin
                )
                print(message)

            except ValueError:
                print("ID Anggota harus berupa angka.")
                
        elif pilihan == '4':
            print("\n--- HAPUS ANGGOTA ---")
            tampilkan_semua_anggota()
            try:
                id_anggota = int(input("Masukkan ID Anggota yang akan dihapus: "))
                result, message = Anggota.hapus_data(id_anggota)
                print(message)

            except ValueError:
                print("Input ID harus berupa angka.")
        
        elif pilihan == '5':
            break
        else:
            print("Pilihan tidak valid.")

def menu_karyawan(karyawan_obj):
    while True:
        print(f"\n=== Menu Karyawan ({karyawan_obj.username}) ===")
        print("1. Edit Profil")
        print("2. Kelola Buku")
        print("3. Kelola Anggota")
        print("4. Catat Pengembalian") 
        print("5. Lihat Seluruh Data Peminjaman")
        print("6. Logout")       
        pilihan = input("Masukkan pilihan menu (1-6): ")
        
        if pilihan == '1': 
            print("\n--- EDIT PROFIL KARYAWAN ---")
            profil = Anggota.get_profil_by_username(karyawan_obj.username)
            if profil:
                print(f"Nama: {profil['nama']}")
                print(f"Username: {profil['username']}")
                print(f"Alamat: {profil['alamat']}")
                print(f"No. Telp: {profil['no_telp']}")
                print(f"Divisi: {profil['divisi']}")
            
            nama = input("Nama baru (kosongkan jika tidak diubah): ").strip() or None
            alamat = input("Alamat baru (kosongkan jika tidak diubah): ").strip() or None
            no_telp = input("Nomor Telepon baru (kosongkan jika tidak diubah): ").strip() or None
            password = input("Password baru (kosongkan jika tidak diubah): ").strip() or None
            divisi = input("Divisi baru (kosongkan jika tidak diubah): ").strip() or None
            
            result, message = karyawan_obj.editProfil(nama=nama, alamat=alamat, no_telp=no_telp, password=password, divisi=divisi)
            print(message)
            
            profil = Anggota.get_profil_by_username(karyawan_obj.username)
            if profil:
                print("\n--- Profil Setelah Update ---")
                print(f"Nama: {profil['nama']}")
                print(f"Username: {profil['username']}")
                print(f"Alamat: {profil['alamat']}")
                print(f"No. Telp: {profil['no_telp']}")
                print(f"Divisi: {profil['divisi']}")

        elif pilihan == '2': 
            menu_kelola_buku(karyawan_obj)

        elif pilihan == '3': 
            menu_kelola_anggota(karyawan_obj)

        elif pilihan == '4': 
            print("\n--- CATAT PENGEMBALIAN BUKU ---")
            tampilkan_data_peminjaman() 
            try:
                id_peminjaman = int(input("ID Peminjaman yang dikembalikan: "))
                result, message = karyawan_obj.ubahStatusPengembalian(id_peminjaman)
                print(message)
            except ValueError:
                print("Input ID harus berupa angka.")

        elif pilihan == '5': 
            tampilkan_data_peminjaman()

        elif pilihan == '6': 
            print(f"Karyawan '{karyawan_obj.username}' logout.")
            break
        else:
            print("Pilihan tidak valid.")
        
def menu_kelola_buku(karyawan_obj):
    while True:
        print("\n--- Sub-Menu Kelola Buku ---")
        print("1. Tampilkan Semua Buku") 
        print("2. Tambah Buku")
        print("3. Update Data Buku") 
        print("4. Hapus Buku")
        print("5. Kembali ke Menu Karyawan")       
        pilihan = input("Pilih menu kelola buku (1-5): ")

        if pilihan == '1':
            tampilkan_buku(filter_stok=False) 
        elif pilihan == '2':
            print("\n--- TAMBAH BUKU ---")
            judul = input("Judul: ")
            penulis = input("Penulis: ")
            penerbit = input("Penerbit: ")
            tahun = input("Tahun Terbit (YYYY-MM-DD): ")
            try:
                stok = int(input("Jumlah Stok: "))
                result, message = karyawan_obj.tambahBuku(judul, penulis, penerbit, tahun, stok)
                print(message)
            except ValueError:
                print("Stok harus berupa angka.")
        
        elif pilihan == '3':
            print("\n--- UPDATE DATA BUKU ---")
            tampilkan_buku(filter_stok=False)
            try:
                id_buku = int(input("Masukkan ID Buku yang akan diubah: "))
                judul = input("Judul baru (kosongkan jika tidak diubah): ").strip() or None
                penulis = input("Penulis baru (kosongkan jika tidak diubah): ").strip() or None
                penerbit = input("Penerbit baru (kosongkan jika tidak diubah): ").strip() or None
                tahun = input("Tahun Terbit baru (YYYY-MM-DD, kosongkan jika tidak diubah): ").strip() or None
                stok_str = input("Stok baru (kosongkan jika tidak diubah): ").strip()
                stok = int(stok_str) if stok_str else None
                
                result, message = karyawan_obj.editDataBuku(id_buku, judul, penulis, penerbit, tahun, stok)
                print(message)
                
            except ValueError:
                print("ID Buku dan Stok harus berupa angka.")
                
        elif pilihan == '4':
            print("\n--- HAPUS BUKU ---")
            tampilkan_buku(filter_stok=False)
            try:
                id_buku = int(input("ID Buku yang akan dihapus: "))
                result, message = karyawan_obj.hapusBuku(id_buku)
                print(message)
            except ValueError:
                print("Input ID harus berupa angka.")
        
        elif pilihan == '5':
            break
        else:
            print("Pilihan tidak valid.")

def menu_mahasiswa(mahasiswa_obj):
    while True:
        print(f"\n=== Menu Mahasiswa ({mahasiswa_obj.username}) ===")
        print("1. Lihat Profil")                 
        print("2. Edit Profil")                    
        print("3. Lihat Riwayat Peminjaman")       
        print("4. Pinjam Buku") 
        print("5. Logout")
        
        pilihan = input("Masukkan pilihan menu (1-5): ")
        
        if pilihan == '1': 
            profil = Anggota.get_profil_by_username(mahasiswa_obj.username)
            if profil:
                print("\n--- PROFIL MAHASISWA ---")
                print(f"Nama: {profil['nama']}")
                print(f"Username: {profil['username']}")
                print(f"Alamat: {profil['alamat']}")
                print(f"No. Telp: {profil['no_telp']}")
                print(f"Prodi: {profil['prodi']}")
            
        elif pilihan == '2': 
            print("\n--- EDIT PROFIL MAHASISWA ---")
            profil = Anggota.get_profil_by_username(mahasiswa_obj.username)
            if profil:
                print(f"Nama: {profil['nama']}")
                print(f"Username: {profil['username']}")
                print(f"Alamat: {profil['alamat']}")
                print(f"No. Telp: {profil['no_telp']}")
                print(f"Prodi: {profil['prodi']}")
            
            nama = input("Nama baru (kosongkan jika tidak diubah): ").strip() or None
            alamat = input("Alamat baru (kosongkan jika tidak diubah): ").strip() or None
            no_telp = input("Nomor Telepon baru (kosongkan jika tidak diubah): ").strip() or None
            password = input("Password baru (kosongkan jika tidak diubah): ").strip() or None
            prodi = input("Prodi baru (kosongkan jika tidak diubah): ").strip() or None
            
            result, message = mahasiswa_obj.editProfil(nama=nama, alamat=alamat, no_telp=no_telp, password=password, prodi=prodi)
            print(message)
            
            profil = Anggota.get_profil_by_username(mahasiswa_obj.username)
            if profil:
                print("\n--- Profil Setelah Update ---")
                print(f"Nama: {profil['nama']}")
                print(f"Username: {profil['username']}")
                print(f"Alamat: {profil['alamat']}")
                print(f"No. Telp: {profil['no_telp']}")
                print(f"Prodi: {profil['prodi']}")
            
        elif pilihan == '3': 
            riwayat = mahasiswa_obj.lihatRiwayat()
            if riwayat:
                print("\n--- RIWAYAT PEMINJAMAN ---")
                print(f"{'ID':<5}{'Judul Buku':<25}{'Tgl Pinjam':<12}{'Status':<15}")
                print("-" * 60)
                for item in riwayat:
                    print(f"{item['id_peminjaman']:<5}{item['judul_buku'][:24]:<25}{str(item['tgl_pinjam']):<12}{item['status_pinjam']:<15}")
            else:
                print("Tidak ada riwayat peminjaman.")

        elif pilihan == '4': 
            print("\n--- PROSES PEMINJAMAN BUKU ---")
            tampilkan_buku(filter_stok=True)
            try:
                id_buku = int(input("Masukkan ID Buku yang ingin dipinjam: "))
                result, message = mahasiswa_obj.pinjamBuku(id_buku)
                print(message)
            except ValueError:
                print("Input ID harus berupa angka.")

        elif pilihan == '5':
            print(f"Mahasiswa '{mahasiswa_obj.username}' logout.")
            break
        else:
            print("Pilihan tidak valid.")

def main():
    while True:
        show_main_menu()
        pilihan = input("Pilih menu (1-2): ") 

        if pilihan == '1':
            print("\n--- OTENTIKASI ---")
            username = input("Username: ")
            password = input("Password: ")
            
            user_obj = Anggota.otentikasi(username, password)
            
            if user_obj:
                print(f"\nSelamat datang, {user_obj.nama}!")
                if isinstance(user_obj, Karyawan):
                    menu_karyawan(user_obj)
                elif isinstance(user_obj, Mahasiswa):
                    menu_mahasiswa(user_obj)
            else:
                print("Login gagal! Username atau Password salah.")

        elif pilihan == '2':
            print("Program selesai. Sampai jumpa!")
            break
        else:
            print("Pilihan tidak valid. Silakan coba lagi.")

if __name__ == '__main__':
    print("Memulai Sistem Informasi Perpustakaan...")
    main()