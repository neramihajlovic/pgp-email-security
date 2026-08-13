import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

from signing import *
from forming_pgp import *
from encryption import *
from decryption import *
from compression import *
from import_export import *

BG        = "#FDF6FB"
PANEL     = "#F3EEF8"
BLUE_L    = "#C9E8F5"
BLUE_M    = "#90C8E8"
BLUE_D    = "#5BAAD0"
PINK_L    = "#FADADD"
PINK_M    = "#F4A7B9"
PINK_D    = "#E07F9A"
TEXT      = "#3D2B3D"
TEXT_MUTE = "#9B7EA8"
WHITE     = "#FFFFFF"

FONT_H1   = ("Segoe UI", 18, "bold")
FONT_H2   = ("Segoe UI", 13, "bold")
FONT_BODY = ("Segoe UI", 10)
FONT_MONO = ("Consolas", 9)
FONT_BTN  = ("Segoe UI", 10, "bold")

def setup_dirs():
    PUBLIC_KEYS_DIR.mkdir(exist_ok=True)
    PRIVATE_KEYS_DIR.mkdir(exist_ok=True)
    MESSAGES_DIR.mkdir(exist_ok=True)
    if not KEYRING_FILE.exists():
        with open(KEYRING_FILE, "w", encoding="utf-8") as f:
            json.dump({"public_keys": [], "private_keys": []}, f, indent=4)
    temp_pgp = MESSAGES_DIR / "poruka.pgp"
    if temp_pgp.exists():
        temp_pgp.unlink()

def styled_btn(parent, text, command, color=BLUE_M, fg=TEXT, **kw):
    btn = tk.Button(
        parent, text=text, command=command,
        bg=color, fg=fg, activebackground=PINK_M, activeforeground=TEXT,
        font=FONT_BTN, relief="flat", cursor="hand2",
        padx=14, pady=6, bd=0, **kw
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=PINK_M))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn

def card(parent, **kw):
    return tk.Frame(parent, bg=PANEL, relief="flat", bd=0, **kw)

def section_label(parent, text):
    return tk.Label(parent, text=text, font=FONT_H2, bg=PANEL, fg=BLUE_D)

def separator(parent):
    return tk.Frame(parent, height=2, bg=BLUE_L)

class PasswordDialog(tk.Toplevel):
    def __init__(self, parent, title, prompt):
        super().__init__(parent)
        self.title(title)
        self.result = None
        self.resizable(False, False)
        self.configure(bg=PANEL)
        self.grab_set()

        tk.Label(self, text=prompt, font=FONT_BODY, bg=PANEL, fg=TEXT,
                 wraplength=300, justify="left").pack(padx=20, pady=(20, 8))

        self.entry = tk.Entry(self, font=FONT_BODY, show="*", width=30,
                              relief="solid", bd=1)
        self.entry.pack(padx=20, pady=(0, 16))
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda e: self._ok())

        btn_row = tk.Frame(self, bg=PANEL)
        btn_row.pack(pady=(0, 16))
        styled_btn(btn_row, "OK", self._ok, color=BLUE_M).pack(side="left", padx=6)
        styled_btn(btn_row, "Otkaži", self._cancel, color=PINK_M).pack(side="left", padx=6)

        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.wait_window()

    def _ok(self):
        self.result = self.entry.get()
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()

def ask_password(parent, title, prompt):
    dlg = PasswordDialog(parent, title, prompt)
    return dlg.result

