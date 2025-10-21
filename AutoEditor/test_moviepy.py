try:
    from moviepy.editor import VideoFileClip
    print("✅ MoviePy importado com sucesso!")
    
    # Testar versão
    import moviepy
    print(f"🎬 Versão do MoviePy: {moviepy.__version__}")
    
    # Testar funcionalidades básicas
    print("📚 Funcionalidades disponíveis:")
    print("   - VideoFileClip: ✅")
    
    try:
        from moviepy.editor import AudioFileClip
        print("   - AudioFileClip: ✅")
    except ImportError as e:
        print(f"   - AudioFileClip: ❌ {e}")
    
    try:
        from moviepy.editor import concatenate_videoclips
        print("   - concatenate_videoclips: ✅")
    except ImportError as e:
        print(f"   - concatenate_videoclips: ❌ {e}")
    
    try:
        from moviepy.editor import CompositeVideoClip
        print("   - CompositeVideoClip: ✅")
    except ImportError as e:
        print(f"   - CompositeVideoClip: ❌ {e}")
    
    try:
        from moviepy.editor import TextClip
        print("   - TextClip: ✅")
    except ImportError as e:
        print(f"   - TextClip: ❌ {e}")
        
except ImportError as e:
    print(f"❌ Erro ao importar MoviePy: {e}")
    print("\n🔧 Soluções:")
    print("1. Execute: pip install --upgrade moviepy")
    print("2. Reinicie o VS Code")
    print("3. Verifique o interpretador Python no VS Code")