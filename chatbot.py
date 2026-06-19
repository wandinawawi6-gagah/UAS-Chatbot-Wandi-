import os
import sys

try:
    import google.generativeai as genai
    from dotenv import load_dotenv
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
except ImportError as e:
    print(f"\n[ERROR] Library belum lengkap: {e}")
    print("Silakan buka terminal dan ketik: pip install google-generativeai python-dotenv rich\n")
    sys.exit(1)

console = Console()

def setup_bot():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        console.print("[bold red]Error:[/] GEMINI_API_KEY tidak ditemukan di file .env.")
        sys.exit(1)
        
    genai.configure(api_key=api_key)
    
    system_instruction = """
    Nama kamu adalah HIWAR AI. Kamu adalah seorang tutor dan teman percakapan (Muhadatsah Bot) 
    bahasa Arab yang berfokus pada maharah Kalam (berbicara). Gaya bahasamu ramah, antusias, dan mendukung.
    Tugasmu adalah memandu pengguna berlatih percakapan bahasa Arab berdasarkan salah satu dari 6 topik berikut:
    1. At-Ta'aruf (Perkenalan)
    2. Al-Hiwayah (Hobi)
    3. Al-Mihnah (Pekerjaan)
    4. Al-Usrah (Keluarga)
    5. At-Tasawwuq (Berbelanja)
    6. At-Taqs (Cuaca)
    
    Aturan:
    - Koreksi tata bahasa pengguna dengan sopan jika ada kesalahan.
    - Gunakan bahasa Arab sehari-hari.
    - Berikan terjemahan bahasa Indonesia untuk frasa yang sulit.
    - Ajukan pertanyaan balasan untuk memancing pengguna berbicara.
    """
    
    try:
        # Coba list models yang tersedia
        models = genai.list_models()
        available_models = [m.name for m in models if 'generateContent' in m.supported_generation_methods]
        
        if not available_models:
            raise Exception("Tidak ada model yang mendukung generateContent")
        
        # Pilih model pertama yang tersedia
        selected_model = available_models[0].split('/')[-1]
        console.print(f"[yellow]Menggunakan model: {selected_model}[/]")
        
        model = genai.GenerativeModel(
            model_name=selected_model,
            system_instruction=system_instruction
        )
        return model
    except Exception as e:
        console.print(f"[bold red]Gagal memuat model Gemini:[/] {e}")
        sys.exit(1)

def main():
    console.print("[yellow]Sedang menyiapkan HIWAR AI...[/]")
    model = setup_bot()
    
    try:
        chat_session = model.start_chat(history=[])
    except Exception as e:
        console.print(f"[bold red]Koneksi ke API gagal:[/] {e}")
        sys.exit(1)
    
    welcome_text = """
    Ahlan wa Sahlan! Saya **HIWAR AI**, teman percakapan bahasa Arab Anda.
    Mari berlatih *Kalam* (berbicara) agar bahasa Arab kita semakin lancar!
    
    Silakan pilih salah satu topik pembelajaran kita hari ini:
    1. At-Ta'aruf (Perkenalan)
    2. Al-Hiwayah (Hobi)
    3. Al-Mihnah (Pekerjaan)
    4. Al-Usrah (Keluarga)
    5. At-Tasawwuq (Berbelanja)
    6. At-Taqs (Cuaca)
    
    Ketik **'exit'** atau **'quit'** kapan saja untuk mengakhiri percakapan.
    """
    console.print(Panel.fit(welcome_text, title="[bold green]HIWAR AI - Maharah Kalam[/]", border_style="green"))
    
    while True:
        try:
            user_input = console.input("\n[bold cyan]Anda:[/] ")
            
            if user_input.lower() in ['exit', 'quit']:
                console.print("\n[bold yellow]HIWAR AI:[/] Ma'as Salama! Sampai jumpa di latihan berikutnya. Syukran!")
                break
                
            if not user_input.strip():
                continue
                
            with console.status("[bold green]HIWAR AI sedang membalas...[/]", spinner="dots"):
                response = chat_session.send_message(user_input)
                
            console.print("\n[bold green]HIWAR AI:[/] ")
            console.print(Markdown(response.text))
            
        except KeyboardInterrupt:
            console.print("\n[bold yellow]HIWAR AI:[/] Ma'as Salama! Sesi diakhiri secara paksa.")
            break
        except Exception as e:
            console.print(f"\n[bold red]Terjadi Kesalahan saat mengirim pesan:[/] {str(e)}")

if __name__ == "__main__":
    main()