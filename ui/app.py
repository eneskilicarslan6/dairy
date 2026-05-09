import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageFilter
import os
from database.queries import insert_activity, get_todays_activities, insert_daily_report, get_last_7_days_scores, register_user, login_user, create_diary, get_diaries, get_diary_content, update_diary_content, delete_diary, update_diary_title, append_to_todays_diary, get_todays_diary_text
from ai_engine.analyzer import DAiryAnalyzer

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

DAIRY_ORANGE = "#FF7A00"
DAIRY_ORANGE_HOVER = "#E06B00"
BG_COLOR = "#1E1E1E"
FRAME_COLOR = "#2B2B2B"
DIARY_BG = "#FDF5E6"
DIARY_FG = "#111111"

class DAiryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("DAİRY | Kişisel Yaşam Koçu")
        self.geometry("1000x700")
        self.configure(fg_color=BG_COLOR)
        self.analyzer = DAiryAnalyzer()
        self.current_user_id = None
        self.frames = {}
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.setup_auth_frame()
        self.show_auth()

    def show_auth(self):
        if hasattr(self, 'main_container'): self.main_container.grid_forget()
        self.auth_frame.grid(row=0, column=0, sticky="nsew")

    def setup_main_ui(self):
        self.auth_frame.grid_forget()
        self.main_container = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self.main_container.grid(row=0, column=0, sticky="nsew")
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(self.main_container, width=200, corner_radius=0, fg_color=FRAME_COLOR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="DAİRY", font=ctk.CTkFont(size=28, weight="bold"), text_color=DAIRY_ORANGE)
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 30))

        self.btn_dashboard = ctk.CTkButton(self.sidebar, text="Dashboard", fg_color="transparent", hover_color=FRAME_COLOR, anchor="w", command=self.show_dashboard)
        self.btn_dashboard.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.btn_diaries = ctk.CTkButton(self.sidebar, text="Günlükler", fg_color="transparent", hover_color=FRAME_COLOR, anchor="w", command=self.show_diaries)
        self.btn_diaries.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        self.btn_add_activity = ctk.CTkButton(self.sidebar, text="Hızlı Aktivite Ekle", fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, anchor="w", command=self.show_add_activity)
        self.btn_add_activity.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.btn_daily_report = ctk.CTkButton(self.sidebar, text="Gün Sonu Raporu", fg_color="transparent", hover_color=FRAME_COLOR, anchor="w", command=self.show_daily_report)
        self.btn_daily_report.grid(row=4, column=0, padx=20, pady=10, sticky="ew")

        self.btn_logout = ctk.CTkButton(self.sidebar, text="Çıkış Yap", fg_color="#8B0000", hover_color="#5C0000", anchor="w", command=self.logout)
        self.btn_logout.grid(row=6, column=0, padx=20, pady=20, sticky="ew")

        self.content_frame = ctk.CTkFrame(self.main_container, corner_radius=15, fg_color=BG_COLOR)
        self.content_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.content_frame.grid_rowconfigure(1, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.setup_dashboard_frame()
        self.setup_add_activity_frame()
        self.setup_daily_report_frame()
        self.setup_diaries_frame()
        self.setup_diary_editor_frame()
        self.show_dashboard()

    def show_frame(self, frame_name):
        for frame in self.frames.values(): frame.grid_forget()
        self.frames[frame_name].grid(row=0, column=0, sticky="nsew")
        if frame_name == "dashboard": self.draw_chart()
        elif frame_name == "diaries": self.load_diaries()

    def show_dashboard(self): self.show_frame("dashboard")
    def show_add_activity(self): self.show_frame("add_activity")
    def show_daily_report(self): self.show_frame("daily_report")
    def show_diaries(self): self.show_frame("diaries")
    
    def logout(self):
        self.current_user_id = None
        self.show_auth()

    def setup_auth_frame(self):
        self.auth_frame = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self.auth_frame.grid_columnconfigure(0, weight=1)
        self.auth_frame.grid_rowconfigure(0, weight=1)

        # Arka plan resmi yükleme ve blur efekti
        try:
            bg_image_path = os.path.join(os.path.dirname(__file__), "..", "background.jpg")
            if os.path.exists(bg_image_path):
                img = Image.open(bg_image_path)
                img = img.resize((1920, 1080))  # Pencere boyutuna göre ayarla
                img = img.filter(ImageFilter.GaussianBlur(0)) # Blur efekti
                
                self.bg_image = ctk.CTkImage(light_image=img, dark_image=img, size=(1920, 1080))
                self.bg_label = ctk.CTkLabel(self.auth_frame, image=self.bg_image, text="")
                self.bg_label.grid(row=0, column=0, sticky="nsew")
        except Exception as e:
            print(f"Arka plan yüklenemedi: {e}")
            self.bg_label = self.auth_frame

        # Emoji süslemeleri (Arka planın bozulmaması için ana frame olarak bg_label veya auth_frame kullanıyoruz)
        emojis = [("✨", 0.15, 0.2), ("🚀", 0.85, 0.2), ("🧠", 0.2, 0.8), ("📝", 0.8, 0.8), ("🌱", 0.5, 0.1)]
        for emoji, rx, ry in emojis:
            lbl = ctk.CTkLabel(self.bg_label, text=emoji, font=("Segoe UI Emoji", 48), fg_color="transparent", bg_color="transparent")
            lbl.place(relx=rx, rely=ry, anchor="center")

        inner_box = ctk.CTkFrame(self.auth_frame, corner_radius=20, fg_color=FRAME_COLOR, width=400, height=400, bg_color="transparent")
        inner_box.grid(row=0, column=0)
        inner_box.pack_propagate(False)
        inner_box.grid_propagate(False)
        
        ctk.CTkLabel(inner_box, text="DAİRY", font=("Segoe UI", 32, "bold"), text_color=DAIRY_ORANGE).pack(pady=(40,10))
        ctk.CTkLabel(inner_box, text="Hayatını Optimize Et").pack(pady=(0,30))

        self.auth_user = ctk.CTkEntry(inner_box, placeholder_text="Kullanıcı Adı", width=250)
        self.auth_user.pack(pady=10)
        self.auth_pwd = ctk.CTkEntry(inner_box, placeholder_text="Şifre", show="*", width=250)
        self.auth_pwd.pack(pady=10)

        self.auth_msg = ctk.CTkLabel(inner_box, text="", text_color="red")
        self.auth_msg.pack()

        ctk.CTkButton(inner_box, text="Giriş Yap", fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, width=250, command=self.do_login).pack(pady=10)
        ctk.CTkButton(inner_box, text="Kayıt Ol", fg_color="#333", hover_color="#444", width=250, command=self.do_register).pack(pady=10)

    def do_login(self):
        u = self.auth_user.get()
        p = self.auth_pwd.get()
        user_id = login_user(u, p)
        if user_id:
            self.current_user_id = user_id
            self.auth_msg.configure(text="", text_color="green")
            self.setup_main_ui()
        else:
            self.auth_msg.configure(text="Hatalı kullanıcı adı veya şifre.", text_color="red")

    def do_register(self):
        u = self.auth_user.get()
        p = self.auth_pwd.get()
        if len(u)<3 or len(p)<3:
            self.auth_msg.configure(text="Min 3 karakter olmalı.", text_color="red")
            return
        if register_user(u, p):
            self.auth_msg.configure(text="Kayıt Başarılı. Giriş yap.", text_color="green")
        else:
            self.auth_msg.configure(text="Bu kullanıcı adı alınmış.", text_color="red")

    # DASHBOARD
    def setup_dashboard_frame(self):
        f = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.frames["dashboard"] = f
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(f, text="Verimlilik Grafiği", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 20))
        self.chart_container = ctk.CTkFrame(f, fg_color=FRAME_COLOR, corner_radius=15)
        self.chart_container.grid(row=1, column=0, sticky="nsew")

    def draw_chart(self):
        for w in self.chart_container.winfo_children(): w.destroy()
        dates, scores = get_last_7_days_scores(self.current_user_id)
        if not dates:
            ctk.CTkLabel(self.chart_container, text="Henüz veri yok.", text_color="gray").pack(expand=True)
            return
        fig, ax = plt.subplots(figsize=(6, 4))
        fig.patch.set_facecolor(FRAME_COLOR)
        ax.set_facecolor(FRAME_COLOR)
        ax.plot(dates, scores, color=DAIRY_ORANGE, marker='o', linewidth=2, markersize=8)
        ax.set_ylim(0, 10.5)
        ax.tick_params(axis='x', colors='white')
        ax.tick_params(axis='y', colors='white')
        for spine in ['bottom', 'left']: ax.spines[spine].set_color('white')
        for spine in ['top', 'right']: ax.spines[spine].set_visible(False)
        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    # ACTIVITY
    def setup_add_activity_frame(self):
        f = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.frames["add_activity"] = f
        f.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(f, text="Hızlı Aktivite Ekle", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 20))
        ctk.CTkLabel(f, text="(Buraya gireceğiniz aktiviteler analiz edildikten sonra bugünkü günlüğünüze eklenecektir.)", text_color="gray").grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.activity_input = ctk.CTkTextbox(f, height=150, corner_radius=10, fg_color=FRAME_COLOR, border_width=1, border_color="#333")
        self.activity_input.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkButton(f, text="Günlüğe Ekle ve Analiz Et", fg_color=DAIRY_ORANGE, command=self.save_activity).grid(row=3, column=0, sticky="e")
        self.ai_response_label = ctk.CTkLabel(f, text="", text_color=DAIRY_ORANGE, wraplength=700, justify="left", font=ctk.CTkFont(size=14))
        self.ai_response_label.grid(row=4, column=0, sticky="w", pady=(20, 0))

    def save_activity(self):
        text = self.activity_input.get("1.0", "end-1c").strip()
        if not text: return
        self.ai_response_label.configure(text="Düşünüyor...", text_color="gray")
        self.update()
        ai_data = self.analyzer.analyze_activity(text)
        insert_activity(self.current_user_id, text, ai_data["category"], ai_data["ai_comment"], ai_data["productivity_score"])
        
        # Günlüğe yazma işlemi
        append_to_todays_diary(self.current_user_id, text)

        self.ai_response_label.configure(text=f"Aktivite günlüğe eklendi! Puan: {ai_data['productivity_score']}/10\nYorum: {ai_data['ai_comment']}", text_color="white")
        self.activity_input.delete("1.0", "end")

    # DAILY REPORT
    def setup_daily_report_frame(self):
        f = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.frames["daily_report"] = f
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(f, text="Değerlendirme", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 20))
        ctk.CTkLabel(f, text="(Bugünün tüm günlük raporunu okuyup değerlendirir.)", text_color="gray").grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.report_textbox = ctk.CTkTextbox(f, corner_radius=10, fg_color=FRAME_COLOR, font=ctk.CTkFont(size=14))
        self.report_textbox.grid(row=2, column=0, sticky="nsew", pady=(0, 20))
        ctk.CTkButton(f, text="Günü Yorumla", fg_color=DAIRY_ORANGE, command=self.generate_report).grid(row=3, column=0, sticky="e")

    def generate_report(self):
        self.report_textbox.delete("1.0", "end")
        self.report_textbox.insert("1.0", "Analiz...")
        self.update()
        todays_text = get_todays_diary_text(self.current_user_id)
        rep = self.analyzer.generate_daily_report(todays_text)
        insert_daily_report(self.current_user_id, rep)
        self.report_textbox.delete("1.0", "end")
        self.report_textbox.insert("1.0", rep)

    # DIARIES
    def setup_diaries_frame(self):
        f = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.frames["diaries"] = f
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)
        top_bar = ctk.CTkFrame(f, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(top_bar, text="Günlüklerim", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        ctk.CTkButton(top_bar, text="Yeni Günlük Ekle", fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, command=self.add_new_diary).pack(side="right")
        self.diaries_scroll = ctk.CTkScrollableFrame(f, fg_color="transparent")
        self.diaries_scroll.grid(row=1, column=0, sticky="nsew")

    def load_diaries(self):
        for w in self.diaries_scroll.winfo_children(): w.destroy()
        diaries = get_diaries(self.current_user_id)
        if not diaries:
            ctk.CTkLabel(self.diaries_scroll, text="Şu an hiç günlüğünüz yok.", text_color="gray").pack(pady=50)
            return
        for d in diaries:
            box = ctk.CTkFrame(self.diaries_scroll, fg_color=FRAME_COLOR, corner_radius=10, height=80)
            box.pack(fill="x", pady=10, padx=10)
            box.pack_propagate(False)
            ctk.CTkLabel(box, text=f"{d[1]} | {d[2]}", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left", padx=20)
            ctk.CTkButton(box, text="Sil", width=60, fg_color="#8B0000", hover_color="#5C0000", command=lambda did=d[0]: self.delete_diary_action(did)).pack(side="right", padx=(0, 20))
            ctk.CTkButton(box, text="Düzenle", width=60, fg_color="#444", hover_color="#555", command=lambda did=d[0], title=d[1]: self.rename_diary_action(did, title)).pack(side="right", padx=10)
            ctk.CTkButton(box, text="Analiz Et", width=80, fg_color="#006400", hover_color="#004B00", command=lambda did=d[0], dt=d[2]: self.analyze_diary_action(did, dt)).pack(side="right", padx=10)
            ctk.CTkButton(box, text="Aç ve Yaz", width=80, fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, command=lambda did=d[0], dt=d[2]: self.open_diary(did, dt)).pack(side="right", padx=10)

    def add_new_diary(self):
        dialog = ctk.CTkInputDialog(text="Günlük Başlığı (Örn. '5 Mayıs Maceraları'):", title="Yeni Günlük")
        title = dialog.get_input()
        if title:
            create_diary(self.current_user_id, title)
            self.load_diaries()

    def delete_diary_action(self, did):
        delete_diary(did)
        self.load_diaries()

    def rename_diary_action(self, did, old_title):
        dialog = ctk.CTkInputDialog(text="Yeni Başlık:", title="Günlüğü Düzenle")
        title = dialog.get_input()
        if title:
            update_diary_title(did, title)
            self.load_diaries()

    def analyze_diary_action(self, did, date_str):
        content = get_diary_content(did)
        
        top = ctk.CTkToplevel(self)
        top.title(f"{date_str} - Günlük Analizi")
        top.geometry("600x500")
        top.grid_rowconfigure(0, weight=1)
        top.grid_columnconfigure(0, weight=1)
        
        textbox = ctk.CTkTextbox(top, fg_color=FRAME_COLOR, font=ctk.CTkFont(size=14), wrap="word")
        textbox.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        textbox.insert("1.0", "DAİRY bu günlüğü detaylı analiz ediyor, lütfen bekle...")
        self.update()
        
        result = self.analyzer.analyze_specific_diary(content)
        textbox.delete("1.0", "end")
        textbox.insert("1.0", result)

    # DIARY EDITOR
    def setup_diary_editor_frame(self):
        f = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.frames["diary_editor"] = f
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)

        self.diary_top_bar = ctk.CTkFrame(f, fg_color="transparent")
        self.diary_top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkButton(self.diary_top_bar, text="< Geri", width=60, fg_color="transparent", border_width=1, border_color="white", command=self.close_diary).pack(side="left")
        self.diary_date_label = ctk.CTkLabel(self.diary_top_bar, text="Tarih: --", font=ctk.CTkFont(size=14, weight="bold"))
        self.diary_date_label.pack(side="right")

        # El yazısı fontu ve sayfa stili
        font = ctk.CTkFont(family="Comic Sans MS", size=18)
        self.diary_textbox = ctk.CTkTextbox(f, corner_radius=5, fg_color=DIARY_BG, text_color=DIARY_FG, font=font, spacing3=15)
        self.diary_textbox.grid(row=1, column=0, sticky="nsew")
        
        ctk.CTkButton(f, text="Metni Kaydet", fg_color=DAIRY_ORANGE, command=self.save_diary_content).grid(row=2, column=0, sticky="e", pady=(10,0))
        self.current_diary_id = None

    def open_diary(self, did, date_str):
        self.current_diary_id = did
        self.diary_date_label.configure(text=f"Tarih: {date_str}")
        content = get_diary_content(did)
        self.diary_textbox.delete("1.0", "end")
        self.diary_textbox.insert("1.0", content)
        self.show_frame("diary_editor")

    def save_diary_content(self):
        if self.current_diary_id:
            content = self.diary_textbox.get("1.0", "end-1c")
            update_diary_content(self.current_diary_id, content)
            self.diary_date_label.configure(text="Tarih: KAYDEDİLDİ ✔")
            self.update()

    def close_diary(self):
        self.save_diary_content()
        self.show_diaries()

