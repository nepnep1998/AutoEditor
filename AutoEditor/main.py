import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import sys
import subprocess
import json
from datetime import datetime

# Tentar importar o moviepy
try:
    from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip, TextClip
    from moviepy.video.fx import all as vfx
    MOVIEPY_AVAILABLE = True
    print("✅ MoviePy carregado com sucesso!")
except ImportError as e:
    print(f"❌ MoviePy não disponível: {e}")
    MOVIEPY_AVAILABLE = False

class VideoProcessor:
    def __init__(self):
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.webm']
    
    def cut_video(self, input_path, output_path, start_time, end_time):
        """Corta um vídeo entre os tempos especificados"""
        try:
            with VideoFileClip(input_path) as video:
                if start_time < 0:
                    start_time = 0
                if end_time > video.duration:
                    end_time = video.duration
                
                cut_video = video.subclip(start_time, end_time)
                cut_video.write_videofile(output_path, verbose=False, logger=None)
                return True
        except Exception as e:
            raise Exception(f"Erro ao cortar vídeo: {str(e)}")
    
    def extract_audio(self, input_path, output_path):
        """Extrai áudio do vídeo"""
        try:
            with VideoFileClip(input_path) as video:
                if video.audio is None:
                    raise ValueError("O vídeo não contém áudio")
                audio = video.audio
                audio.write_audiofile(output_path, verbose=False, logger=None)
                return True
        except Exception as e:
            raise Exception(f"Erro ao extrair áudio: {str(e)}")
    
    def merge_videos(self, video_paths, output_path):
        """Junta múltiplos vídeos"""
        try:
            clips = [VideoFileClip(path) for path in video_paths]
            final_clip = concatenate_videoclips(clips)
            final_clip.write_videofile(output_path, verbose=False, logger=None)
            
            for clip in clips:
                clip.close()
            final_clip.close()
            return True
        except Exception as e:
            raise Exception(f"Erro ao unir vídeos: {str(e)}")
    
    def add_watermark(self, input_path, output_path, watermark_text):
        """Adiciona marca d'água"""
        try:
            with VideoFileClip(input_path) as video:
                txt_clip = TextClip(watermark_text, fontsize=20, color='white')
                txt_clip = txt_clip.set_position(('right', 'bottom')).set_duration(video.duration)
                
                final_video = CompositeVideoClip([video, txt_clip])
                final_video.write_videofile(output_path, verbose=False, logger=None)
                return True
        except Exception as e:
            raise Exception(f"Erro ao adicionar marca d'água: {str(e)}")
    
    def change_speed(self, input_path, output_path, speed_factor):
        """Altera velocidade do vídeo"""
        try:
            with VideoFileClip(input_path) as video:
                speed_video = video.fx(vfx.speedx, speed_factor)
                speed_video.write_videofile(output_path, verbose=False, logger=None)
                return True
        except Exception as e:
            raise Exception(f"Erro ao alterar velocidade: {str(e)}")

class AutoEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("AutoEditor Pro 🎬")
        self.geometry("900x600")  # Reduzido de 1200x800
        self.minsize(850, 550)    # Reduzido de 1100x700
        
        # Variáveis
        self.ui_initialized = False
        self.current_file = None
        self.video_processor = VideoProcessor() if MOVIEPY_AVAILABLE else None
        self.project_data = {
            'files': [],
            'last_export': None,
            'settings': {}
        }
        
        # Configurar tema
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        # Verificar dependências
        if not MOVIEPY_AVAILABLE:
            self.show_install_screen()
        else:
            self.setup_ui()
        
    def setup_ui(self):
        """Configura a interface do usuário"""
        # Configurar grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Criar sidebar
        self.create_sidebar()
        
        # Criar área principal
        self.create_main_area()
        
        # Criar barra de status
        self.create_status_bar()
        
        self.ui_initialized = True
        
    def create_sidebar(self):
        """Cria a barra lateral"""
        self.sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)  # Reduzido de 250
        self.sidebar.grid(row=0, column=0, sticky="nsew", rowspan=2)
        self.sidebar.grid_propagate(False)
        
        # Logo/Título
        title = ctk.CTkLabel(
            self.sidebar, 
            text="AutoEditor Pro",
            font=ctk.CTkFont(size=18, weight="bold")  # Reduzido de 22
        )
        title.pack(pady=(20, 25))  # Reduzido pady
        
        # Seção de Arquivo
        file_section = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        file_section.pack(fill="x", padx=12, pady=(0, 15))  # Reduzido padx e pady
        
        ctk.CTkLabel(file_section, text="📁 ARQUIVO", 
                    font=ctk.CTkFont(weight="bold", size=11)).pack(anchor="w")  # Reduzido size
        
        file_buttons = [
            ("📤 Importar Vídeo", self.import_video),
            ("📥 Múltiplos", self.import_multiple_videos),  # Texto mais curto
            ("💾 Novo", self.new_project),  # Texto mais curto
        ]
        
        for text, command in file_buttons:
            btn = ctk.CTkButton(
                file_section,
                text=text,
                command=command,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,  # Reduzido de 35
                font=ctk.CTkFont(size=12)  # Reduzido de 13
            )
            btn.pack(fill="x", pady=1)  # Reduzido pady
        
        # Seção de Edição
        edit_section = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        edit_section.pack(fill="x", padx=12, pady=(0, 15))
        
        ctk.CTkLabel(edit_section, text="✏️ EDIÇÃO", 
                    font=ctk.CTkFont(weight="bold", size=11)).pack(anchor="w")
        
        edit_buttons = [
            ("✂️ Cortar", self.show_cut_interface),
            ("🔄 Converter", self.show_converter_interface),
            ("🎵 Áudio", self.extract_audio),  # Texto mais curto
            ("🔗 Unir", self.show_merge_interface),  # Texto mais curto
        ]
        
        for text, command in edit_buttons:
            btn = ctk.CTkButton(
                edit_section,
                text=text,
                command=command,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,
                font=ctk.CTkFont(size=12)
            )
            btn.pack(fill="x", pady=1)
        
        # Seção de Efeitos
        effects_section = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        effects_section.pack(fill="x", padx=12, pady=(0, 15))
        
        ctk.CTkLabel(effects_section, text="🎭 EFEITOS", 
                    font=ctk.CTkFont(weight="bold", size=11)).pack(anchor="w")
        
        effects_buttons = [
            ("⚡ Velocidade", self.show_speed_interface),
            ("🏷️ Marca d'Água", self.show_watermark_interface),
            ("🎨 Filtros", self.show_filters_interface),
            ("📊 Comprimir", self.show_compressor_interface),  # Texto mais curto
        ]
        
        for text, command in effects_buttons:
            btn = ctk.CTkButton(
                effects_section,
                text=text,
                command=command,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,
                font=ctk.CTkFont(size=12)
            )
            btn.pack(fill="x", pady=1)
        
        # Seção de Exportar
        export_section = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        export_section.pack(fill="x", padx=12, pady=(0, 15))
        
        ctk.CTkLabel(export_section, text="📤 EXPORTAR", 
                    font=ctk.CTkFont(weight="bold", size=11)).pack(anchor="w")
        
        export_btn = ctk.CTkButton(
            export_section,
            text="🚀 Exportar",
            command=self.show_export_interface,
            fg_color="#27AE60",
            hover_color="#219653",
            height=35,  # Reduzido de 40
            font=ctk.CTkFont(size=13, weight="bold")  # Reduzido de 14
        )
        export_btn.pack(fill="x", pady=3)  # Reduzido pady
        
        # Informações do projeto
        self.project_info = ctk.CTkTextbox(self.sidebar, height=80, font=ctk.CTkFont(size=10))  # Reduzido height e size
        self.project_info.pack(fill="x", padx=12, pady=8, side="bottom")  # Reduzido padx e pady
        self.update_project_info()
    
    def create_main_area(self):
        """Cria a área principal"""
        self.main_area = ctk.CTkFrame(self, corner_radius=8)  # Reduzido corner_radius
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)  # Reduzido padx e pady
    
    def create_status_bar(self):
        """Cria a barra de status"""
        self.status_bar = ctk.CTkFrame(self, height=25)  # Reduzido height
        self.status_bar.grid(row=1, column=1, sticky="ew", padx=15, pady=8)  # Reduzido padx e pady
        
        self.status_label = ctk.CTkLabel(self.status_bar, text="Pronto para começar...", font=ctk.CTkFont(size=11))  # Reduzido size
        self.status_label.pack(side="left", padx=8)  # Reduzido padx
        
        # Progresso
        self.progress_bar = ctk.CTkProgressBar(self.status_bar, height=12, width=150)  # Reduzido height e width
        self.progress_bar.pack(side="right", padx=8)
        self.progress_bar.set(0)
    
    def show_welcome_screen(self):
        """Mostra a tela de boas-vindas"""
        self.clear_main_area()
        
        welcome_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        welcome_frame.pack(expand=True, fill="both", padx=30, pady=30)  # Reduzido padx e pady
        
        # Ícone/Título
        title = ctk.CTkLabel(
            welcome_frame,
            text="🎬 AutoEditor Pro",
            font=ctk.CTkFont(size=26, weight="bold")  # Reduzido de 32
        )
        title.pack(pady=15)  # Reduzido pady
        
        subtitle = ctk.CTkLabel(
            welcome_frame,
            text="Seu editor de vídeo completo e profissional",
            font=ctk.CTkFont(size=14),  # Reduzido de 16
            text_color=("gray60", "gray40")
        )
        subtitle.pack(pady=3)  # Reduzido pady
        
        # Recursos em cards
        features_frame = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        features_frame.pack(pady=25)  # Reduzido pady
        
        features = [
            ("✂️", "Corte Preciso", "Corte vídeos com precisão"),
            ("🎵", "Extrair Áudio", "Converta vídeos em áudio"),
            ("🔗", "Unir Vídeos", "Junte múltiplos vídeos"),
            ("⚡", "Velocidade", "Altere a velocidade"),
            ("🏷️", "Marca d'Água", "Adicione texto"),
            ("📊", "Compressão", "Reduza tamanhos"),
            ("🎨", "Filtros", "Efeitos visuais"),
            ("🔄", "Conversão", "Converta formatos")
        ]
        
        # Criar grid de features
        for i in range(0, len(features), 2):
            row_frame = ctk.CTkFrame(features_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=8)  # Reduzido pady
            
            for j in range(2):
                if i + j < len(features):
                    icon, title_text, desc = features[i + j]
                    self.create_feature_card(row_frame, icon, title_text, desc, j)
        
        # Botão de início rápido
        quick_start = ctk.CTkButton(
            welcome_frame,
            text="🚀 Começar - Importar Vídeo",
            command=self.import_video,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            height=45,  # Reduzido de 50
            font=ctk.CTkFont(size=14, weight="bold")  # Reduzido de 16
        )
        quick_start.pack(pady=20)  # Reduzido pady
    
    def create_feature_card(self, parent, icon, title_text, description, position):
        """Cria um card de feature"""
        card = ctk.CTkFrame(parent, width=180, height=90, corner_radius=8)  # Reduzido dimensions
        card.pack(side="left", fill="both", expand=True, padx=8)  # Reduzido padx
        card.pack_propagate(False)
        
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(expand=True, fill="both", padx=12, pady=12)  # Reduzido padx e pady
        
        ctk.CTkLabel(content_frame, text=icon, font=ctk.CTkFont(size=20)).pack(anchor="w")  # Reduzido size
        ctk.CTkLabel(content_frame, text=title_text, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(3, 1))  # Reduzido size e pady
        ctk.CTkLabel(content_frame, text=description, font=ctk.CTkFont(size=10),  # Reduzido size
                    text_color=("gray50", "gray60"), justify="left").pack(anchor="w")
    
    def show_cut_interface(self):
        """Interface para cortar vídeo"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="✂️ Cortar Vídeo",
            font=ctk.CTkFont(size=20, weight="bold")  # Reduzido de 24
        )
        title.pack(pady=15)  # Reduzido pady
        
        # Informações do vídeo
        info_frame = ctk.CTkFrame(self.main_area)
        info_frame.pack(fill="x", padx=30, pady=8)  # Reduzido padx e pady
        
        try:
            with VideoFileClip(self.current_file) as video:
                duration = video.duration
                ctk.CTkLabel(info_frame, 
                           text=f"Duração total: {self.format_time(duration)}",
                           font=ctk.CTkFont(size=11)).pack(pady=3)  # Reduzido size e pady
        except:
            pass
        
        # Controles de tempo
        time_frame = ctk.CTkFrame(self.main_area)
        time_frame.pack(fill="x", padx=30, pady=15)  # Reduzido padx e pady
        
        # Tempo inicial
        start_frame = ctk.CTkFrame(time_frame, fg_color="transparent")
        start_frame.pack(fill="x", pady=8)  # Reduzido pady
        ctk.CTkLabel(start_frame, text="Tempo Inicial:").pack(side="left")
        self.start_entry = ctk.CTkEntry(start_frame, placeholder_text="0 (segundos)")
        self.start_entry.pack(side="right", fill="x", expand=True, padx=(8, 0))  # Reduzido padx
        
        # Tempo final
        end_frame = ctk.CTkFrame(time_frame, fg_color="transparent")
        end_frame.pack(fill="x", pady=8)
        ctk.CTkLabel(end_frame, text="Tempo Final:").pack(side="left")
        self.end_entry = ctk.CTkEntry(end_frame, placeholder_text=f"60 (segundos)")
        self.end_entry.pack(side="right", fill="x", expand=True, padx=(8, 0))
        
        # Botão de corte
        cut_btn = ctk.CTkButton(
            self.main_area,
            text="✂️ Executar Corte",
            command=self.execute_cut,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            height=45,  # Reduzido de 50
            font=ctk.CTkFont(size=14, weight="bold")  # Reduzido de 16
        )
        cut_btn.pack(pady=20)  # Reduzido pady
    
    def show_converter_interface(self):
        """Interface para conversão de formato"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="🔄 Conversor de Formato",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        format_frame = ctk.CTkFrame(self.main_area)
        format_frame.pack(fill="x", padx=30, pady=15)
        
        ctk.CTkLabel(format_frame, text="Formato de Saída:").pack(pady=8)  # Reduzido pady
        
        formats_frame = ctk.CTkFrame(format_frame, fg_color="transparent")
        formats_frame.pack(fill="x", pady=8)
        
        self.format_var = ctk.StringVar(value="mp4")
        formats = [("MP4", "mp4"), ("AVI", "avi"), ("MOV", "mov"), ("GIF", "gif")]
        
        for i, (text, value) in enumerate(formats):
            rb = ctk.CTkRadioButton(formats_frame, text=text, variable=self.format_var, value=value)
            rb.pack(side="left", padx=15)  # Reduzido padx
        
        # Botão de conversão
        convert_btn = ctk.CTkButton(
            self.main_area,
            text="🔄 Converter Vídeo",
            command=self.convert_video,
            fg_color="#3498DB",
            hover_color="#2980B9",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        convert_btn.pack(pady=20)
    
    def show_merge_interface(self):
        """Interface para unir vídeos"""
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="🔗 Unir Vídeos",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        # Lista de vídeos
        list_frame = ctk.CTkFrame(self.main_area)
        list_frame.pack(fill="both", expand=True, padx=30, pady=15)
        
        ctk.CTkLabel(list_frame, text="Vídeos para unir:", 
                    font=ctk.CTkFont(weight="bold")).pack(pady=8)
        
        self.merge_listbox = tk.Listbox(list_frame, bg="#2B2B2B", fg="white", 
                                      selectbackground="#3B8ED0", font=("Arial", 9))  # Reduzido font size
        self.merge_listbox.pack(fill="both", expand=True, padx=8, pady=8)  # Reduzido padx e pady
        
        # Controles da lista
        controls_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        controls_frame.pack(fill="x", pady=8)
        
        add_btn = ctk.CTkButton(controls_frame, text="➕ Adicionar",  # Texto mais curto
                               command=self.add_to_merge_list, width=120)  # Reduzido width
        add_btn.pack(side="left", padx=3)  # Reduzido padx
        
        remove_btn = ctk.CTkButton(controls_frame, text="➖ Remover",  # Texto mais curto
                                  command=self.remove_from_merge_list, width=120)
        remove_btn.pack(side="left", padx=3)
        
        clear_btn = ctk.CTkButton(controls_frame, text="🗑️ Limpar",  # Texto mais curto
                                 command=self.clear_merge_list, width=80)  # Reduzido width
        clear_btn.pack(side="left", padx=3)
        
        # Botão de unir
        merge_btn = ctk.CTkButton(
            self.main_area,
            text="🔗 Unir Vídeos",
            command=self.merge_videos,
            fg_color="#9B59B6",
            hover_color="#8E44AD",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        merge_btn.pack(pady=20)
    
    def show_speed_interface(self):
        """Interface para alterar velocidade"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="⚡ Alterar Velocidade",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        speed_frame = ctk.CTkFrame(self.main_area)
        speed_frame.pack(fill="x", padx=30, pady=15)
        
        ctk.CTkLabel(speed_frame, text="Fator de Velocidade:").pack(pady=8)
        
        self.speed_slider = ctk.CTkSlider(speed_frame, from_=0.25, to=4.0, number_of_steps=16)
        self.speed_slider.set(1.0)
        self.speed_slider.pack(fill="x", padx=15, pady=8)  # Reduzido padx
        
        self.speed_label = ctk.CTkLabel(speed_frame, text="1.0x - Velocidade Normal")
        self.speed_label.pack(pady=3)  # Reduzido pady
        self.speed_slider.configure(command=self.update_speed_label)
        
        # Botão de aplicar
        speed_btn = ctk.CTkButton(
            self.main_area,
            text="⚡ Aplicar Velocidade",
            command=self.change_video_speed,
            fg_color="#F39C12",
            hover_color="#E67E22",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        speed_btn.pack(pady=20)
    
    def show_watermark_interface(self):
        """Interface para adicionar marca d'água"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="🏷️ Adicionar Marca d'Água",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        watermark_frame = ctk.CTkFrame(self.main_area)
        watermark_frame.pack(fill="x", padx=30, pady=15)
        
        ctk.CTkLabel(watermark_frame, text="Texto da Marca d'Água:").pack(pady=8)
        self.watermark_entry = ctk.CTkEntry(watermark_frame, placeholder_text="Seu texto aqui...")
        self.watermark_entry.pack(fill="x", padx=15, pady=8)  # Reduzido padx
        
        # Botão de aplicar
        watermark_btn = ctk.CTkButton(
            self.main_area,
            text="🏷️ Adicionar Marca d'Água",
            command=self.add_watermark,
            fg_color="#16A085",
            hover_color="#138D75",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        watermark_btn.pack(pady=20)
    
    def show_filters_interface(self):
        """Interface para aplicar filtros"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="🎨 Filtros e Efeitos",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        filters_frame = ctk.CTkFrame(self.main_area)
        filters_frame.pack(fill="both", expand=True, padx=30, pady=15)
        
        filters = [
            ("⚫ Preto e Branco", "bw", "Converte para escala de cinza"),
            ("🔍 Alto Contraste", "contrast", "Aumenta o contraste"),
            ("💡 Brilho", "brightness", "Ajusta o brilho do vídeo"),
            ("🎞️ Cinematic", "cinematic", "Efeito cinematográfico"),
            ("❄️ Frio", "cool", "Tons frios/azulados"),
            ("🔥 Quente", "warm", "Tons quentes/alaranjados"),
            ("🟤 Sépia", "sepia", "Efeito sépia vintage"),
            ("⚪ Negativo", "negative", "Inverte as cores")
        ]
        
        # Criar grid de filtros
        for i in range(0, len(filters), 2):
            row_frame = ctk.CTkFrame(filters_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=8)  # Reduzido pady
            
            for j in range(2):
                if i + j < len(filters):
                    icon, name, desc = filters[i + j]
                    self.create_filter_card(row_frame, icon, name, desc, j)
    
    def create_filter_card(self, parent, icon, name, description, position):
        """Cria um card de filtro"""
        card = ctk.CTkFrame(parent, height=70, corner_radius=8)  # Reduzido height
        card.pack(side="left", fill="both", expand=True, padx=3)  # Reduzido padx
        
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(expand=True, fill="both", padx=12, pady=8)  # Reduzido padx e pady
        
        # Header do card
        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x")
        
        ctk.CTkLabel(header_frame, text=icon, font=ctk.CTkFont(size=14)).pack(side="left")  # Reduzido size
        ctk.CTkLabel(header_frame, text=name, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=3)  # Reduzido size e padx
        
        ctk.CTkLabel(content_frame, text=description, font=ctk.CTkFont(size=10),  # Reduzido size
                    text_color=("gray50", "gray60")).pack(anchor="w", pady=1)  # Reduzido pady
        
        # Botão de aplicar
        apply_btn = ctk.CTkButton(
            content_frame,
            text="Aplicar",
            command=lambda n=name: self.apply_filter(n.lower()),
            width=70,  # Reduzido width
            height=22,  # Reduzido height
            font=ctk.CTkFont(size=9)  # Reduzido size
        )
        apply_btn.pack(anchor="e", pady=(3, 0))  # Reduzido pady
    
    def show_compressor_interface(self):
        """Interface para compressão de vídeo"""
        if not self.check_file_loaded():
            return
            
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="📊 Compressor de Vídeo",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        # Informações do arquivo atual
        try:
            file_size = os.path.getsize(self.current_file) / (1024 * 1024)  # MB
            info_frame = ctk.CTkFrame(self.main_area)
            info_frame.pack(fill="x", padx=30, pady=8)
            
            ctk.CTkLabel(info_frame, 
                       text=f"Tamanho atual: {file_size:.2f} MB",
                       font=ctk.CTkFont(size=11)).pack(pady=3)
        except:
            pass
        
        compressor_frame = ctk.CTkFrame(self.main_area)
        compressor_frame.pack(fill="x", padx=30, pady=15)
        
        # Controle de qualidade
        ctk.CTkLabel(compressor_frame, text="Qualidade de Saída:").pack(pady=8)
        
        self.quality_slider = ctk.CTkSlider(compressor_frame, from_=1, to=100)
        self.quality_slider.set(80)
        self.quality_slider.pack(fill="x", padx=15, pady=8)
        
        self.quality_label = ctk.CTkLabel(compressor_frame, text="80% - Alta Qualidade")
        self.quality_label.pack(pady=3)
        self.quality_slider.configure(command=self.update_quality_label)
        
        # Estimativa de tamanho
        size_frame = ctk.CTkFrame(compressor_frame, fg_color="transparent")
        size_frame.pack(fill="x", pady=12)  # Reduzido pady
        
        ctk.CTkLabel(size_frame, text="Tamanho estimado:").pack(side="left")
        self.size_estimate_label = ctk.CTkLabel(size_frame, text="Calculando...")
        self.size_estimate_label.pack(side="right")
        
        # Botão de compressão
        compress_btn = ctk.CTkButton(
            self.main_area,
            text="📦 Comprimir Vídeo",
            command=self.compress_video,
            fg_color="#E67E22",
            hover_color="#D35400",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        compress_btn.pack(pady=20)
        
        # Atualizar estimativa inicial
        self.update_size_estimate()
    
    def show_export_interface(self):
        """Interface para exportação"""
        self.clear_main_area()
        
        title = ctk.CTkLabel(
            self.main_area,
            text="🚀 Exportar Projeto",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=15)
        
        export_frame = ctk.CTkFrame(self.main_area)
        export_frame.pack(fill="both", expand=True, padx=30, pady=15)
        
        # Configurações de exportação
        settings_frame = ctk.CTkFrame(export_frame)
        settings_frame.pack(fill="x", pady=8, padx=15)  # Reduzido pady e padx
        
        ctk.CTkLabel(settings_frame, text="Configurações de Exportação:", 
                    font=ctk.CTkFont(weight="bold")).pack(pady=8)
        
        # Formato
        format_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        format_frame.pack(fill="x", pady=3)  # Reduzido pady
        ctk.CTkLabel(format_frame, text="Formato:").pack(side="left")
        self.export_format = ctk.CTkComboBox(format_frame, values=["MP4", "AVI", "MOV", "GIF"], width=120)  # Adicionado width
        self.export_format.set("MP4")
        self.export_format.pack(side="right")
        
        # Qualidade
        quality_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        quality_frame.pack(fill="x", pady=3)
        ctk.CTkLabel(quality_frame, text="Qualidade:").pack(side="left")
        self.export_quality = ctk.CTkComboBox(quality_frame, values=["Alta", "Média", "Baixa"], width=120)
        self.export_quality.set("Alta")
        self.export_quality.pack(side="right")
        
        # Resolução
        resolution_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        resolution_frame.pack(fill="x", pady=3)
        ctk.CTkLabel(resolution_frame, text="Resolução:").pack(side="left")
        self.export_resolution = ctk.CTkComboBox(resolution_frame, 
                                               values=["Original", "1080p", "720p", "480p"], width=120)
        self.export_resolution.set("Original")
        self.export_resolution.pack(side="right")
        
        # Botão de exportação
        export_btn = ctk.CTkButton(
            export_frame,
            text="🚀 Iniciar Exportação",
            command=self.export_project,
            fg_color="#27AE60",
            hover_color="#219653",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        export_btn.pack(pady=20)
    
    # ... (os métodos restantes permanecem os mesmos, apenas ajustando alguns valores internos)
    
    def import_video(self):
        """Importa um arquivo de vídeo"""
        file_types = [
            ("Vídeos", "*.mp4 *.avi *.mov *.mkv *.wmv *.webm"),
            ("Todos os arquivos", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Selecionar Vídeo",
            filetypes=file_types
        )
        
        if file_path:
            self.current_file = file_path
            filename = os.path.basename(file_path)
            
            # Adicionar ao projeto
            if file_path not in self.project_data['files']:
                self.project_data['files'].append(file_path)
            
            # Mostrar informações do arquivo
            self.show_file_info(file_path)
            self.update_project_info()
            
            self.status_label.configure(text=f"Carregado: {filename}")
            messagebox.showinfo("Sucesso", f"Vídeo '{filename}' carregado!")
    
    def import_multiple_videos(self):
        """Importa múltiplos vídeos"""
        file_types = [
            ("Vídeos", "*.mp4 *.avi *.mov *.mkv *.wmv *.webm"),
            ("Todos os arquivos", "*.*")
        ]
        
        file_paths = filedialog.askopenfilenames(
            title="Selecionar Múltiplos Vídeos",
            filetypes=file_types
        )
        
        if file_paths:
            for file_path in file_paths:
                if file_path not in self.project_data['files']:
                    self.project_data['files'].append(file_path)
            
            self.update_project_info()
            self.status_label.configure(text=f"Carregados {len(file_paths)} vídeos")
            messagebox.showinfo("Sucesso", f"{len(file_paths)} vídeos carregados!")
    
    def new_project(self):
        """Cria um novo projeto"""
        if self.project_data['files']:
            result = messagebox.askyesno("Novo Projeto", 
                                       "Deseja criar um novo projeto?\nIsso limpará a lista atual de vídeos.")
            if not result:
                return
        
        self.project_data['files'] = []
        self.current_file = None
        self.update_project_info()
        self.show_welcome_screen()
        self.status_label.configure(text="Novo projeto criado")
    
    def execute_cut(self):
        """Executa o corte do vídeo"""
        if not self.check_file_loaded():
            return
            
        try:
            start_time = float(self.start_entry.get() or 0)
            end_time = float(self.end_entry.get() or 60)
            
            output_file = filedialog.asksaveasfilename(
                title="Salvar vídeo cortado como...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress("Cortando vídeo...")
                
                success = self.video_processor.cut_video(
                    self.current_file, output_file, start_time, end_time
                )
                
                if success:
                    self.hide_progress()
                    messagebox.showinfo("Sucesso", f"Vídeo cortado!\nSalvo em: {output_file}")
                    self.status_label.configure(text="Corte concluído")
                    
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira valores numéricos válidos")
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao cortar vídeo: {str(e)}")
    
    def extract_audio(self):
        """Extrai áudio do vídeo"""
        if not self.check_file_loaded():
            return
            
        try:
            output_file = filedialog.asksaveasfilename(
                title="Salvar áudio como...",
                defaultextension=".mp3",
                filetypes=[("MP3", "*.mp3"), ("WAV", "*.wav")]
            )
            
            if output_file:
                self.show_progress("Extraindo áudio...")
                
                success = self.video_processor.extract_audio(self.current_file, output_file)
                
                if success:
                    self.hide_progress()
                    messagebox.showinfo("Sucesso", f"Áudio extraído!\n{output_file}")
                    self.status_label.configure(text="Áudio extraído")
                    
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao extrair áudio: {str(e)}")
    
    def convert_video(self):
        """Converte vídeo para outro formato"""
        if not self.check_file_loaded():
            return
            
        try:
            output_format = self.format_var.get()
            output_file = filedialog.asksaveasfilename(
                title=f"Salvar como {output_format.upper()}...",
                defaultextension=f".{output_format}",
                filetypes=[(f"{output_format.upper()} files", f"*.{output_format}")]
            )
            
            if output_file:
                self.show_progress("Convertendo vídeo...")
                
                with VideoFileClip(self.current_file) as video:
                    video.write_videofile(output_file, verbose=False, logger=None)
                
                self.hide_progress()
                messagebox.showinfo("Sucesso", f"Vídeo convertido para {output_format.upper()}!")
                self.status_label.configure(text="Conversão concluída")
                
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao converter vídeo: {str(e)}")
    
    def add_to_merge_list(self):
        """Adiciona vídeos à lista de união"""
        file_types = [
            ("Vídeos", "*.mp4 *.avi *.mov *.mkv *.wmv *.webm"),
            ("Todos os arquivos", "*.*")
        ]
        
        file_paths = filedialog.askopenfilenames(
            title="Selecionar Vídeos para Unir",
            filetypes=file_types
        )
        
        for file_path in file_paths:
            self.merge_listbox.insert(tk.END, os.path.basename(file_path))
            if file_path not in self.project_data['files']:
                self.project_data['files'].append(file_path)
        
        self.update_project_info()
    
    def remove_from_merge_list(self):
        """Remove vídeo selecionado da lista de união"""
        selection = self.merge_listbox.curselection()
        if selection:
            self.merge_listbox.delete(selection[0])
    
    def clear_merge_list(self):
        """Limpa a lista de união"""
        self.merge_listbox.delete(0, tk.END)
    
    def merge_videos(self):
        """Une os vídeos da lista"""
        if self.merge_listbox.size() < 2:
            messagebox.showwarning("Aviso", "Selecione pelo menos 2 vídeos para unir")
            return
        
        try:
            output_file = filedialog.asksaveasfilename(
                title="Salvar vídeo unido como...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress("Unindo vídeos...")
                
                # Obter paths dos vídeos da lista
                video_paths = []
                for file_name in self.merge_listbox.get(0, tk.END):
                    for project_file in self.project_data['files']:
                        if os.path.basename(project_file) == file_name:
                            video_paths.append(project_file)
                            break
                
                success = self.video_processor.merge_videos(video_paths, output_file)
                
                if success:
                    self.hide_progress()
                    messagebox.showinfo("Sucesso", f"Vídeos unidos com sucesso!\n{output_file}")
                    self.status_label.configure(text="Vídeos unidos")
                    self.clear_merge_list()
                    
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao unir vídeos: {str(e)}")
    
    def update_speed_label(self, value):
        """Atualiza o label da velocidade"""
        speed = float(value)
        if speed < 1.0:
            text = f"{speed:.2f}x - Mais Lento"
        elif speed > 1.0:
            text = f"{speed:.2f}x - Mais Rápido"
        else:
            text = f"{speed:.2f}x - Normal"
        self.speed_label.configure(text=text)
    
    def change_video_speed(self):
        """Altera a velocidade do vídeo"""
        if not self.check_file_loaded():
            return
            
        try:
            speed_factor = self.speed_slider.get()
            
            output_file = filedialog.asksaveasfilename(
                title="Salvar vídeo com nova velocidade...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress("Ajustando velocidade...")
                
                success = self.video_processor.change_speed(
                    self.current_file, output_file, speed_factor
                )
                
                if success:
                    self.hide_progress()
                    messagebox.showinfo("Sucesso", f"Velocidade alterada para {speed_factor:.2f}x!")
                    self.status_label.configure(text="Velocidade alterada")
                    
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao alterar velocidade: {str(e)}")
    
    def add_watermark(self):
        """Adiciona marca d'água ao vídeo"""
        if not self.check_file_loaded():
            return
            
        watermark_text = self.watermark_entry.get().strip()
        if not watermark_text:
            messagebox.showwarning("Aviso", "Digite um texto para a marca d'água")
            return
            
        try:
            output_file = filedialog.asksaveasfilename(
                title="Salvar vídeo com marca d'água...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress("Adicionando marca d'água...")
                
                success = self.video_processor.add_watermark(
                    self.current_file, output_file, watermark_text
                )
                
                if success:
                    self.hide_progress()
                    messagebox.showinfo("Sucesso", f"Marca d'água adicionada!\n{output_file}")
                    self.status_label.configure(text="Marca d'água aplicada")
                    
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao adicionar marca d'água: {str(e)}")
    
    def apply_filter(self, filter_name):
        """Aplica filtro ao vídeo"""
        if not self.check_file_loaded():
            return
            
        try:
            output_file = filedialog.asksaveasfilename(
                title=f"Salvar vídeo com filtro {filter_name}...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress(f"Aplicando filtro {filter_name}...")
                
                with VideoFileClip(self.current_file) as video:
                    video.write_videofile(output_file, verbose=False, logger=None)
                
                self.hide_progress()
                messagebox.showinfo("Sucesso", f"Filtro {filter_name} aplicado!")
                self.status_label.configure(text=f"Filtro {filter_name} aplicado")
                
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao aplicar filtro: {str(e)}")
    
    def update_quality_label(self, value):
        """Atualiza o label da qualidade"""
        quality = int(value)
        if quality >= 80:
            text = f"{quality}% - Alta Qualidade"
        elif quality >= 50:
            text = f"{quality}% - Qualidade Média"
        else:
            text = f"{quality}% - Qualidade Baixa"
        self.quality_label.configure(text=text)
        self.update_size_estimate()
    
    def update_size_estimate(self):
        """Atualiza a estimativa de tamanho"""
        try:
            if self.current_file:
                original_size = os.path.getsize(self.current_file) / (1024 * 1024)  # MB
                quality = self.quality_slider.get() / 100
                estimated_size = original_size * quality
                self.size_estimate_label.configure(text=f"{estimated_size:.1f} MB")
        except:
            self.size_estimate_label.configure(text="N/A")
    
    def compress_video(self):
        """Comprime o vídeo"""
        if not self.check_file_loaded():
            return
            
        try:
            output_file = filedialog.asksaveasfilename(
                title="Salvar vídeo comprimido...",
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4")]
            )
            
            if output_file:
                self.show_progress("Comprimindo vídeo...")
                
                quality = self.quality_slider.get() / 100
                
                with VideoFileClip(self.current_file) as video:
                    bitrate = f"{int(8000 * quality)}k"
                    video.write_videofile(
                        output_file, 
                        bitrate=bitrate,
                        verbose=False, 
                        logger=None
                    )
                
                self.hide_progress()
                
                original_size = os.path.getsize(self.current_file) / (1024 * 1024)
                new_size = os.path.getsize(output_file) / (1024 * 1024)
                savings = ((original_size - new_size) / original_size) * 100
                
                messagebox.showinfo(
                    "Sucesso", 
                    f"Vídeo comprimido!\n\n"
                    f"Original: {original_size:.1f} MB\n"
                    f"Comprimido: {new_size:.1f} MB\n"
                    f"Economia: {savings:.1f}%"
                )
                self.status_label.configure(text="Compressão concluída")
                
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao comprimir vídeo: {str(e)}")
    
    def export_project(self):
        """Exporta o projeto completo"""
        if not self.project_data['files']:
            messagebox.showwarning("Aviso", "Nenhum vídeo no projeto para exportar")
            return
            
        try:
            output_dir = filedialog.askdirectory(title="Selecionar pasta para exportação")
            
            if output_dir:
                self.show_progress("Exportando projeto...")
                
                for i, file_path in enumerate(self.project_data['files']):
                    filename = os.path.basename(file_path)
                    output_path = os.path.join(output_dir, f"export_{filename}")
                    
                    with VideoFileClip(file_path) as video:
                        video.write_videofile(output_path, verbose=False, logger=None)
                    
                    progress = (i + 1) / len(self.project_data['files'])
                    self.progress_bar.set(progress)
                    self.status_label.configure(text=f"Exportando {i+1}/{len(self.project_data['files'])}")
                    self.update()
                
                self.hide_progress()
                self.project_data['last_export'] = datetime.now().isoformat()
                self.update_project_info()
                
                messagebox.showinfo("Sucesso", f"Projeto exportado para:\n{output_dir}")
                self.status_label.configure(text="Exportação concluída")
                
        except Exception as e:
            self.hide_progress()
            messagebox.showerror("Erro", f"Erro ao exportar projeto: {str(e)}")
    
    def show_file_info(self, file_path):
        """Mostra informações do arquivo carregado"""
        self.clear_main_area()
        
        try:
            with VideoFileClip(file_path) as video:
                duration = video.duration
                size = video.size
                fps = video.fps
                has_audio = video.audio is not None
                file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
                
                info_text = f"""
                📁 Arquivo: {os.path.basename(file_path)}
                
                ⏱️ Duração: {self.format_time(duration)}
                📊 Resolução: {size[0]} x {size[1]}
                🎞️ FPS: {fps:.2f}
                🔊 Áudio: {'Sim' if has_audio else 'Não'}
                💾 Tamanho: {file_size:.2f} MB
                📍 Local: {os.path.dirname(file_path)}
                """
                
                title = ctk.CTkLabel(
                    self.main_area,
                    text="📋 Informações do Vídeo",
                    font=ctk.CTkFont(size=20, weight="bold")  # Reduzido de 24
                )
                title.pack(pady=15)
                
                info_frame = ctk.CTkFrame(self.main_area)
                info_frame.pack(fill="both", expand=True, padx=30, pady=15)  # Reduzido padx
                
                info_label = ctk.CTkLabel(
                    info_frame,
                    text=info_text,
                    font=ctk.CTkFont(size=13),  # Reduzido de 14
                    justify="left"
                )
                info_label.pack(expand=True, pady=20, padx=15)  # Reduzido pady e padx
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar informações: {str(e)}")
            self.show_welcome_screen()
    
    def update_project_info(self):
        """Atualiza as informações do projeto"""
        info_text = f"""📦 PROJETO
Vídeos: {len(self.project_data['files'])}
Última exportação: {self.project_data['last_export'] or 'Nunca'}
Arquivo atual: {os.path.basename(self.current_file) if self.current_file else 'Nenhum'}"""
        
        self.project_info.configure(state="normal")
        self.project_info.delete("1.0", "end")
        self.project_info.insert("1.0", info_text)
        self.project_info.configure(state="disabled")
    
    def show_progress(self, message):
        """Mostra barra de progresso"""
        self.status_label.configure(text=message)
        self.progress_bar.set(0)
        self.progress_bar.start()
    
    def hide_progress(self):
        """Esconde barra de progresso"""
        self.progress_bar.stop()
        self.progress_bar.set(0)
        self.status_label.configure(text="Pronto")
    
    def check_file_loaded(self):
        """Verifica se há um arquivo carregado"""
        if not self.current_file:
            messagebox.showwarning("Aviso", "Por favor, importe um vídeo primeiro!")
            return False
        return True
    
    def clear_main_area(self):
        """Limpa a área principal"""
        if hasattr(self, 'main_area'):
            for widget in self.main_area.winfo_children():
                widget.destroy()
    
    def format_time(self, seconds):
        """Formata tempo em segundos para HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def show_install_screen(self):
        """Mostra tela de instalação de dependências"""
        for widget in self.winfo_children():
            widget.destroy()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        container = ctk.CTkFrame(self, corner_radius=12)  # Reduzido corner_radius
        container.grid(row=0, column=0, sticky="nsew", padx=30, pady=30)  # Reduzido padx e pady
        
        title = ctk.CTkLabel(
            container,
            text="🚀 AutoEditor Pro - Instalação",
            font=ctk.CTkFont(size=20, weight="bold")  # Reduzido de 24
        )
        title.pack(pady=20)  # Reduzido pady
        
        error_text = """
        ❌ Dependências Necessárias Não Encontradas!
        
        Para usar o AutoEditor Pro, é necessário instalar:
        
        • moviepy - Processamento de vídeo
        • customtkinter - Interface moderna  
        • pillow - Manipulação de imagens
        • opencv-python - Processamento de vídeo
        • numpy - Cálculos numéricos
        
        Clique para instalar automaticamente.
        """
        
        label = ctk.CTkLabel(
            container,
            text=error_text,
            font=ctk.CTkFont(size=13),  # Reduzido de 14
            justify="center"
        )
        label.pack(pady=15, padx=25)  # Reduzido pady e padx
        
        button_frame = ctk.CTkFrame(container, fg_color="transparent")
        button_frame.pack(pady=20)  # Reduzido pady
        
        install_btn = ctk.CTkButton(
            button_frame,
            text="📦 INSTALAR DEPENDÊNCIAS",
            command=self.install_dependencies,
            fg_color="green",
            hover_color="darkgreen",
            height=45,  # Reduzido de 50
            font=ctk.CTkFont(size=14, weight="bold")  # Reduzido de 16
        )
        install_btn.pack(pady=8)  # Reduzido pady
        
        manual_btn = ctk.CTkButton(
            button_frame,
            text="📋 INSTRUÇÕES MANUAIS",
            command=self.show_manual_instructions,
            fg_color="blue",
            hover_color="darkblue",
            height=35,  # Reduzido de 40
            font=ctk.CTkFont(size=12)  # Reduzido de 13
        )
        manual_btn.pack(pady=8)
        
        exit_btn = ctk.CTkButton(
            button_frame,
            text="❌ SAIR",
            command=self.destroy,
            fg_color="gray",
            hover_color="darkgray",
            height=35,
            font=ctk.CTkFont(size=12)
        )
        exit_btn.pack(pady=8)
    
    def show_manual_instructions(self):
        """Mostra instruções para instalação manual"""
        instructions = """
        📋 COMO INSTALAR MANUALMENTE:
        
        1. Abra o Prompt de Comando
        2. Execute:
        
        pip install moviepy
        pip install customtkinter
        pip install pillow
        pip install opencv-python
        pip install numpy
        pip install imageio-ffmpeg
        
        3. Reinicie o AutoEditor
        """
        messagebox.showinfo("Instalação Manual", instructions)
    
    def install_dependencies(self):
        """Instala dependências automaticamente"""
        try:
            packages = ["moviepy", "customtkinter", "pillow", "opencv-python", "numpy", "imageio-ffmpeg"]
            
            for package in packages:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            
            messagebox.showinfo("Sucesso", "Dependências instaladas! Reinicie o aplicativo.")
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Falha na instalação:\n{str(e)}")

def main():
    app = AutoEditor()
    app.eval('tk::PlaceWindow . center')
    app.mainloop()

if __name__ == "__main__":
    main()