class PGPApp(tk.Tk):
    def __init__(self):
        super().__init__()
        setup_dirs()
        self.title("N&K PGP  ·  Zaštita podataka 2025/26")
        self.geometry("1060x720")
        self.minsize(900, 600)
        self.configure(bg=BG)
        self.resizable(True, True)
        self._build_ui()

    def _build_ui(self):
        sidebar = tk.Frame(self, bg=BLUE_D, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        hdr = tk.Frame(sidebar, bg=BLUE_D)
        hdr.pack(fill="x", pady=(20, 10), padx=10)
        tk.Label(hdr, text="🔐", font=("Segoe UI", 28), bg=BLUE_D, fg=WHITE).pack()
        tk.Label(hdr, text="N&K PGP", font=("Segoe UI", 14, "bold"), bg=BLUE_D, fg=WHITE).pack()
        tk.Label(hdr, text="Zaštita podataka", font=("Segoe UI", 8), bg=BLUE_D, fg=BLUE_L).pack()

        separator(sidebar).pack(fill="x", padx=10, pady=10)

        self.nav_btns = {}
        nav_items = [
            ("🗂  Prsten ključeva",  "keyring"),
            ("➕  Novi ključ",       "newkey"),
            ("📤  Uvoz / Izvoz",     "importexport"),
            ("✉️  Pošalji poruku",   "send"),
            ("📥  Primi poruku",     "receive"),
        ]
        for label, name in nav_items:
            btn = tk.Button(
                sidebar, text=label, font=FONT_BODY,
                bg=BLUE_D, fg=WHITE, activebackground=BLUE_M,
                activeforeground=TEXT, relief="flat", anchor="w",
                padx=18, pady=10, cursor="hand2", bd=0,
                command=lambda n=name: self._show_page(n)
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=PINK_M, fg=TEXT))
            btn.bind("<Leave>", lambda e, b=btn, bg=BLUE_D: b.config(bg=bg, fg=WHITE))
            self.nav_btns[name] = btn

        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {}
        for _, name in nav_items:
            frame = tk.Frame(self.content, bg=BG)
            frame.place(relwidth=1, relheight=1)
            self.pages[name] = frame

        self._build_keyring_page()
        self._build_newkey_page()
        self._build_importexport_page()
        self._build_send_page()
        self._build_receive_page()
        self._show_page("keyring")

    def _show_page(self, name):
        for n, f in self.pages.items():
            f.lower()
        self.pages[name].lift()
        if name == "keyring":
            self._refresh_keyring()
        for n, b in self.nav_btns.items():
            b.config(bg=BLUE_D if n != name else PINK_D, fg=WHITE)

    def _build_keyring_page(self):
        p = self.pages["keyring"]
        self._page_header(p, "Prsten ključeva", "Pregled svih javnih i privatnih ključeva")

        body = tk.Frame(p, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        pub_card = card(body)
        pub_card.pack(fill="both", expand=True, pady=(0, 10))
        tk.Label(pub_card, text="Javni ključevi", font=FONT_H2, bg=PANEL, fg=BLUE_D).pack(anchor="w", padx=14, pady=(10,4))
        separator(pub_card).pack(fill="x", padx=14)
        cols = ("Ime", "Email", "ID ključa", "Veličina (bit)", "Kreiran")
        self.pub_tree = self._make_tree(pub_card, cols)
        self.pub_tree.pack(fill="both", expand=True, padx=14, pady=(4, 10))

        priv_card = card(body)
        priv_card.pack(fill="both", expand=True)
        tk.Label(priv_card, text="Privatni ključevi", font=FONT_H2, bg=PANEL, fg=PINK_D).pack(anchor="w", padx=14, pady=(10,4))
        separator(priv_card).pack(fill="x", padx=14)
        self.priv_tree = self._make_tree(priv_card, cols)
        self.priv_tree.pack(fill="both", expand=True, padx=14, pady=(4, 4))

        btn_row = tk.Frame(priv_card, bg=PANEL)
        btn_row.pack(fill="x", padx=14, pady=(0, 10))
        styled_btn(btn_row, "🔄 Osveži", self._refresh_keyring).pack(side="left", padx=(0,8))
        styled_btn(btn_row, "🗑  Obriši par ključeva", self._delete_selected_key,
                   color=PINK_D, fg=WHITE).pack(side="left")

    def _make_tree(self, parent, cols):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("PGP.Treeview",
                        background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, rowheight=26, font=FONT_BODY)
        style.configure("PGP.Treeview.Heading",
                        background=BLUE_L, foreground=TEXT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("PGP.Treeview", background=[("selected", PINK_L)],
                  foreground=[("selected", TEXT)])
        tree = ttk.Treeview(parent, columns=cols, show="headings",
                            style="PGP.Treeview", height=6)
        widths = [120, 160, 140, 100, 140]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="w")
        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        return tree

    def _refresh_keyring(self):
        for tree in (self.pub_tree, self.priv_tree):
            tree.delete(*tree.get_children())
        try:
            kr = load_keyring()
            for k in kr["public_keys"]:
                self.pub_tree.insert("", "end", values=(
                    k.get("name",""), k.get("email",""),
                    k.get("key_id",""), k.get("key_size",""),
                    k.get("created_at","")
                ))
            for k in kr["private_keys"]:
                self.priv_tree.insert("", "end", values=(
                    k.get("name",""), k.get("email",""),
                    k.get("key_id",""), k.get("key_size",""),
                    k.get("created_at","")
                ))
        except Exception as e:
            messagebox.showerror("Greška", str(e))

    def _delete_selected_key(self):
        sel = self.priv_tree.selection()
        if not sel:
            messagebox.showwarning("Nema odabira", "Odaberi red u listi privatnih ključeva.")
            return
        vals = self.priv_tree.item(sel[0], "values")
        key_id = vals[2]
        email = vals[1]

        if messagebox.askyesno("Potvrda brisanja", f"Obrisati par ključeva za {email}?\nID: {key_id}"):
            try:
                delete_key_pair(key_id)
                self._refresh_keyring()
                messagebox.showinfo("Obrisano", f"Ključ {key_id} je obrisan.")
            except Exception as e:
                messagebox.showerror("Greška", str(e))

    def _build_newkey_page(self):
        p = self.pages["newkey"]
        self._page_header(p, "Generisanje novog para ključeva",
                          "Unesite podatke i izaberite veličinu ključa")

        outer = tk.Frame(p, bg=BG)
        outer.pack(expand=True)

        frm = card(outer)
        frm.pack(padx=60, pady=20, ipadx=20, ipady=20)

        tk.Label(frm, text="Ime", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=0, column=0, sticky="w", padx=10, pady=8)
        self.entry_name = tk.Entry(frm, font=FONT_BODY, width=34, relief="solid", bd=1)
        self.entry_name.grid(row=0, column=1, padx=10, pady=8)

        tk.Label(frm, text="Email", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=1, column=0, sticky="w", padx=10, pady=8)
        self.entry_email = tk.Entry(frm, font=FONT_BODY, width=34, relief="solid", bd=1)
        self.entry_email.grid(row=1, column=1, padx=10, pady=8)

        tk.Label(frm, text="Lozinka za privatni ključ", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=2, column=0, sticky="w", padx=10, pady=8)
        self.entry_pass = tk.Entry(frm, font=FONT_BODY, width=34, relief="solid", bd=1, show="*")
        self.entry_pass.grid(row=2, column=1, padx=10, pady=8)

        tk.Label(frm, text="Potvrdi lozinku", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=3, column=0, sticky="w", padx=10, pady=8)
        self.entry_pass2 = tk.Entry(frm, font=FONT_BODY, width=34, relief="solid", bd=1, show="*")
        self.entry_pass2.grid(row=3, column=1, padx=10, pady=8)

        tk.Label(frm, text="Veličina ključa", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=4, column=0, sticky="w", padx=10, pady=8)
        self.key_size_var = tk.StringVar(value="2048")
        size_frame = tk.Frame(frm, bg=PANEL)
        size_frame.grid(row=4, column=1, sticky="w", padx=10, pady=8)
        for val in ("1024", "2048"):
            tk.Radiobutton(size_frame, text=f"{val} bit", variable=self.key_size_var,
                           value=val, bg=PANEL, fg=TEXT, font=FONT_BODY,
                           selectcolor=BLUE_L, activebackground=PANEL).pack(side="left", padx=8)

        styled_btn(frm, "🔑  Generiši ključeve", self._do_generate_key,
                   color=BLUE_M).grid(row=5, column=0, columnspan=2, pady=16)

        self.gen_status = tk.Label(frm, text="", font=FONT_BODY, bg=PANEL, fg=BLUE_D,
                                   wraplength=400, justify="center")
        self.gen_status.grid(row=6, column=0, columnspan=2)

    def _do_generate_key(self):
        name = self.entry_name.get().strip()
        email = self.entry_email.get().strip()
        pwd = self.entry_pass.get()
        pwd2 = self.entry_pass2.get()
        size = int(self.key_size_var.get())

        if not name or not email or not pwd:
            self.gen_status.config(text="⚠  Sva polja su obavezna.", fg=PINK_D)
            return

        if pwd != pwd2:
            self.gen_status.config(text="⚠  Lozinke se ne poklapaju.", fg=PINK_D)
            return

        try:
            generate_key_pair(name, email, size, pwd)
            self.gen_status.config(
                text=f"✔  Ključevi za {name} ({email}) su uspešno generisani.", fg=BLUE_D
            )

            for e in (self.entry_name, self.entry_email, self.entry_pass, self.entry_pass2):
                e.delete(0, "end")

        except Exception as ex:
            self.gen_status.config(text=f"✘  {ex}", fg=PINK_D)


    def _build_importexport_page(self):
        p = self.pages["importexport"]
        self._page_header(p, "Uvoz i Izvoz ključeva", "Radite sa .pem fajlovima")

        body = tk.Frame(p, bg=BG)
        body.pack(expand=True, fill="both")

        exp = card(body)
        exp.pack(padx=50, pady=(16, 8), ipadx=16, ipady=14, fill="x")
        section_label(exp, "📤  Izvoz ključa").pack(anchor="w", padx=10, pady=(8,4))
        separator(exp).pack(fill="x", padx=10)

        ef = tk.Frame(exp, bg=PANEL); ef.pack(pady=10, padx=10, fill="x")
        tk.Label(ef, text="Ime korisnika:", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=0, column=0, sticky="w", pady=6)
        self.exp_name = tk.Entry(ef, font=FONT_BODY, width=28, relief="solid", bd=1)
        self.exp_name.grid(row=0, column=1, padx=8)

        self.exp_type = tk.StringVar(value="public")
        for i, (lbl, val) in enumerate([("Samo javni ključ","public"),("Ceo par ključeva","pair")]):
            tk.Radiobutton(ef, text=lbl, variable=self.exp_type, value=val,
                           bg=PANEL, fg=TEXT, font=FONT_BODY,
                           selectcolor=BLUE_L).grid(row=1, column=i, sticky="w", padx=4, pady=4)

        styled_btn(exp, "Izvezi ➜", self._do_export, color=BLUE_M).pack(anchor="w", padx=10, pady=(0,10))

        imp = card(body)
        imp.pack(padx=50, pady=(0, 16), ipadx=16, ipady=14, fill="x")
        section_label(imp, "📥  Uvoz para ključeva").pack(anchor="w", padx=10, pady=(8,4))
        separator(imp).pack(fill="x", padx=10)



        imp_btn_row = tk.Frame(imp, bg=PANEL)
        imp_btn_row.pack(anchor="w", padx=10, pady=(0,6))

        styled_btn(
            imp_btn_row,
            "Odaberi javni i privatni .pem ➜",
            self._do_import,
            color=PINK_M,
            fg=TEXT
        ).pack(side="left", padx=(0,8))

        styled_btn(
            imp_btn_row,
            "Odaberi samo javni .pem ➜",
            self._do_import_public,
            color=BLUE_M
        ).pack(side="left")

        self.imp_status = tk.Label(imp, text="", font=FONT_BODY, bg=PANEL, fg=BLUE_D,
                                   wraplength=760, justify="left")
        self.imp_status.pack(anchor="w", padx=10, pady=(0,6))

    def _do_export(self):
        name = self.exp_name.get().strip()
        if not name:
            messagebox.showwarning("Greška", "Unesite ime korisnika.")
            return
        kr = load_keyring()
        exp_type = self.exp_type.get()

        pub_candidates = [k for k in kr["public_keys"] if k["name"].lower() == name.lower()]
        priv_candidates = [k for k in kr["private_keys"] if k["name"].lower() == name.lower()]

        if exp_type == "public" and not pub_candidates:
            messagebox.showwarning("Nije pronađeno", f"Nema javnih ključeva za '{name}'.")
            return
        if exp_type == "pair" and not pub_candidates and not priv_candidates:
            messagebox.showwarning("Nije pronađeno", f"Nema ključeva za '{name}'.")
            return

        chosen_pub = None
        chosen_priv = None

        if exp_type == "public":
            chosen_pub = self._pick_public_key(pub_candidates, name)
            if chosen_pub is None:
                return
        else:
            if pub_candidates:
                chosen_pub = self._pick_public_key(pub_candidates, name)
                if chosen_pub is None:
                    return
                matching_priv = [k for k in priv_candidates if k.get("key_id") == chosen_pub.get("key_id")]
                chosen_priv = matching_priv[0] if matching_priv else None
            elif priv_candidates:
                chosen_priv = self._pick_private_key(priv_candidates, name)
                if chosen_priv is None:
                    return

        dest = filedialog.askdirectory(title="Odaberi odredišnu mapu")
        if not dest:
            return

        dest_path = Path(dest)
        exported = []

        if chosen_pub:
            src = Path(chosen_pub["path"])
            shutil.copy(src, dest_path / src.name)
            exported.append(src.name)

        if exp_type == "pair" and chosen_priv:
            src = Path(chosen_priv["path"])
            shutil.copy(src, dest_path / src.name)
            exported.append(src.name)

        if exported:
            messagebox.showinfo("Izvoz uspešan", f"Izvezeno:\n" + "\n".join(exported))
        else:
            messagebox.showwarning("Nije izvezeno", "Nije odabran nijedan ključ za izvoz.")

    def _do_import(self):
        public_path = filedialog.askopenfilename(
            title="Odaberi JAVNI .pem ključ",
            filetypes=[("PEM fajlovi", "*.pem"), ("Svi fajlovi", "*.*")]
        )
        if not public_path:
            return

        private_path = filedialog.askopenfilename(
            title="Odaberi PRIVATNI .pem ključ iz istog para",
            filetypes=[("PEM fajlovi", "*.pem"), ("Svi fajlovi", "*.*")]
        )
        if not private_path:
            return

        name = simpledialog.askstring(
            "Ime",
            "Unesite ime vlasnika para ključeva:",
            parent=self
        )

        email = simpledialog.askstring(
            "Email",
            "Unesite email vlasnika para ključeva:",
            parent=self
        )

        if not name or not email:
            return

        password = ask_password(
            self,
            "Lozinka privatnog ključa",
            f"Unesite lozinku privatnog ključa za {email}:"
        )

        if password is None:
            return

        try:
            result = import_key_pair(
                public_source_path=public_path,
                private_source_path=private_path,
                name=name,
                email=email,
                password=password
            )

            public_info = result["public"]
            private_info = result["private"]
            key_id = result["key_id"]

            self.imp_status.config(
                text=(
                    f"✔  Uvezen par ključeva za {name} <{email}>\n"
                    f"Key ID: {key_id}\n"
                    f"Javni: {Path(public_info['path']).name}\n"
                    f"Privatni: {Path(private_info['path']).name}"
                ),
                fg=BLUE_D
            )

            self._refresh_keyring()

        except ValueError as ex:
            messagebox.showerror("Greška", str(ex))
        except Exception as ex:
            messagebox.showerror("Greška", f"Neočekivana greška: {ex}")

    def _do_import_public(self):
        public_path = filedialog.askopenfilename(
            title="Odaberi JAVNI .pem ključ",
            filetypes=[("PEM fajlovi", "*.pem"), ("Svi fajlovi", "*.*")]
        )
        if not public_path:
            return

        name = simpledialog.askstring(
            "Ime",
            "Unesite ime vlasnika javnog ključa:",
            parent=self
        )

        email = simpledialog.askstring(
            "Email",
            "Unesite email vlasnika javnog ključa:",
            parent=self
        )

        if not name or not email:
            return

        try:
            result = import_public_key(
                source_path=public_path,
                name=name,
                email=email
            )

            public_info = result["public"]
            key_id = result["key_id"]

            self.imp_status.config(
                text=(
                    f"✔  Uvezen javni ključ za {name} <{email}>\n"
                    f"Key ID: {key_id}\n"
                    f"Javni: {Path(public_info['path']).name}"
                ),
                fg=BLUE_D
            )

            self._refresh_keyring()

        except ValueError as ex:
            messagebox.showerror("Greška", str(ex))
        except Exception as ex:
            messagebox.showerror("Greška", f"Neočekivana greška: {ex}")


    def _build_send_page(self):
        p = self.pages["send"]
        self._page_header(p, "Slanje poruke", "Konfigurišite PGP parametre i pošaljite")

        scroll_canvas = tk.Canvas(p, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(p, orient="vertical", command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        scroll_canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(scroll_canvas, bg=BG)
        win = scroll_canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: scroll_canvas.configure(
            scrollregion=scroll_canvas.bbox("all")))
        scroll_canvas.bind("<Configure>", lambda e: scroll_canvas.itemconfig(
            win, width=e.width))

        uf = card(inner)
        uf.pack(fill="x", padx=24, pady=(12,6), ipadx=14, ipady=10)
        section_label(uf, "👤  Pošiljalac i Primalac").pack(anchor="w", padx=10, pady=(8,4))
        separator(uf).pack(fill="x", padx=10)
        row = tk.Frame(uf, bg=PANEL); row.pack(padx=10, pady=8, fill="x")
        tk.Label(row, text="Vaše ime (pošiljalac):", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=0, column=0, sticky="w", pady=6)
        self.send_sender = tk.Entry(row, font=FONT_BODY, width=28, relief="solid", bd=1)
        self.send_sender.grid(row=0, column=1, padx=8)
        tk.Label(row, text="Ime primaoca:", font=FONT_BODY, bg=PANEL, fg=TEXT).grid(
            row=1, column=0, sticky="w", pady=6)
        self.send_receiver = tk.Entry(row, font=FONT_BODY, width=28, relief="solid", bd=1)
        self.send_receiver.grid(row=1, column=1, padx=8)

        of = card(inner)
        of.pack(fill="x", padx=24, pady=6, ipadx=14, ipady=10)
        section_label(of, "⚙️  Opcije").pack(anchor="w", padx=10, pady=(8,4))
        separator(of).pack(fill="x", padx=10)
        orow = tk.Frame(of, bg=PANEL); orow.pack(padx=10, pady=8, fill="x")

        self.opt_sign     = tk.BooleanVar()
        self.opt_compress = tk.BooleanVar()
        self.opt_encrypt  = tk.BooleanVar(value=True)
        self.opt_radix    = tk.BooleanVar()

        for col, (text, var) in enumerate([
            ("✏️ Potpiši",      self.opt_sign),
            ("🗜 Kompresuj",    self.opt_compress),
            ("🔒 Enkriptuj",    self.opt_encrypt),
            ("📜 Radix-64",     self.opt_radix),
        ]):
            tk.Checkbutton(orow, text=text, variable=var,
                           bg=PANEL, fg=TEXT, font=FONT_BODY,
                           selectcolor=PINK_L, activebackground=PANEL,
                           command=self._update_send_options).grid(
                               row=0, column=col, padx=14, sticky="w")

        af = tk.Frame(of, bg=PANEL); af.pack(padx=10, pady=(0,8), fill="x")
        tk.Label(af, text="Algoritam:", font=FONT_BODY, bg=PANEL, fg=TEXT).pack(side="left")
        self.alg_var = tk.StringVar(value="1")
        self.rb_aes = tk.Radiobutton(af, text="AES128", variable=self.alg_var, value="1",
                                     bg=PANEL, fg=TEXT, font=FONT_BODY, selectcolor=BLUE_L)
        self.rb_aes.pack(side="left", padx=12)
        self.rb_des = tk.Radiobutton(af, text="TripleDES", variable=self.alg_var, value="2",
                                     bg=PANEL, fg=TEXT, font=FONT_BODY, selectcolor=BLUE_L)
        self.rb_des.pack(side="left")

        mf = card(inner)
        mf.pack(fill="x", padx=24, pady=6, ipadx=14, ipady=10)
        section_label(mf, "📝  Poruka").pack(anchor="w", padx=10, pady=(8,4))
        separator(mf).pack(fill="x", padx=10)
        self.send_msg = tk.Text(mf, height=5, font=FONT_BODY, relief="solid", bd=1,
                                bg=WHITE, fg=TEXT, wrap="word")
        self.send_msg.pack(fill="x", padx=10, pady=8)

        bf = tk.Frame(inner, bg=BG); bf.pack(padx=24, pady=10, fill="x")
        styled_btn(bf, "📤  Pošalji poruku", self._do_send, color=BLUE_M).pack(side="left")
        self.send_status = tk.Label(bf, text="", font=FONT_BODY, bg=BG, fg=BLUE_D,
                                    wraplength=500)
        self.send_status.pack(side="left", padx=16)

    def _update_send_options(self):
        state = "normal" if self.opt_encrypt.get() else "disabled"
        self.rb_aes.config(state=state)
        self.rb_des.config(state=state)

    def _do_send(self):
        sender = self.send_sender.get().strip()
        receiver = self.send_receiver.get().strip()
        message = self.send_msg.get("1.0", "end").strip()

        if not sender or not receiver or not message:
            self.send_status.config(text="⚠  Sva polja moraju biti popunjena.", fg=PINK_D)
            return

        use_sign = self.opt_sign.get()
        use_encrypt = self.opt_encrypt.get()
        use_compress = self.opt_compress.get()
        use_radix = self.opt_radix.get()

        kr = load_keyring()

        priv_keys = [
            k for k in kr.get("private_keys", [])
            if k["name"].lower() == sender.lower()
        ]

        if not priv_keys:
            self.send_status.config(
                text=f"⚠  Nema privatnih ključeva za pošiljaoca '{sender}' u prstenu.",
                fg=PINK_D
            )
            return

        sender_key = self._pick_private_key(priv_keys, sender)

        if sender_key is None:
            self.send_status.config(
                text="⚠  Otkazano — nije odabran privatni ključ pošiljaoca.",
                fg=PINK_D
            )
            return


        pub_keys = [
            k for k in kr.get("public_keys", [])
            if k["name"].lower() == receiver.lower()
        ]

        if not pub_keys:
            self.send_status.config(
                text=f"⚠  Nema javnih ključeva za primaoca '{receiver}' u prstenu.",
                fg=PINK_D
            )
            return

        recv_key = self._pick_public_key(pub_keys, receiver)

        if recv_key is None:
            self.send_status.config(
                text="⚠  Otkazano — nije odabran javni ključ primaoca.",
                fg=PINK_D
            )
            return


        pgp = {
            "sender_id": sender_key.get("key_id", ""),
            "receiver_id": recv_key.get("key_id", ""),

            "sender_name": sender_key.get("name", sender),
            "sender_email": sender_key.get("email", ""),

            "receiver_name": recv_key.get("name", receiver),
            "receiver_email": recv_key.get("email", ""),

            "signed": use_sign,
            "encrypted": use_encrypt,
            "compressed": use_compress,
            "radix64": use_radix,

            "hash": "SHA-1" if use_sign else None,
            "algorithm": None,
            "signature": None,
            "encrypted_session_key": None,
            "iv": None,
            "message": None,
            "ciphertext": None,
        }

        working_message = message

        if use_sign:
            password = ask_password(
                self,
                "Lozinka",
                f"Unesite lozinku za privatni ključ:\n"
                f"{sender_key['name']} <{sender_key['email']}>\n"
                f"ID: {sender_key['key_id']}"
            )

            if password is None:
                self.send_status.config(text="⚠  Otkazano.", fg=PINK_D)
                return

            try:
                signature = sign_message(
                    working_message,
                    sender_key["path"],
                    password
                )

                if use_radix:
                    pgp["signature"] = base64.b64encode(signature).decode()
                else:
                    pgp["signature"] = signature.hex()

            except Exception as ex:
                self.send_status.config(
                    text=f"✘  Greška pri potpisivanju. Možda je pogrešna lozinka: {ex}",
                    fg=PINK_D
                )
                return

        if use_compress:
            working_message = compress_message_to_hex(working_message)

        if use_encrypt:
            try:
                alg = self.alg_var.get()

                if alg == "1":
                    ciphertext, enc_sk, iv = encrypt_message_aes128(
                        working_message,
                        recv_key["path"]
                    )
                    pgp["algorithm"] = "AES128"

                elif alg == "2":
                    ciphertext, enc_sk, iv = encrypt_message_triple_des(
                        working_message,
                        recv_key["path"]
                    )
                    pgp["algorithm"] = "TripleDES"

                else:
                    self.send_status.config(text="⚠  Nepoznat algoritam.", fg=PINK_D)
                    return

                if use_radix:
                    pgp["ciphertext"] = base64.b64encode(ciphertext).decode()
                    pgp["encrypted_session_key"] = base64.b64encode(enc_sk).decode()
                    pgp["iv"] = base64.b64encode(iv).decode()
                else:
                    pgp["ciphertext"] = ciphertext.hex()
                    pgp["encrypted_session_key"] = enc_sk.hex()
                    pgp["iv"] = iv.hex()

            except Exception as ex:
                self.send_status.config(
                    text=f"✘  Greška pri enkripciji: {ex}",
                    fg=PINK_D
                )
                return

        else:
            if use_radix:
                pgp["message"] = base64.b64encode(working_message.encode()).decode()
            else:
                pgp["message"] = working_message

        internal_path = MESSAGES_DIR / "potpisana_poruka.pgp"

        with open(internal_path, "w", encoding="utf-8") as f:
            json.dump(pgp, f, indent=4, ensure_ascii=False)

        dest = filedialog.asksaveasfilename(
            title="Sačuvaj PGP poruku",
            defaultextension=".pgp",
            filetypes=[("PGP fajlovi", "*.pgp"), ("Svi fajlovi", "*.*")],
            initialfile="poruka.pgp"
        )

        if dest:
            shutil.copy(internal_path, dest)
            self.send_status.config(text=f"✔  Poruka sačuvana: {dest}", fg=BLUE_D)
        else:
            self.send_status.config(text=f"✔  Poruka kreirana u {internal_path}", fg=BLUE_D)

    def _build_receive_page(self):
        p = self.pages["receive"]
        self._page_header(p, "Prijem poruke", "Otvorite .pgp fajl — dekriptujte i verifikujte")

        top = tk.Frame(p, bg=BG); top.pack(fill="x", padx=24, pady=(12,0))
        styled_btn(top, "📂  Odaberi .pgp fajl", self._do_receive, color=BLUE_M).pack(side="left")
        self.recv_file_lbl = tk.Label(top, text="Nije odabran fajl", font=FONT_BODY,
                                      bg=BG, fg=TEXT_MUTE)
        self.recv_file_lbl.pack(side="left", padx=12)

        res_card = card(p)
        res_card.pack(fill="both", expand=True, padx=24, pady=10)

        section_label(res_card, "📋  Informacije o poruci").pack(anchor="w", padx=10, pady=(8,4))
        separator(res_card).pack(fill="x", padx=10)

        self.recv_info = tk.Text(res_card, height=9, font=FONT_BODY, relief="flat",
                                  bg=WHITE, fg=TEXT, state="disabled", wrap="word")
        self.recv_info.pack(fill="x", padx=10, pady=(6,2))

        section_label(res_card, "✉️  Originalna poruka").pack(anchor="w", padx=10, pady=(10,4))
        separator(res_card).pack(fill="x", padx=10)

        self.recv_msg = tk.Text(res_card, height=5, font=FONT_MONO, relief="flat",
                                 bg=WHITE, fg=TEXT, state="disabled", wrap="word")
        self.recv_msg.pack(fill="both", expand=True, padx=10, pady=(4,2))

        btn_row = tk.Frame(res_card, bg=PANEL); btn_row.pack(padx=10, pady=8, fill="x")
        styled_btn(btn_row, "💾  Sačuvaj poruku", self._save_received_msg,
                   color=PINK_M, fg=TEXT).pack(side="left")
        self.recv_status = tk.Label(btn_row, text="", font=FONT_BODY, bg=PANEL, fg=BLUE_D,
                                    wraplength=500)
        self.recv_status.pack(side="left", padx=12)

        self._received_message = None

    def _do_receive(self):
        path = filedialog.askopenfilename(
            title="Odaberi .pgp fajl",
            filetypes=[("PGP fajlovi","*.pgp"), ("Svi fajlovi","*.*")]
        )
        if not path:
            return

        self.recv_file_lbl.config(text=path)
        dest = MESSAGES_DIR / "potpisana_poruka.pgp"
        shutil.copy(path, dest)

        try:
            with open(dest, "r", encoding="utf-8") as f:
                pgp = json.load(f)
        except Exception as e:
            self._show_recv_error(f"Ne mogu da otvorim fajl:\n{e}")
            return

        message = None
        info_lines = []
        sig_result = None

        try:
            if pgp.get("encrypted"):
                receiver_id = pgp.get("receiver_id", "")
                receiver_name = pgp.get("receiver_name", "")

                priv_key = find_key_by_id("private", receiver_id)

                if not priv_key:
                    self._show_recv_error(
                        f"Nema privatnog ključa za receiver_id:\n{receiver_id}\n\n"
                        f"Uvezite privatni ključ primaoca u prsten."
                    )
                    return

                password = ask_password(
                    self,
                    "Lozinka",
                    f"Unesite lozinku za privatni ključ primaoca:\n"
                    f"{receiver_name}\n"
                    f"ID: {receiver_id}"
                )

                if password is None:
                    return

                is_radix = pgp.get("radix64", False)
                try:
                    if is_radix:
                        ciphertext = base64.b64decode(pgp["ciphertext"].encode())
                        enc_sk     = base64.b64decode(pgp["encrypted_session_key"].encode())
                        iv         = base64.b64decode(pgp["iv"].encode())
                    else:
                        ciphertext = bytes.fromhex(pgp["ciphertext"])
                        enc_sk     = bytes.fromhex(pgp["encrypted_session_key"])
                        iv         = bytes.fromhex(pgp["iv"])

                    session_key = decrypt_session_key(enc_sk, priv_key["path"], password)
                except Exception:
                    self._show_recv_error("❌  Dekripcija session ključa nije uspela.\n"
                                          "Proverite da li je unesena ispravna lozinka.")
                    return

                alg = pgp.get("algorithm", "")
                try:
                    if alg == "AES128":
                        message = decrypt_message_aes128(ciphertext, session_key, iv)
                    elif alg == "TripleDES":
                        message = decrypt_message_triple_des(ciphertext, session_key, iv)
                    else:
                        self._show_recv_error(f"Nepoznat algoritam: {alg}")
                        return
                except Exception:
                    self._show_recv_error("❌  Dekripcija poruke nije uspela.\n"
                                          "Fajl je možda izmenjen ili oštećen.")
                    return

            else:
                message = pgp.get("message", "")
                if pgp.get("radix64") and message:
                    try:
                        message = base64.b64decode(message.encode()).decode("utf-8")
                    except Exception:
                        self._show_recv_error("❌  Greška pri dekodiranju Radix-64 poruke.")
                        return

            if pgp.get("compressed"):
                try:
                    message = decompress_message_from_hex(message)
                except Exception:
                    self._show_recv_error("❌  Greška pri dekompresiji poruke.\n"
                                          "Fajl je možda izmenjen.")
                    return


            if pgp.get("signed"):
                sender_id = pgp.get("sender_id", "")
                sender_name = pgp.get("sender_name", "")

                pub_key = find_key_by_id("public", sender_id)

                if not pub_key:
                    sig_result = (
                        False,
                        f"⚠  Javni ključ pošiljaoca nije pronađen.\n"
                        f"Sender ID: {sender_id}\n"
                        f"Uvezite javni ključ pošiljaoca."
                    )
                else:
                    try:
                        if pgp.get("radix64"):
                            sig = base64.b64decode(pgp["signature"].encode())
                        else:
                            sig = bytes.fromhex(pgp["signature"])

                        valid = verify_signature(message, sig, pub_key["path"])

                        if valid:
                            sig_result = (
                                True,
                                f"✔  Potpis VALIDAN — Autor: {sender_name} <{pub_key['email']}> | ID: {sender_id}"
                            )
                        else:
                            sig_result = (
                                False,
                                "❌  Potpis NIJE validan! Poruka je možda izmenjena."
                            )

                    except Exception as ex:
                        sig_result = (
                            False,
                            f"❌  Greška pri verifikaciji potpisa: {ex}"
                        )
            info_lines = [
                f"Pošiljalac:    {pgp.get('sender_name','-')} <{pgp.get('sender_email','-')}>",
                f"Sender ID:     {pgp.get('sender_id','-')}",
                f"Primalac:      {pgp.get('receiver_name','-')} <{pgp.get('receiver_email','-')}>",
                f"Receiver ID:   {pgp.get('receiver_id','-')}",
                f"Enkriptovana:  {'Da  —  algoritam: ' + pgp.get('algorithm','') if pgp.get('encrypted') else 'Ne'}",
                f"Potpisana:     {'Da  —  hash: SHA-1' if pgp.get('signed') else 'Ne'}",
                f"Kompresovana:  {'Da' if pgp.get('compressed') else 'Ne'}",
                f"Radix-64:      {'Da' if pgp.get('radix64') else 'Ne'}",
            ]
            if sig_result:
                info_lines.append("")
                info_lines.append(f"Status potpisa: {sig_result[1]}")

            self._received_message = message

            if sig_result and not sig_result[0]:
                self.recv_status.config(
                    text="⚠  Poruka primljena ali potpis nije validan!", fg=PINK_D)
            else:
                self.recv_status.config(text="✔  Poruka uspešno primljena.", fg=BLUE_D)

        except Exception as ex:
            info_lines = [f"❌  Neočekivana greška pri obradi:\n{ex}"]
            self.recv_status.config(text="Prijem neuspešan.", fg=PINK_D)

        for widget, content in [
            (self.recv_info, "\n".join(info_lines)),
            (self.recv_msg,  message or ""),
        ]:
            widget.config(state="normal")
            widget.delete("1.0", "end")
            widget.insert("1.0", content)
            widget.config(state="disabled")

    def _show_recv_error(self, msg):
        for widget in (self.recv_info, self.recv_msg):
            widget.config(state="normal")
            widget.delete("1.0", "end")
        self.recv_info.insert("1.0", f"❌  {msg}")
        for widget in (self.recv_info, self.recv_msg):
            widget.config(state="disabled")
        self.recv_status.config(text="Prijem neuspešan.", fg=PINK_D)

    def _save_received_msg(self):
        if not self._received_message:
            messagebox.showwarning("Nema poruke", "Prvo primite poruku.")
            return
        dest = filedialog.asksaveasfilename(
            title="Sačuvaj originalnu poruku",
            defaultextension=".txt",
            filetypes=[("Tekstualni fajl","*.txt"), ("Svi fajlovi","*.*")],
            initialfile="primljena_poruka.txt"
        )
        if dest:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(self._received_message)
            self.recv_status.config(text=f"✔  Sačuvano: {dest}", fg=BLUE_D)


    def _pick_private_key(self, priv_keys, sender_name=""):
        dialog = tk.Toplevel(self)
        dialog.title("Odaberi privatni ključ za potpis")
        dialog.configure(bg=PANEL)
        dialog.resizable(False, False)
        dialog.grab_set()

        lbl = f"Privatni ključevi za '{sender_name}':" if sender_name else "Odaberite privatni ključ:"
        tk.Label(dialog, text=lbl,
                 font=FONT_BODY, bg=PANEL, fg=TEXT, wraplength=380).pack(padx=20, pady=(16,8))

        selected = [None]

        style = ttk.Style()
        style.configure("Pick.Treeview", background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, rowheight=28, font=FONT_BODY)
        style.configure("Pick.Treeview.Heading", background=BLUE_L, foreground=TEXT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Pick.Treeview", background=[("selected", PINK_L)], foreground=[("selected", TEXT)])

        cols = ("Ime", "Email", "ID ključa", "Veličina (bit)")
        tree = ttk.Treeview(dialog, columns=cols, show="headings",
                            style="Pick.Treeview", height=min(len(priv_keys), 6))
        for col, w in zip(cols, [120, 180, 140, 100]):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="w")
        for k in priv_keys:
            tree.insert("", "end", values=(k.get("name",""), k.get("email",""),
                                            k.get("key_id",""), k.get("key_size","")))
        tree.pack(padx=20, pady=(0,10))
        if priv_keys:
            tree.selection_set(tree.get_children()[0])

        def on_ok():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                selected[0] = priv_keys[idx]
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        btn_row = tk.Frame(dialog, bg=PANEL)
        btn_row.pack(pady=(0,16))
        styled_btn(btn_row, "Odaberi", on_ok, color=BLUE_M).pack(side="left", padx=6)
        styled_btn(btn_row, "Otkaži", on_cancel, color=PINK_M).pack(side="left", padx=6)

        tree.bind("<Double-1>", lambda e: on_ok())
        dialog.wait_window()
        return selected[0]

    def _pick_public_key(self, pub_keys, receiver_name=""):
        dialog = tk.Toplevel(self)
        dialog.title("Odaberi javni ključ primaoca")
        dialog.configure(bg=PANEL)
        dialog.resizable(False, False)
        dialog.grab_set()

        lbl = f"Javni ključevi za '{receiver_name}':" if receiver_name else "Odaberite javni ključ:"
        tk.Label(dialog, text=lbl,
                 font=FONT_BODY, bg=PANEL, fg=TEXT, wraplength=380).pack(padx=20, pady=(16,8))

        selected = [None]

        style = ttk.Style()
        style.configure("Pick.Treeview", background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, rowheight=28, font=FONT_BODY)
        style.configure("Pick.Treeview.Heading", background=BLUE_L, foreground=TEXT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Pick.Treeview", background=[("selected", PINK_L)], foreground=[("selected", TEXT)])

        cols = ("Ime", "Email", "ID ključa", "Veličina (bit)")
        tree = ttk.Treeview(dialog, columns=cols, show="headings",
                            style="Pick.Treeview", height=min(len(pub_keys), 6))
        for col, w in zip(cols, [120, 180, 140, 100]):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="w")
        for k in pub_keys:
            tree.insert("", "end", values=(k.get("name",""), k.get("email",""),
                                            k.get("key_id",""), k.get("key_size","")))
        tree.pack(padx=20, pady=(0,10))
        if pub_keys:
            tree.selection_set(tree.get_children()[0])

        def on_ok():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                selected[0] = pub_keys[idx]
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        btn_row = tk.Frame(dialog, bg=PANEL)
        btn_row.pack(pady=(0,16))
        styled_btn(btn_row, "Odaberi", on_ok, color=BLUE_M).pack(side="left", padx=6)
        styled_btn(btn_row, "Otkaži", on_cancel, color=PINK_M).pack(side="left", padx=6)

        tree.bind("<Double-1>", lambda e: on_ok())
        dialog.wait_window()
        return selected[0]

    def _page_header(self, parent, title, subtitle=""):
        hdr = tk.Frame(parent, bg=PINK_L)
        hdr.pack(fill="x")
        tk.Label(hdr, text=title, font=FONT_H1, bg=PINK_L, fg=TEXT,
                 pady=14, padx=24).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=FONT_BODY, bg=PINK_L,
                     fg=TEXT_MUTE, padx=26).pack(anchor="w")
        tk.Frame(parent, height=3, bg=BLUE_M).pack(fill="x")


if __name__ == "__main__":
    app = PGPApp()
    app.mainloop()