from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip, TextClip
from moviepy.video.fx import all as vfx
import os
from typing import Dict, Optional, List

class VideoProcessor:
    def __init__(self):
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.webm']
        self.progress_callback = None
    
    def set_progress_callback(self, callback):
        """Define uma função de callback para progresso"""
        self.progress_callback = callback
    
    def _update_progress(self, progress: float, message: str = ""):
        """Atualiza o progresso se callback estiver definido"""
        if self.progress_callback:
            self.progress_callback(progress, message)
    
    def validate_file(self, file_path: str) -> bool:
        """Valida se o arquivo existe e é suportado"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.supported_formats:
            raise ValueError(f"Formato não suportado: {file_ext}. Formatos suportados: {', '.join(self.supported_formats)}")
        
        return True
    
    def get_video_info(self, file_path: str) -> Optional[Dict]:
        """Obtém informações detalhadas do vídeo"""
        try:
            self.validate_file(file_path)
            
            with VideoFileClip(file_path) as video:
                info = {
                    'filename': os.path.basename(file_path),
                    'filepath': file_path,
                    'file_size': os.path.getsize(file_path),
                    'duration': round(video.duration, 2),
                    'fps': round(video.fps, 2),
                    'size': video.size,
                    'width': video.size[0],
                    'height': video.size[1],
                    'has_audio': video.audio is not None,
                    'format': os.path.splitext(file_path)[1].lower()
                }
                
                # Informações de áudio se disponível
                if video.audio:
                    info['audio_fps'] = video.audio.fps
                    # Tentar obter número de canais de áudio
                    try:
                        # Esta é uma aproximação - moviepy não fornece canais diretamente
                        info['audio_channels'] = 2  # Assumindo estéreo para a maioria dos vídeos
                    except:
                        info['audio_channels'] = 2
                
                return info
                
        except Exception as e:
            raise Exception(f"Erro ao obter informações do vídeo: {str(e)}")
    
    def cut_video(self, input_path: str, output_path: str, start_time: float, end_time: float) -> bool:
        """Corta um vídeo entre os tempos especificados"""
        try:
            self.validate_file(input_path)
            
            self._update_progress(0.1, "Carregando vídeo...")
            
            with VideoFileClip(input_path) as video:
                # Validar tempos
                if start_time < 0:
                    start_time = 0
                if end_time > video.duration:
                    end_time = video.duration
                if start_time >= end_time:
                    raise ValueError("Tempo inicial deve ser menor que tempo final")
                
                self._update_progress(0.3, f"Cortando vídeo ({start_time}s - {end_time}s)...")
                
                # Cortar vídeo
                cut_video = video.subclip(start_time, end_time)
                
                self._update_progress(0.6, "Exportando vídeo cortado...")
                
                # Exportar com configurações otimizadas
                cut_video.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    verbose=False,
                    logger=None
                )
                
                self._update_progress(1.0, "Corte concluído!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao cortar vídeo: {str(e)}")
    
    def extract_audio(self, input_path: str, output_path: str, audio_format: str = 'mp3') -> bool:
        """Extrai áudio do vídeo"""
        try:
            self.validate_file(input_path)
            
            self._update_progress(0.1, "Carregando vídeo...")
            
            with VideoFileClip(input_path) as video:
                if video.audio is None:
                    raise ValueError("O vídeo não contém faixa de áudio")
                
                self._update_progress(0.4, "Extraindo áudio...")
                
                audio = video.audio
                
                self._update_progress(0.7, "Salvando arquivo de áudio...")
                
                # Configurações baseadas no formato
                if audio_format.lower() == 'mp3':
                    audio.write_audiofile(
                        output_path,
                        bitrate="192k",
                        verbose=False,
                        logger=None
                    )
                elif audio_format.lower() == 'wav':
                    audio.write_audiofile(
                        output_path,
                        fps=44100,
                        verbose=False,
                        logger=None
                    )
                else:
                    audio.write_audiofile(output_path, verbose=False, logger=None)
                
                self._update_progress(1.0, "Áudio extraído com sucesso!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao extrair áudio: {str(e)}")
    
    def convert_video(self, input_path: str, output_path: str, 
                     output_format: str = 'mp4', quality: str = 'high') -> bool:
        """Converte vídeo para outro formato"""
        try:
            self.validate_file(input_path)
            
            self._update_progress(0.1, "Iniciando conversão...")
            
            # Configurações de qualidade
            quality_settings = {
                'low': {'bitrate': '2000k'},
                'medium': {'bitrate': '5000k'},
                'high': {'bitrate': '8000k'}
            }
            
            settings = quality_settings.get(quality, quality_settings['high'])
            
            with VideoFileClip(input_path) as video:
                self._update_progress(0.5, f"Convertendo para {output_format.upper()}...")
                
                video.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    bitrate=settings['bitrate'],
                    verbose=False,
                    logger=None
                )
                
                self._update_progress(1.0, "Conversão concluída!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao converter vídeo: {str(e)}")
    
    def merge_videos(self, video_paths: List[str], output_path: str) -> bool:
        """Junta múltiplos vídeos em um só"""
        clips = []
        try:
            if len(video_paths) < 2:
                raise ValueError("É necessário pelo menos 2 vídeos para unir")
            
            total = len(video_paths)
            
            for i, path in enumerate(video_paths):
                self.validate_file(path)
                self._update_progress(i/total * 0.5, f"Carregando vídeo {i+1}/{total}...")
                clips.append(VideoFileClip(path))
            
            self._update_progress(0.6, "Unindo vídeos...")
            
            final_clip = concatenate_videoclips(clips)
            
            self._update_progress(0.8, "Exportando vídeo unido...")
            
            final_clip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            self._update_progress(1.0, "Vídeos unidos com sucesso!")
            
            return True
            
        except Exception as e:
            # Fechar todos os clips em caso de erro
            for clip in clips:
                try:
                    clip.close()
                except:
                    pass
            raise Exception(f"Erro ao unir vídeos: {str(e)}")
        finally:
            # Sempre fechar os clips
            for clip in clips:
                try:
                    clip.close()
                except:
                    pass
    
    def add_watermark(self, input_path: str, output_path: str, 
                     watermark_text: str, position: str = 'bottom-right') -> bool:
        """Adiciona marca d'água de texto ao vídeo"""
        try:
            self.validate_file(input_path)
            
            self._update_progress(0.2, "Processando vídeo...")
            
            with VideoFileClip(input_path) as video:
                # Criar texto da marca d'água
                txt_clip = TextClip(
                    watermark_text,
                    fontsize=24,
                    color='white',
                    font='Arial-Bold'
                )
                
                # Calcular tamanho do texto
                txt_clip = txt_clip.set_duration(video.duration)
                
                # Posicionar marca d'água
                positions = {
                    'top-left': (10, 10),
                    'top-right': (video.size[0] - 200, 10),  # Aproximação
                    'bottom-left': (10, video.size[1] - 50),
                    'bottom-right': (video.size[0] - 200, video.size[1] - 50),
                    'center': ((video.size[0] - 200) // 2, (video.size[1] - 50) // 2)
                }
                
                pos = positions.get(position, positions['bottom-right'])
                txt_clip = txt_clip.set_position(pos)
                
                self._update_progress(0.6, "Aplicando marca d'água...")
                
                # Combinar vídeo com texto
                final_video = CompositeVideoClip([video, txt_clip])
                
                self._update_progress(0.8, "Exportando vídeo...")
                
                final_video.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    verbose=False,
                    logger=None
                )
                
                self._update_progress(1.0, "Marca d'água aplicada!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao adicionar marca d'água: {str(e)}")
    
    def change_speed(self, input_path: str, output_path: str, speed_factor: float) -> bool:
        """Altera a velocidade do vídeo"""
        try:
            self.validate_file(input_path)
            
            if speed_factor <= 0:
                raise ValueError("O fator de velocidade deve ser maior que 0")
            
            self._update_progress(0.2, "Ajustando velocidade...")
            
            with VideoFileClip(input_path) as video:
                # Aplicar mudança de velocidade
                speed_video = video.fx(vfx.speedx, speed_factor)
                
                self._update_progress(0.7, "Exportando vídeo...")
                
                speed_video.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    verbose=False,
                    logger=None
                )
                
                self._update_progress(1.0, f"Velocidade ajustada para {speed_factor}x!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao alterar velocidade: {str(e)}")
    
    def resize_video(self, input_path: str, output_path: str, width: int, height: int) -> bool:
        """Redimensiona o vídeo para as dimensões especificadas"""
        try:
            self.validate_file(input_path)
            
            self._update_progress(0.2, "Redimensionando vídeo...")
            
            with VideoFileClip(input_path) as video:
                resized_video = video.resize(newsize=(width, height))
                
                self._update_progress(0.7, "Exportando vídeo redimensionado...")
                
                resized_video.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    verbose=False,
                    logger=None
                )
                
                self._update_progress(1.0, "Redimensionamento concluído!")
                
                return True
                
        except Exception as e:
            raise Exception(f"Erro ao redimensionar vídeo: {str(e)}")
    
    def get_supported_formats(self) -> List[str]:
        """Retorna lista de formatos suportados"""
        return self.supported_formats.copy()
    
    def format_duration(self, seconds: float) -> str:
        """Formata duração em segundos para string HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def format_file_size(self, size_bytes: int) -> str:
        """Formata tamanho do arquivo para string legível"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

# Exemplo de uso
if __name__ == "__main__":
    # Teste básico da classe
    processor = VideoProcessor()
    
    def progress_callback(progress, message):
        print(f"Progresso: {progress*100:.1f}% - {message}")
    
    processor.set_progress_callback(progress_callback)
    
    # Exemplo: obter informações de um vídeo
    try:
        # Altere para um arquivo de vídeo real no seu sistema
        test_file = "exemplo.mp4"
        if os.path.exists(test_file):
            info = processor.get_video_info(test_file)
            if info:
                print("Informações do vídeo:")
                for key, value in info.items():
                    print(f"  {key}: {value}")
        else:
            print("Arquivo de exemplo não encontrado. Teste com um arquivo real.")
    except Exception as e:
        print(f"Erro: {e}")