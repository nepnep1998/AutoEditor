import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from PIL import Image
from core.video_processor import VideoProcessor

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuração da janela
        self.title("AutoEditor Pro - Editor de Vídeo")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Variáveis
        self.current_file = None
        self.video_processor = VideoProcessor()
        
        # Setup da interface
        self.setup_grid()
        self.create_sidebar()
        self.create_main_content()
        self.create_bottom_bar()
        
    def setup_grid(self):
        """Configura o sistema de grid"""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
    def create_sidebar(self):
        """Cria a barra lateral com navegação"""
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo/Título
        self.logo_label = ctk.CTkLabel(
            self.sidebar, 
            text="AutoEditor Pro",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.pack(pady=(20, 10))
        
        # Botões de navegação
        self.create_sidebar_buttons()
        
        # Área de informações do arquivo
        self.create_file_info_section()
        
    def create_sidebar_buttons(self):
        """Cria os botões da barra lateral"""
        nav_buttons = [
            ("📁 Importar Mídia", self.import_media, "primary"),
            ("✂️ Cortar", self.show_cut_section, "secondary"),
            ("🎵 Áudio", self.show_audio_section, "secondary"),
            ("🎨 Filtros", self.show_filters_section, "secondary"),
            ("📊 Ajustes", self.show_adjustments_section, "secondary"),
            ("⚡ Exportar", self.show_export_section, "success")
        ]
        
        for text, command, style in nav_buttons:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=command,
                anchor="w",
                height=40,
                font=ctk.CTkFont(size=14)
            )
            
            # Aplicar estilos diferentes
            if style == "primary":
                btn.configure(fg_color="#2B5B84", hover_color="#1E415E")
            elif style == "success":
                btn.configure(fg_color="#27AE60", hover_color="#219653")
            else:
                btn.configure(fg_color="transparent", text_color=("gray10", "gray90"))
                
            btn.pack(fill="x", padx=10, pady=5)
    
    def create_file_info_section(self):
        """Seção de informações do arquivo"""
        info_frame = ctk.CTkFrame(self.sidebar)
        info_frame.pack(fill="x", padx=10, pady=20, side="bottom")
        
        ctk.CTkLabel(info_frame, text="Informações do Arquivo", 
                    font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        
        self.file_info_text = ctk.CTkTextbox(info_frame, height=120, font=ctk.CTkFont(size=12))
        self.file_info_text.pack(fill="x", padx=5, pady=5)
        self.file_info_text.insert("1.0", "Nenhum arquivo carregado")
        self.file_info_text.configure(state="disabled")
    
    def create_main_content(self):
        """Cria a área de conteúdo principal"""
        # Frame principal
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=20, pady=20)
        
        # Preview do vídeo
        self.create_preview_section()
        
        # Timeline/Controles
        self.create_timeline_section()
        
    def create_preview_section(self):
        """Seção de preview do vídeo"""
        preview_frame = ctk.CTkFrame(self.main_content)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(preview_frame, text="Preview", 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        # Área do preview (placeholder)
        self.preview_canvas = ctk.CTkFrame(
            preview_frame, 
            width=800, 
            height=450,
            fg_color=("gray85", "gray25"),
            corner_radius=8
        )
        self.preview_canvas.pack(pady=20)
        self.preview_canvas.pack_propagate(False)
        
        # Label placeholder
        preview_label = ctk.CTkLabel(
            self.preview_canvas,
            text="Preview do Vídeo\n\nImporte um arquivo para começar",
            font=ctk.CTkFont(size=16),
            text_color=("gray40", "gray60")
        )
        preview_label.pack(expand=True)
        
    def create_timeline_section(self):
        """Seção da timeline e controles"""
        timeline_frame = ctk.CTkFrame(self.main_content, height=100)
        timeline_frame.pack(fill="x", padx=20, pady=(0, 20))
        timeline_frame.pack_propagate(False)
        
        # Controles de reprodução
        controls_frame = ctk.CTkFrame(timeline_frame, fg_color="transparent")
        controls_frame.pack(fill="x", padx=10, pady=10)
        
        # Botões de controle
        controls = [
            ("⏮️", lambda: None),
            ("⏪", lambda: None),
            ("⏸️", lambda: None),
            ("⏹️", lambda: None),
            ("⏩", lambda: None),
            ("⏭️", lambda: None)
        ]
        
        for symbol, command in controls:
            btn = ctk.CTkButton(
                controls_frame,
                text=symbol,
                width=40,
                height=40,
                command=command,
                font=ctk.CTkFont(size=16)
            )
            btn.pack(side="left", padx=5)
    
    def create_bottom_bar(self):
        """Cria a barra inferior para ações rápidas"""
        bottom_bar = ctk.CTkFrame(self, height=60, corner_radius=0)
        bottom_bar.grid(row=2, column=0, columnspan=2, sticky="ew")
        bottom_bar.grid_propagate(False)
        
        # Progresso de exportação
        self.progress_bar = ctk.CTkProgressBar(bottom_bar, height=20)
        self.progress_bar.pack(fill="x", padx=20, pady=10)
        self.progress_bar.set(0)
        
        # Label de status
        self.status_label = ctk.CTkLabel(bottom_bar, text="Pronto")
        self.status_label.pack(pady=5)
    
    def create_content_section(self, title, widgets):
        """Cria uma seção de conteúdo dinâmica"""
        self.clear_content_area()
        
        content_frame = ctk.CTkFrame(self.main_content)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(content_frame, text=title, 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        # Adicionar widgets personalizados
        widgets(content_frame)
    
    def clear_content_area(self):
        """Limpa a área de conteúdo"""
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    def import_media(self):
        """Importa arquivos de mídia"""
        file_types = [
            ("Vídeos", "*.mp4 *.avi *.mov *.mkv *.wmv"),
            ("Áudios", "*.mp3 *.wav *.ogg *.m4a"),
            ("Todos os arquivos", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(filetypes=file_types)
        
        if file_path:
            self.current_file = file_path
            self.update_file_info(file_path)
            self.show_cut_section()  # Vai direto para a edição
    
    def update_file_info(self, file_path):
        """Atualiza as informações do arquivo"""
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_path)[1].upper()
        
        info_text = f"Arquivo: {file_name}\n"
        info_text += f"Tipo: {file_ext}\n"
        info_text += f"Tamanho: {file_size:.2f} MB\n"
        info_text += f"Local: {os.path.dirname(file_path)}"
        
        self.file_info_text.configure(state="normal")
        self.file_info_text.delete("1.0", "end")
        self.file_info_text.insert("1.0", info_text)
        self.file_info_text.configure(state="disabled")
    
    def show_cut_section(self):
        """Mostra a seção de corte"""
        def create_cut_widgets(parent):
            # Frame de controles de tempo
            time_frame = ctk.CTkFrame(parent)
            time_frame.pack(fill="x", pady=20)
            
            # Entrada de tempo inicial
            ctk.CTkLabel(time_frame, text="Tempo Inicial:").grid(row=0, column=0, padx=5, pady=5)
            self.start_time_entry = ctk.CTkEntry(time_frame, placeholder_text="00:00:00")
            self.start_time_entry.grid(row=0, column=1, padx=5, pady=5)
            
            ctk.CTkLabel(time_frame, text="Tempo Final:").grid(row=0, column=2, padx=5, pady=5)
            self.end_time_entry = ctk.CTkEntry(time_frame, placeholder_text="00:01:00")
            self.end_time_entry.grid(row=0, column=3, padx=5, pady=5)
            
            # Botão de corte
            cut_btn = ctk.CTkButton(
                parent,
                text="✂️ Cortar Vídeo",
                command=self.cut_video,
                fg_color="#E74C3C",
                hover_color="#C0392B",
                height=40,
                font=ctk.CTkFont(size=14, weight="bold")
            )
            cut_btn.pack(pady=20)
        
        self.create_content_section("Cortar Vídeo", create_cut_widgets)
    
    def show_audio_section(self):
        """Mostra a seção de áudio"""
        def create_audio_widgets(parent):
            options = [
                ("Extrair Áudio", self.extract_audio),
                ("Ajustar Volume", self.adjust_volume),
                ("Adicionar Música", self.add_music)
            ]
            
            for text, command in options:
                btn = ctk.CTkButton(
                    parent,
                    text=text,
                    command=command,
                    height=40,
                    font=ctk.CTkFont(size=14)
                )
                btn.pack(pady=10, fill="x")
        
        self.create_content_section("Edição de Áudio", create_audio_widgets)
    
    def show_filters_section(self):
        """Mostra a seção de filtros"""
        def create_filter_widgets(parent):
            filters = [
                ("Preto e Branco", "bw"),
                ("Sépia", "sepia"),
                ("Contraste", "contrast"),
                ("Brilho", "brightness")
            ]
            
            for name, filter_type in filters:
                frame = ctk.CTkFrame(parent)
                frame.pack(fill="x", pady=5)
                
                ctk.CTkLabel(frame, text=name).pack(side="left", padx=10)
                ctk.CTkButton(frame, text="Aplicar", width=80).pack(side="right", padx=10)
        
        self.create_content_section("Filtros e Efeitos", create_filter_widgets)
    
    def show_adjustments_section(self):
        """Mostra a seção de ajustes"""
        def create_adjustment_widgets(parent):
            # Controle de velocidade
            speed_frame = ctk.CTkFrame(parent)
            speed_frame.pack(fill="x", pady=10)
            
            ctk.CTkLabel(speed_frame, text="Velocidade:").pack(side="left", padx=10)
            self.speed_slider = ctk.CTkSlider(speed_frame, from_=0.25, to=4.0, number_of_steps=16)
            self.speed_slider.set(1.0)
            self.speed_slider.pack(side="left", fill="x", expand=True, padx=10)
            
            self.speed_label = ctk.CTkLabel(speed_frame, text="1.0x")
            self.speed_label.pack(side="right", padx=10)
            
            self.speed_slider.configure(command=self.update_speed_label)
        
        self.create_content_section("Ajustes do Vídeo", create_adjustment_widgets)
    
    def show_export_section(self):
        """Mostra a seção de exportação"""
        def create_export_widgets(parent):
            # Configurações de exportação
            format_frame = ctk.CTkFrame(parent)
            format_frame.pack(fill="x", pady=10)
            
            ctk.CTkLabel(format_frame, text="Formato:").pack(side="left", padx=10)
            self.format_var = ctk.StringVar(value="mp4")
            formats = [("MP4", "mp4"), ("AVI", "avi"), ("MOV", "mov")]
            
            for text, value in formats:
                rb = ctk.CTkRadioButton(format_frame, text=text, variable=self.format_var, value=value)
                rb.pack(side="left", padx=10)
            
            # Qualidade
            quality_frame = ctk.CTkFrame(parent)
            quality_frame.pack(fill="x", pady=10)
            
            ctk.CTkLabel(quality_frame, text="Qualidade:").pack(side="left", padx=10)
            self.quality_slider = ctk.CTkSlider(quality_frame, from_=1, to=10)
            self.quality_slider.set(8)
            self.quality_slider.pack(side="left", fill="x", expand=True, padx=10)
            
            # Botão exportar
            export_btn = ctk.CTkButton(
                parent,
                text="🚀 Exportar Vídeo",
                command=self.export_video,
                fg_color="#27AE60",
                hover_color="#219653",
                height=50,
                font=ctk.CTkFont(size=16, weight="bold")
            )
            export_btn.pack(pady=20)
        
        self.create_content_section("Exportar Vídeo", create_export_widgets)
    
    def update_speed_label(self, value):
        """Atualiza o label da velocidade"""
        self.speed_label.configure(text=f"{float(value):.2f}x")
    
    def cut_video(self):
        """Executa o corte do vídeo"""
        if not self.current_file:
            messagebox.showwarning("Aviso", "Por favor, importe um vídeo primeiro!")
            return
        
        try:
            start_time = self.parse_time(self.start_time_entry.get())
            end_time = self.parse_time(self.end_time_entry.get())
            
            output_file = filedialog.asksaveasfilename(
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.status_label.configure(text="Cortando vídeo...")
                self.progress_bar.set(0.5)
                
                self.video_processor.cut_video(
                    self.current_file, 
                    output_file, 
                    start_time, 
                    end_time
                )
                
                self.progress_bar.set(1.0)
                self.status_label.configure(text="Corte concluído!")
                messagebox.showinfo("Sucesso", "Vídeo cortado com sucesso!")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cortar vídeo: {str(e)}")
        finally:
            self.progress_bar.set(0)
            self.status_label.configure(text="Pronto")
    
    def parse_time(self, time_str):
        """Converte string de tempo para segundos"""
        try:
            if ":" in time_str:
                parts = time_str.split(":")
                if len(parts) == 3:  # HH:MM:SS
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                elif len(parts) == 2:  # MM:SS
                    return int(parts[0]) * 60 + float(parts[1])
            return float(time_str)
        except:
            return 0.0
    
    def extract_audio(self):
        """Extrai áudio do vídeo"""
        messagebox.showinfo("Info", "Funcionalidade em desenvolvimento!")
    
    def adjust_volume(self):
        """Ajusta volume do áudio"""
        messagebox.showinfo("Info", "Funcionalidade em desenvolvimento!")
    
    def add_music(self):
        """Adiciona música de fundo"""
        messagebox.showinfo("Info", "Funcionalidade em desenvolvimento!")
    
    def export_video(self):
        """Exporta o vídeo final"""
        messagebox.showinfo("Info", "Funcionalidade em desenvolvimento!")
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")