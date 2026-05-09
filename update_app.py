with open('ui/app.py', 'r', encoding='utf-8') as f:
    text = f.read()

new_text = text.replace('def rename_diary_action(self, did, old_title):\n        dialog = ctk.CTkInputDialog(text="Yeni Başlık:", title="Günlüğü Düzenle")\n        title = dialog.get_input()\n        if title:\n            update_diary_title(did, title)\n            self.load_diaries()\n\n    # DIARY EDITOR', '''def rename_diary_action(self, did, old_title):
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

    # DIARY EDITOR''')

new_text = new_text.replace('ctk.CTkButton(box, text="Aç ve Yaz", width=80, fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, command=lambda did=d[0], dt=d[2]: self.open_diary(did, dt)).pack(side="right", padx=10)', '''ctk.CTkButton(box, text="Analiz Et", width=80, fg_color="#006400", hover_color="#004B00", command=lambda did=d[0], dt=d[2]: self.analyze_diary_action(did, dt)).pack(side="right", padx=10)
            ctk.CTkButton(box, text="Aç ve Yaz", width=80, fg_color=DAIRY_ORANGE, hover_color=DAIRY_ORANGE_HOVER, command=lambda did=d[0], dt=d[2]: self.open_diary(did, dt)).pack(side="right", padx=10)''')

with open('ui/app.py', 'w', encoding='utf-8') as f:
    f.write(new_text)