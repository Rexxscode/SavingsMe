"""
Aplikasi Tabungan Modern
Dengan fitur CRUD tabungan dan transaksi (kredit/debit)
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import sys
import os

# Import modul database
try:
    from database import Database
except ImportError:
    # Jika database.py tidak ada, buat kelas Database sederhana
    class Database:
        def __init__(self):
            self.savings_data = []
            self.transactions = []

        def get_all_savings(self):
            return self.savings_data

        def add_savings(self, name, target_amount=0):
            return 1

        def add_transaction(self, *args):
            return 1

        def get_summary(self):
            return {'total_current': 0, 'total_target': 0, 'count': 0}

# Warna tema biru-putih
COLORS = {
    'primary': '#1E88E5',  # Biru utama
    'primary_light': '#64B5F6',  # Biru terang
    'primary_dark': '#0D47A1',  # Biru gelap
    'secondary': '#FFFFFF',  # Putih
    'accent': '#FFC107',  # Kuning aksen
    'text_primary': '#212121',  # Teks gelap
    'text_secondary': '#757575',  # Teks abu-abu
    'background': '#F5F5F5',  # Latar belakang
    'success': '#4CAF50',  # Hijau sukses
    'danger': '#F44336',  # Merah danger
    'warning': '#FF9800',  # Oranye peringatan
}


class SavingsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Tabungan Modern")
        self.root.geometry("1200x700")
        self.root.configure(bg=COLORS['background'])

        # Inisialisasi database
        self.db = Database()

        # Variabel untuk menyimpan data yang dipilih
        self.selected_savings_id = None

        # Setup UI
        self.setup_styles()
        self.create_widgets()
        self.load_data()

        # Fokus pada dashboard saat pertama kali dijalankan
        self.show_dashboard()

    def setup_styles(self):
        """Mengatur gaya untuk widget Tkinter"""
        style = ttk.Style()

        # Konfigurasi tema
        style.theme_use('clam')

        # Style untuk tombol sidebar
        style.configure('Sidebar.TButton',
                        font=('Segoe UI', 11),
                        foreground=COLORS['text_primary'],
                        background=COLORS['secondary'],
                        borderwidth=0,
                        focuscolor='none',
                        padding=10)

        style.map('Sidebar.TButton',
                  background=[('active', COLORS['primary_light']),
                              ('selected', COLORS['primary'])],
                  foreground=[('active', COLORS['secondary']),
                              ('selected', COLORS['secondary'])])

        # Style untuk frame card
        style.configure('Card.TFrame',
                        background=COLORS['secondary'],
                        relief='solid',
                        borderwidth=1)

        # Style untuk label judul
        style.configure('Title.TLabel',
                        font=('Segoe UI', 16, 'bold'),
                        foreground=COLORS['primary_dark'],
                        background=COLORS['secondary'])

        # Style untuk label subtitel
        style.configure('Subtitle.TLabel',
                        font=('Segoe UI', 12),
                        foreground=COLORS['text_secondary'],
                        background=COLORS['secondary'])

        # Style untuk tombol aksi
        style.configure('Action.TButton',
                        font=('Segoe UI', 10, 'bold'),
                        foreground=COLORS['secondary'],
                        background=COLORS['primary'],
                        borderwidth=0,
                        padding=8)

        style.map('Action.TButton',
                  background=[('active', COLORS['primary_dark'])])

    def create_widgets(self):
        """Membuat semua widget UI"""
        # Container utama
        self.main_container = tk.Frame(self.root, bg=COLORS['background'])
        self.main_container.pack(fill='both', expand=True)

        # Sidebar (panel kiri)
        self.create_sidebar()

        # Area konten utama (panel kanan)
        self.create_main_content()

    def create_sidebar(self):
        """Membuat sidebar navigasi"""
        sidebar = tk.Frame(self.main_container, bg=COLORS['primary_dark'], width=250)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)

        # Logo/Header sidebar
        logo_frame = tk.Frame(sidebar, bg=COLORS['primary_dark'])
        logo_frame.pack(fill='x', pady=(20, 30), padx=10)

        logo_label = tk.Label(
            logo_frame,
            text="💰 SavingsMe",
            font=('Segoe UI', 18, 'bold'),
            fg=COLORS['secondary'],
            bg=COLORS['primary_dark']
        )
        logo_label.pack(pady=10)

        # Menu navigasi
        nav_frame = tk.Frame(sidebar, bg=COLORS['primary_dark'])
        nav_frame.pack(fill='x', padx=10)

        # Daftar menu
        menus = [
            ("🏠 Dashboard", self.show_dashboard),
            ("💰 Tabungan Saya", self.show_savings),
            ("📥 Tambah Tabungan", self.show_add_savings),
            ("💳 Transaksi", self.show_transactions),
            ("📊 Riwayat", self.show_history),
            ("⚙️ Pengaturan", self.show_settings)
        ]

        self.menu_buttons = []

        for text, command in menus:
            btn = ttk.Button(
                nav_frame,
                text=text,
                style='Sidebar.TButton',
                command=command
            )
            btn.pack(fill='x', pady=2)
            self.menu_buttons.append(btn)

        # Separator
        separator = tk.Frame(sidebar, height=2, bg=COLORS['primary_light'])
        separator.pack(fill='x', pady=20, padx=10)

        # Info ringkasan
        summary_frame = tk.Frame(sidebar, bg=COLORS['primary_dark'])
        summary_frame.pack(fill='x', padx=10, pady=10)

        # Ringkasan akan diupdate setelah data dimuat
        self.sidebar_summary_label = tk.Label(
            summary_frame,
            text="Memuat...",
            font=('Segoe UI', 10),
            fg=COLORS['secondary'],
            bg=COLORS['primary_dark'],
            justify='left'
        )
        self.sidebar_summary_label.pack(anchor='w')

    def create_main_content(self):
        """Membuat area konten utama"""
        # Header konten utama
        content_header = tk.Frame(
            self.main_container,
            bg=COLORS['secondary'],
            height=60
        )
        content_header.pack(side='top', fill='x')
        content_header.pack_propagate(False)

        # Judul halaman
        self.page_title = tk.Label(
            content_header,
            text="Dashboard",
            font=('Segoe UI', 18, 'bold'),
            fg=COLORS['primary_dark'],
            bg=COLORS['secondary']
        )
        self.page_title.pack(side='left', padx=30, pady=15)

        # Frame untuk konten dinamis
        self.content_area = tk.Frame(
            self.main_container,
            bg=COLORS['background']
        )
        self.content_area.pack(side='top', fill='both', expand=True)

    def clear_content(self):
        """Menghapus semua widget dari area konten"""
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def update_page_title(self, title):
        """Memperbarui judul halaman"""
        self.page_title.config(text=title)

    def show_dashboard(self):
        """Menampilkan halaman dashboard"""
        self.clear_content()
        self.update_page_title("Dashboard")

        # Update ringkasan sidebar
        self.update_sidebar_summary()

        # Frame utama dashboard
        dashboard_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        dashboard_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Row 1: Statistik ringkasan
        stats_frame = tk.Frame(dashboard_frame, bg=COLORS['background'])
        stats_frame.pack(fill='x', pady=(0, 20))

        summary = self.db.get_summary()

        # Card 1: Total Tabungan
        card1 = self.create_stat_card(
            stats_frame,
            "Total Tabungan",
            f"Rp {summary['total_current']:,.0f}",
            COLORS['primary']
        )
        card1.grid(row=0, column=0, padx=(0, 15), sticky='ew')

        # Card 2: Target Tabungan
        card2 = self.create_stat_card(
            stats_frame,
            "Target Tabungan",
            f"Rp {summary['total_target']:,.0f}",
            COLORS['success']
        )
        card2.grid(row=0, column=1, padx=15, sticky='ew')

        # Card 3: Jumlah Tabungan
        card3 = self.create_stat_card(
            stats_frame,
            "Jumlah Tabungan",
            f"{summary['count']}",
            COLORS['accent']
        )
        card3.grid(row=0, column=2, padx=(15, 0), sticky='ew')

        # Konfigurasi grid untuk statistik
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(2, weight=1)

        # Row 2: Daftar tabungan terbaru
        recent_frame = tk.Frame(dashboard_frame, bg=COLORS['background'])
        recent_frame.pack(fill='both', expand=True)

        # Label judul
        recent_label = tk.Label(
            recent_frame,
            text="Tabungan Terbaru",
            font=('Segoe UI', 14, 'bold'),
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        )
        recent_label.pack(anchor='w', pady=(0, 10))

        # Frame untuk daftar tabungan
        list_container = tk.Frame(recent_frame, bg=COLORS['background'])
        list_container.pack(fill='both', expand=True)

        # Dapatkan data tabungan
        savings_list = self.db.get_all_savings()[:5]  # Ambil 5 terbaru

        if savings_list:
            for i, saving in enumerate(savings_list):
                savings_id, name, target, current, created = saving

                # Hitung persentase
                if target > 0:
                    percentage = (current / target) * 100
                    if percentage > 100:
                        percentage = 100
                else:
                    percentage = 0

                # Buat card untuk setiap tabungan
                savings_card = self.create_savings_card(
                    list_container,
                    savings_id,
                    name,
                    current,
                    target,
                    percentage,
                    created
                )
                savings_card.pack(fill='x', pady=5)
        else:
            # Tampilkan pesan jika tidak ada tabungan
            empty_label = tk.Label(
                list_container,
                text="Belum ada tabungan. Tambahkan tabungan pertama Anda!",
                font=('Segoe UI', 12),
                fg=COLORS['text_secondary'],
                bg=COLORS['background']
            )
            empty_label.pack(pady=50)

    def create_stat_card(self, parent, title, value, color):
        """Membuat card statistik"""
        card = tk.Frame(parent, bg=COLORS['secondary'], relief='solid', borderwidth=1)

        # Warna strip atas
        color_strip = tk.Frame(card, bg=color, height=5)
        color_strip.pack(fill='x')

        # Konten card
        content_frame = tk.Frame(card, bg=COLORS['secondary'], padx=20, pady=15)
        content_frame.pack(fill='both', expand=True)

        # Judul
        title_label = tk.Label(
            content_frame,
            text=title,
            font=('Segoe UI', 12),
            fg=COLORS['text_secondary'],
            bg=COLORS['secondary']
        )
        title_label.pack(anchor='w')

        # Nilai
        value_label = tk.Label(
            content_frame,
            text=value,
            font=('Segoe UI', 20, 'bold'),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        value_label.pack(anchor='w', pady=(5, 0))

        return card

    def create_savings_card(self, parent, savings_id, name, current, target, percentage, created_date):
        """Membuat card untuk menampilkan tabungan"""
        card = tk.Frame(parent, bg=COLORS['secondary'], relief='solid', borderwidth=1)

        # Frame utama card
        main_frame = tk.Frame(card, bg=COLORS['secondary'], padx=15, pady=15)
        main_frame.pack(fill='x')

        # Baris 1: Nama tabungan dan tombol aksi
        row1 = tk.Frame(main_frame, bg=COLORS['secondary'])
        row1.pack(fill='x', pady=(0, 10))

        # Nama tabungan
        name_label = tk.Label(
            row1,
            text=name,
            font=('Segoe UI', 14, 'bold'),
            fg=COLORS['primary_dark'],
            bg=COLORS['secondary']
        )
        name_label.pack(side='left')

        # Tombol aksi
        actions_frame = tk.Frame(row1, bg=COLORS['secondary'])
        actions_frame.pack(side='right')

        # Tombol tambah transaksi
        add_btn = ttk.Button(
            actions_frame,
            text="+ Transaksi",
            style='Action.TButton',
            command=lambda: self.show_add_transaction(savings_id)
        )
        add_btn.pack(side='left', padx=(0, 5))

        # Tombol hapus
        delete_btn = ttk.Button(
            actions_frame,
            text="Hapus",
            style='Action.TButton',
            command=lambda: self.delete_savings(savings_id)
        )
        delete_btn.configure(style='Action.TButton')
        delete_btn.pack(side='left')

        # Baris 2: Progress bar dan jumlah
        row2 = tk.Frame(main_frame, bg=COLORS['secondary'])
        row2.pack(fill='x', pady=(0, 10))

        # Progress bar
        progress_frame = tk.Frame(row2, bg=COLORS['secondary'])
        progress_frame.pack(fill='x', pady=(0, 5))

        # Label progress
        progress_label = tk.Label(
            progress_frame,
            text=f"Rp {current:,.0f} / Rp {target:,.0f} ({percentage:.1f}%)",
            font=('Segoe UI', 10),
            fg=COLORS['text_secondary'],
            bg=COLORS['secondary']
        )
        progress_label.pack(side='left')

        # Progress bar visual
        if target > 0:
            progress_width = 200
            filled_width = (current / target) * progress_width
            if filled_width > progress_width:
                filled_width = progress_width

            progress_bg = tk.Frame(
                progress_frame,
                bg='#E0E0E0',
                width=progress_width,
                height=8
            )
            progress_bg.pack(side='right')

            progress_fill = tk.Frame(
                progress_bg,
                bg=COLORS['primary'],
                width=filled_width,
                height=8
            )
            progress_fill.place(x=0, y=0, width=filled_width, height=8)

        # Baris 3: Tanggal dibuat
        row3 = tk.Frame(main_frame, bg=COLORS['secondary'])
        row3.pack(fill='x')

        date_label = tk.Label(
            row3,
            text=f"Dibuat: {created_date}",
            font=('Segoe UI', 9),
            fg=COLORS['text_secondary'],
            bg=COLORS['secondary']
        )
        date_label.pack(side='left')

        return card

    def show_savings(self):
        """Menampilkan halaman daftar tabungan"""
        self.clear_content()
        self.update_page_title("Tabungan Saya")

        # Update ringkasan sidebar
        self.update_sidebar_summary()

        # Frame utama
        savings_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        savings_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Header dengan tombol tambah
        header_frame = tk.Frame(savings_frame, bg=COLORS['background'])
        header_frame.pack(fill='x', pady=(0, 20))

        # Judul
        title_label = tk.Label(
            header_frame,
            text="Semua Tabungan",
            font=('Segoe UI', 16, 'bold'),
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        )
        title_label.pack(side='left')

        # Tombol tambah tabungan
        add_btn = ttk.Button(
            header_frame,
            text="+ Tambah Tabungan Baru",
            style='Action.TButton',
            command=self.show_add_savings
        )
        add_btn.pack(side='right')

        # Container untuk daftar tabungan
        list_container = tk.Frame(savings_frame, bg=COLORS['background'])
        list_container.pack(fill='both', expand=True)

        # Canvas dengan scrollbar
        canvas = tk.Canvas(list_container, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['background'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Dapatkan semua tabungan
        savings_list = self.db.get_all_savings()

        if savings_list:
            for i, saving in enumerate(savings_list):
                savings_id, name, target, current, created = saving

                # Hitung persentase
                if target > 0:
                    percentage = (current / target) * 100
                    if percentage > 100:
                        percentage = 100
                else:
                    percentage = 0

                # Buat card untuk setiap tabungan
                savings_card = self.create_savings_card(
                    scrollable_frame,
                    savings_id,
                    name,
                    current,
                    target,
                    percentage,
                    created
                )
                savings_card.pack(fill='x', pady=5)
        else:
            # Tampilkan pesan jika tidak ada tabungan
            empty_frame = tk.Frame(scrollable_frame, bg=COLORS['background'], pady=50)
            empty_frame.pack(fill='both', expand=True)

            empty_label = tk.Label(
                empty_frame,
                text="Belum ada tabungan. Tambahkan tabungan pertama Anda!",
                font=('Segoe UI', 14),
                fg=COLORS['text_secondary'],
                bg=COLORS['background']
            )
            empty_label.pack()

        # Tampilkan canvas dan scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def show_add_savings(self):
        """Menampilkan form tambah tabungan"""
        self.clear_content()
        self.update_page_title("Tambah Tabungan Baru")

        # Frame utama
        form_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Card form
        form_card = tk.Frame(form_frame, bg=COLORS['secondary'], padx=30, pady=30)
        form_card.pack(fill='x', pady=20)

        # Judul form
        form_title = tk.Label(
            form_card,
            text="Tambah Tabungan Baru",
            font=('Segoe UI', 18, 'bold'),
            fg=COLORS['primary_dark'],
            bg=COLORS['secondary']
        )
        form_title.pack(anchor='w', pady=(0, 20))

        # Form input
        input_frame = tk.Frame(form_card, bg=COLORS['secondary'])
        input_frame.pack(fill='x')

        # Input nama tabungan
        name_label = tk.Label(
            input_frame,
            text="Nama Tabungan",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        name_label.grid(row=0, column=0, sticky='w', pady=(0, 5))

        name_entry = tk.Entry(
            input_frame,
            font=('Segoe UI', 11),
            bg=COLORS['secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1
        )
        name_entry.grid(row=1, column=0, sticky='ew', pady=(0, 15))

        # Input target tabungan
        target_label = tk.Label(
            input_frame,
            text="Target Tabungan (Rp)",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        target_label.grid(row=2, column=0, sticky='w', pady=(0, 5))

        target_entry = tk.Entry(
            input_frame,
            font=('Segoe UI', 11),
            bg=COLORS['secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1
        )
        target_entry.grid(row=3, column=0, sticky='ew', pady=(0, 20))

        # Tombol aksi
        button_frame = tk.Frame(input_frame, bg=COLORS['secondary'])
        button_frame.grid(row=4, column=0, sticky='w', pady=(10, 0))

        # Tombol simpan
        save_btn = ttk.Button(
            button_frame,
            text="Simpan Tabungan",
            style='Action.TButton',
            command=lambda: self.save_new_savings(
                name_entry.get(),
                target_entry.get()
            )
        )
        save_btn.pack(side='left', padx=(0, 10))

        # Tombol batal
        cancel_btn = ttk.Button(
            button_frame,
            text="Batal",
            style='Action.TButton',
            command=self.show_savings
        )
        cancel_btn.pack(side='left')

        # Konfigurasi grid
        input_frame.columnconfigure(0, weight=1)

    def show_add_transaction(self, savings_id=None):
        """Menampilkan form tambah transaksi"""
        self.clear_content()
        self.update_page_title("Tambah Transaksi")

        # Simpan savings_id yang dipilih
        if savings_id:
            self.selected_savings_id = savings_id

        # Frame utama
        form_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Card form
        form_card = tk.Frame(form_frame, bg=COLORS['secondary'], padx=30, pady=30)
        form_card.pack(fill='x', pady=20)

        # Judul form
        form_title = tk.Label(
            form_card,
            text="Tambah Transaksi Baru",
            font=('Segoe UI', 18, 'bold'),
            fg=COLORS['primary_dark'],
            bg=COLORS['secondary']
        )
        form_title.pack(anchor='w', pady=(0, 20))

        # Form input
        input_frame = tk.Frame(form_card, bg=COLORS['secondary'])
        input_frame.pack(fill='x')

        # Pilih tabungan (jika tidak ada savings_id yang dipilih)
        if not self.selected_savings_id:
            savings_label = tk.Label(
                input_frame,
                text="Pilih Tabungan",
                font=('Segoe UI', 11),
                fg=COLORS['text_primary'],
                bg=COLORS['secondary']
            )
            savings_label.grid(row=0, column=0, sticky='w', pady=(0, 5))

            # Dapatkan daftar tabungan
            savings_list = self.db.get_all_savings()
            savings_names = [f"{s[1]} (Rp {s[3]:,.0f})" for s in savings_list]
            savings_ids = [s[0] for s in savings_list]

            # Variabel untuk combobox
            self.selected_savings_var = tk.StringVar()

            savings_combo = ttk.Combobox(
                input_frame,
                textvariable=self.selected_savings_var,
                values=savings_names,
                font=('Segoe UI', 11),
                state='readonly'
            )
            savings_combo.grid(row=1, column=0, sticky='ew', pady=(0, 15))

            # Simpan mapping nama ke ID
            self.savings_name_to_id = dict(zip(savings_names, savings_ids))
            start_row = 2
        else:
            start_row = 0

        # Jenis transaksi
        type_label = tk.Label(
            input_frame,
            text="Jenis Transaksi",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        type_label.grid(row=start_row, column=0, sticky='w', pady=(0, 5))

        # Variabel untuk jenis transaksi
        self.transaction_type = tk.StringVar(value="credit")

        # Frame untuk radio button
        type_frame = tk.Frame(input_frame, bg=COLORS['secondary'])
        type_frame.grid(row=start_row + 1, column=0, sticky='w', pady=(0, 15))

        # Radio button untuk kredit (menabung)
        credit_radio = tk.Radiobutton(
            type_frame,
            text="Kredit (Menabung)",
            variable=self.transaction_type,
            value="credit",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary'],
            selectcolor=COLORS['secondary'],
            activebackground=COLORS['secondary']
        )
        credit_radio.pack(side='left', padx=(0, 20))

        # Radio button untuk debit (mengambil)
        debit_radio = tk.Radiobutton(
            type_frame,
            text="Debit (Mengambil)",
            variable=self.transaction_type,
            value="debit",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary'],
            selectcolor=COLORS['secondary'],
            activebackground=COLORS['secondary']
        )
        debit_radio.pack(side='left')

        # Jumlah transaksi
        amount_label = tk.Label(
            input_frame,
            text="Jumlah (Rp)",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        amount_label.grid(row=start_row + 2, column=0, sticky='w', pady=(0, 5))

        amount_entry = tk.Entry(
            input_frame,
            font=('Segoe UI', 11),
            bg=COLORS['secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1
        )
        amount_entry.grid(row=start_row + 3, column=0, sticky='ew', pady=(0, 15))

        # Keterangan
        desc_label = tk.Label(
            input_frame,
            text="Keterangan",
            font=('Segoe UI', 11),
            fg=COLORS['text_primary'],
            bg=COLORS['secondary']
        )
        desc_label.grid(row=start_row + 4, column=0, sticky='w', pady=(0, 5))

        desc_entry = tk.Entry(
            input_frame,
            font=('Segoe UI', 11),
            bg=COLORS['secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1
        )
        desc_entry.grid(row=start_row + 5, column=0, sticky='ew', pady=(0, 20))

        # Tombol aksi
        button_frame = tk.Frame(input_frame, bg=COLORS['secondary'])
        button_frame.grid(row=start_row + 6, column=0, sticky='w', pady=(10, 0))

        # Tombol simpan
        save_btn = ttk.Button(
            button_frame,
            text="Simpan Transaksi",
            style='Action.TButton',
            command=lambda: self.save_new_transaction(
                amount_entry.get(),
                desc_entry.get()
            )
        )
        save_btn.pack(side='left', padx=(0, 10))

        # Tombol batal
        cancel_btn = ttk.Button(
            button_frame,
            text="Batal",
            style='Action.TButton',
            command=self.show_transactions
        )
        cancel_btn.pack(side='left')

        # Konfigurasi grid
        input_frame.columnconfigure(0, weight=1)

    def show_transactions(self):
        """Menampilkan halaman transaksi"""
        self.clear_content()
        self.update_page_title("Transaksi")

        # Frame utama
        trans_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        trans_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Header dengan tombol tambah
        header_frame = tk.Frame(trans_frame, bg=COLORS['background'])
        header_frame.pack(fill='x', pady=(0, 20))

        # Judul
        title_label = tk.Label(
            header_frame,
            text="Transaksi",
            font=('Segoe UI', 16, 'bold'),
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        )
        title_label.pack(side='left')

        # Tombol tambah transaksi
        add_btn = ttk.Button(
            header_frame,
            text="+ Transaksi Baru",
            style='Action.TButton',
            command=lambda: self.show_add_transaction(None)
        )
        add_btn.pack(side='right')

        # Container untuk daftar transaksi
        list_container = tk.Frame(trans_frame, bg=COLORS['background'])
        list_container.pack(fill='both', expand=True)

        # Dapatkan semua transaksi
        transactions = self.db.get_all_transactions()

        if transactions:
            # Buat treeview untuk menampilkan transaksi
            columns = ('ID', 'Tabungan', 'Jenis', 'Jumlah', 'Keterangan', 'Tanggal')
            tree = ttk.Treeview(
                list_container,
                columns=columns,
                show='headings',
                height=15
            )

            # Konfigurasi kolom
            tree.heading('ID', text='ID')
            tree.heading('Tabungan', text='Tabungan')
            tree.heading('Jenis', text='Jenis')
            tree.heading('Jumlah', text='Jumlah (Rp)')
            tree.heading('Keterangan', text='Keterangan')
            tree.heading('Tanggal', text='Tanggal')

            # Atur lebar kolom
            tree.column('ID', width=50)
            tree.column('Tabungan', width=150)
            tree.column('Jenis', width=80)
            tree.column('Jumlah', width=120)
            tree.column('Keterangan', width=200)
            tree.column('Tanggal', width=150)

            # Tambahkan scrollbar
            scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)

            # Tambahkan data ke treeview
            for trans in transactions:
                trans_id, savings_id, trans_type, amount, desc, date, savings_name = trans

                # Format jumlah dengan warna
                if trans_type == 'credit':
                    amount_display = f"+ Rp {amount:,.0f}"
                else:
                    amount_display = f"- Rp {amount:,.0f}"

                # Format tanggal
                date_display = date[:19] if date else "-"

                tree.insert('', 'end', values=(
                    trans_id,
                    savings_name,
                    trans_type.upper(),
                    amount_display,
                    desc or "-",
                    date_display
                ))

            # Tampilkan treeview dan scrollbar
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        else:
            # Tampilkan pesan jika tidak ada transaksi
            empty_label = tk.Label(
                list_container,
                text="Belum ada transaksi. Tambahkan transaksi pertama Anda!",
                font=('Segoe UI', 14),
                fg=COLORS['text_secondary'],
                bg=COLORS['background']
            )
            empty_label.pack(pady=50)

    def show_history(self):
        """Menampilkan halaman riwayat lengkap"""
        self.show_transactions()  # Untuk sementara, gunakan halaman transaksi

    def show_settings(self):
        """Menampilkan halaman pengaturan"""
        self.clear_content()
        self.update_page_title("Pengaturan")

        # Frame utama
        settings_frame = tk.Frame(self.content_area, bg=COLORS['background'])
        settings_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Card pengaturan
        settings_card = tk.Frame(settings_frame, bg=COLORS['secondary'], padx=30, pady=30)
        settings_card.pack(fill='x', pady=20)

        # Judul
        title_label = tk.Label(
            settings_card,
            text="Pengaturan Aplikasi",
            font=('Segoe UI', 18, 'bold'),
            fg=COLORS['primary_dark'],
            bg=COLORS['secondary']
        )
        title_label.pack(anchor='w', pady=(0, 30))

        # Opsi pengaturan
        options_frame = tk.Frame(settings_card, bg=COLORS['secondary'])
        options_frame.pack(fill='x')

        # Reset data (untuk pengembangan)
        reset_btn = ttk.Button(
            options_frame,
            text="Reset Database (Hati-hati!)",
            style='Action.TButton',
            command=self.reset_database
        )
        reset_btn.pack(anchor='w', pady=10)

        # Informasi aplikasi
        info_frame = tk.Frame(options_frame, bg=COLORS['secondary'], pady=20)
        info_frame.pack(fill='x', pady=(20, 0))

        info_label = tk.Label(
            info_frame,
            text="Aplikasi Tabungan v1.0\nDibuat dengan Tkinter\n© 2023",
            font=('Segoe UI', 10),
            fg=COLORS['text_secondary'],
            bg=COLORS['secondary'],
            justify='left'
        )
        info_label.pack(anchor='w')

    def __init__(self, root):
        self.root = root
        self.root.title("SavingsMe - Aplikasi Tabungan Modern")
        self.root.geometry("1200x700")
        self.root.configure(bg=COLORS['background'])

        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Inisialisasi database
        self.db = Database()

        # Variabel untuk menyimpan data yang dipilih
        self.selected_savings_id = None

        # Setup UI
        self.setup_styles()
        self.create_widgets()
        self.load_data()

        # Fokus pada dashboard saat pertama kali dijalankan
        self.show_dashboard()

    def on_closing(self):
        """Handle window closing event"""
        # Tutup koneksi database
        if hasattr(self, 'db'):
            self.db.close_connection()
        # Tutup aplikasi
        self.root.destroy()

    def load_data(self):
        """Memuat data awal aplikasi"""
        # Update ringkasan sidebar
        self.update_sidebar_summary()

    def update_sidebar_summary(self):
        """Memperbarui ringkasan di sidebar"""
        summary = self.db.get_summary()

        summary_text = (
            f"Total Tabungan:\n"
            f"Rp {summary['total_current']:,.0f}\n\n"
            f"Jumlah Tabungan:\n"
            f"{summary['count']}"
        )

        self.sidebar_summary_label.config(text=summary_text)

    def save_new_savings(self, name, target_str):
        """Menyimpan tabungan baru"""
        if not name:
            messagebox.showwarning("Peringatan", "Nama tabungan tidak boleh kosong!")
            return

        try:
            target = float(target_str) if target_str else 0
        except ValueError:
            messagebox.showwarning("Peringatan", "Target tabungan harus berupa angka!")
            return

        # Simpan ke database
        savings_id = self.db.add_savings(name, target)

        if savings_id:
            messagebox.showinfo("Sukses", "Tabungan berhasil ditambahkan!")
            self.show_savings()

    def save_new_transaction(self, amount_str, description):
        """Menyimpan transaksi baru"""
        try:
            # Dapatkan savings_id
            if not self.selected_savings_id and hasattr(self, 'savings_name_to_id'):
                # Jika savings_id belum dipilih, coba dari combobox
                selected_name = self.selected_savings_var.get()
                if selected_name and selected_name in self.savings_name_to_id:
                    savings_id = self.savings_name_to_id[selected_name]
                else:
                    messagebox.showwarning("Peringatan", "Silakan pilih tabungan!")
                    return
            elif self.selected_savings_id:
                savings_id = self.selected_savings_id
            else:
                messagebox.showwarning("Peringatan", "Silakan pilih tabungan!")
                return

            # Validasi jumlah
            if not amount_str:
                messagebox.showwarning("Peringatan", "Jumlah transaksi tidak boleh kosong!")
                return

            try:
                amount = float(amount_str)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Peringatan", "Jumlah transaksi harus berupa angka positif!")
                return

            # Dapatkan jenis transaksi
            trans_type = self.transaction_type.get()

            # Validasi untuk debit (tidak boleh lebih dari saldo saat ini)
            if trans_type == 'debit':
                savings_data = self.db.get_savings_by_id(savings_id)
                if savings_data:
                    current_amount = savings_data[3]  # Indeks 3 adalah current_amount
                    if amount > current_amount:
                        messagebox.showwarning(
                            "Peringatan",
                            f"Saldo tidak mencukupi! Saldo saat ini: Rp {current_amount:,.0f}"
                        )
                        return

            # Simpan ke database
            try:
                trans_id = self.db.add_transaction(savings_id, trans_type, amount, description)

                if trans_id:
                    messagebox.showinfo("Sukses", "Transaksi berhasil ditambahkan!")
                    self.selected_savings_id = None  # Reset selected savings
                    self.update_sidebar_summary()  # Update ringkasan
                    self.show_transactions()

            except Exception as e:
                messagebox.showerror("Error", f"Gagal menyimpan transaksi: {str(e)}")

        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
    def delete_savings(self, savings_id):
        """Menghapus tabungan"""
        # Konfirmasi penghapusan
        result = messagebox.askyesno(
            "Konfirmasi Hapus",
            "Apakah Anda yakin ingin menghapus tabungan ini?\nSemua transaksi terkait juga akan dihapus."
        )

        if result:
            # Hapus dari database
            self.db.delete_savings(savings_id)

            # Tampilkan pesan sukses
            messagebox.showinfo("Sukses", "Tabungan berhasil dihapus!")

            # Refresh tampilan
            self.show_savings()

    def reset_database(self):
        """Reset database (untuk pengembangan)"""
        # Konfirmasi reset
        result = messagebox.askyesno(
            "Konfirmasi Reset",
            "Apakah Anda yakin ingin mereset database?\nSemua data akan dihapus permanen!"
        )

        if result:
            try:
                # Tutup koneksi terlebih dahulu
                self.db.close_connection()

                # Tunggu sebentar
                import time
                time.sleep(0.5)

                # Hapus file database
                import os
                db_files = ["savings.db", "savings.db-shm", "savings.db-wal"]
                for db_file in db_files:
                    if os.path.exists(db_file):
                        try:
                            os.remove(db_file)
                        except:
                            pass

                # Inisialisasi ulang database
                time.sleep(0.5)
                self.db = Database()

                # Refresh tampilan
                messagebox.showinfo("Sukses", "Database berhasil direset!")
                self.selected_savings_id = None
                self.show_dashboard()

            except Exception as e:
                messagebox.showerror("Error", f"Gagal mereset database: {str(e)}")
                # Coba inisialisasi ulang database
                self.db = Database()


def main():
    """Fungsi utama untuk menjalankan aplikasi"""
    root = tk.Tk()
    app = SavingsApp(root)

    # Mengatur ikon jendela (jika ada file ikon)
    try:
        root.iconbitmap("assets/logo.ico")
    except:
        pass

    # Menjalankan aplikasi
    root.mainloop()


if __name__ == "__main__":
    main()