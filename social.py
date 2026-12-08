from datetime import datetime
import customtkinter as ctk


class SocialPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, width=310, corner_radius=0, fg_color="#121215", **kwargs)
        self.grid_propagate(False)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.active_friend = None
        self.friends = [
            {"id": "1", "name": "AlexGamer99", "status": "Jugando: CS2", "online": True, "platform": "Steam",
             "messages": [{"sender": "AlexGamer99", "text": "¡Ey! ¿Sale partida?", "time": "10:15"}]},
            {"id": "2", "name": "Valen_GG", "status": "En línea", "online": True, "platform": "Epic",
             "messages": [{"sender": "Valen_GG", "text": "Avisa cuando entres", "time": "09:40"}]},
            {"id": "3", "name": "KratosVE", "status": "Jugando: Witcher 3", "online": True, "platform": "GOG",
             "messages": []},
            {"id": "4", "name": "Shadow_X", "status": "Desconectado", "online": False, "platform": "Steam",
             "messages": []}
        ]

        self._build_ui()
        self.render_friends()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="AMIGOS", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            header, text="+ Añadir", width=70, height=28, corner_radius=8,
            fg_color="#27272a", hover_color="#4f46e5", font=ctk.CTkFont(size=12, weight="bold"),
            command=self.add_friend
        ).grid(row=0, column=1, sticky="e")

        self.friends_scroll = ctk.CTkScrollableFrame(self, fg_color="#0e0e11", corner_radius=10)
        self.friends_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))

        chat_box = ctk.CTkFrame(self, fg_color="#18181b", corner_radius=12)
        chat_box.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 14))
        chat_box.grid_rowconfigure(1, weight=1)
        chat_box.grid_columnconfigure(0, weight=1)

        self.chat_title = ctk.CTkLabel(
            chat_box, text="Selecciona un amigo", font=ctk.CTkFont(size=13, weight="bold"), text_color="#a1a1aa"
        )
        self.chat_title.grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        self.messages_scroll = ctk.CTkScrollableFrame(chat_box, fg_color="#121215", corner_radius=8)
        self.messages_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=4)

        input_row = ctk.CTkFrame(chat_box, fg_color="transparent")
        input_row.grid(row=2, column=0, sticky="ew", padx=8, pady=8)
        input_row.grid_columnconfigure(0, weight=1)

        self.msg_entry = ctk.CTkEntry(input_row, placeholder_text="Escribe un mensaje...", height=34, fg_color="#09090b")
        self.msg_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.msg_entry.bind("<Return>", lambda e: self.send_message())

        ctk.CTkButton(
            input_row, text="Enviar", width=58, height=34, fg_color="#4f46e5",
            hover_color="#4338ca", command=self.send_message
        ).grid(row=0, column=1)

    def render_friends(self):
        for w in self.friends_scroll.winfo_children():
            w.destroy()

        for f in self.friends:
            selected = self.active_friend and self.active_friend["id"] == f["id"]
            card = ctk.CTkFrame(self.friends_scroll, fg_color="#27272a" if selected else "#141417", corner_radius=8)
            card.pack(fill="x", pady=3, padx=2)

            dot_col = "#22c55e" if f["online"] else "#71717a"
            btn = ctk.CTkButton(
                card, text=f"  {f['name']}  ({f['platform']})\n  {f['status']}",
                anchor="w", fg_color="transparent", hover_color="#1f1f23",
                text_color="#f4f4f5" if f["online"] else "#71717a",
                font=ctk.CTkFont(size=12), height=44,
                command=lambda friend=f: self.select_friend(friend)
            )
            btn.pack(fill="x", padx=6, pady=2)
            ctk.CTkLabel(card, text="●", text_color=dot_col, font=ctk.CTkFont(size=12)).place(x=8, y=4)

    def select_friend(self, friend):
        self.active_friend = friend
        self.chat_title.configure(text=f"Chat con {friend['name']}", text_color="#818cf8")
        self.render_friends()
        self.render_messages()

    def render_messages(self):
        for w in self.messages_scroll.winfo_children():
            w.destroy()

        if not self.active_friend or not self.active_friend["messages"]:
            ctk.CTkLabel(self.messages_scroll, text="Sin mensajes aún...", text_color="#71717a").pack(pady=20)
            return

        for m in self.active_friend["messages"]:
            is_me = m["sender"] == "Yo"
            bubble = ctk.CTkFrame(self.messages_scroll, fg_color="#4f46e5" if is_me else "#27272a", corner_radius=10)
            bubble.pack(anchor="e" if is_me else "w", padx=6, pady=4)
            ctk.CTkLabel(bubble, text=m["text"], wraplength=190, justify="left", font=ctk.CTkFont(size=12)).pack(padx=10, pady=(5, 1))
            ctk.CTkLabel(bubble, text=m["time"], text_color="#cbd5e1", font=ctk.CTkFont(size=9)).pack(anchor="e", padx=8, pady=(0, 3))

    def send_message(self):
        if not self.active_friend:
            return
        txt = self.msg_entry.get().strip()
        if txt:
            self.active_friend["messages"].append({"sender": "Yo", "text": txt, "time": datetime.now().strftime("%H:%M")})
            self.msg_entry.delete(0, "end")
            self.render_messages()

    def add_friend(self):
        dialog = ctk.CTkInputDialog(text="Nombre de usuario de tu amigo:", title="Añadir Amigo")
        name = dialog.get_input()
        if name and name.strip():
            self.friends.append({
                "id": str(len(self.friends) + 1), "name": name.strip(),
                "status": "En línea", "online": True, "platform": "Ultra", "messages": []
            })
            self.render_friends()
