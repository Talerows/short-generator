import re, os, platform, asyncio
import edge_tts

if platform.system() == "Windows":
    from srt_transformation import seconds_to_srt_format_time , srt_time_to_seconds
else:
    from .srt_transformation import seconds_to_srt_format_time , srt_time_to_seconds

TMP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..","shared_data","tmp"))
os.makedirs(TMP_DIR, exist_ok=True)

# if not os.path.exists(TMP_DIR):
#     os.makedirs(TMP_DIR)
#     print(f"📁 Carpeta creada: {TMP_DIR}")    
    
async def listar_voces_espanol():
    """Lista todas las voces en español disponibles en Edge TTS."""
    voces = await edge_tts.list_voices()
    voces_es = [
    {
        "ShortName": v["ShortName"],
        "Gender": v["Gender"],
        "LocalName": v["LocalName"],
        "LocaleName": v["LocaleName"]
    } for v in voces if v["ShortName"].startswith("es-")
    ]
    # voces_es = [
    # v for v in voces if v["ShortName"].startswith("es-")
    # ]

    # print("🎧 Voces disponibles en español:\n")
    # for i, voz in enumerate(voces_es, 1):
        # print(f"{i}. {voz['ShortName']} — ({voz['Gender']})")

    return voces_es


async def generar_audio(texto: str, voz: str, output_audio: str = None ,output_str: str = None):
    """Genera un archivo de audio a partir de texto usando una voz específica."""
    communicate = edge_tts.Communicate(texto, voz, rate="+5%", boundary="WordBoundary")
    # communicate = edge_tts.Communicate(texto, voz, rate="+5%", boundary="SentenceBoundary")

    # Verificar si existe; si no, crearla
    
    
    if not output_audio:
        AUDIO_FILE_NAME = f"{TMP_DIR}/{voz}.mp3"
    else:
        AUDIO_FILE_NAME = f"{TMP_DIR}/{output_audio}.mp3"
        
    if not output_str:
        SRT_FILE_NAME = f"{TMP_DIR}/{voz}.srt"
    else:
        SRT_FILE_NAME = f"{TMP_DIR}/{output_str}.srt"
    
    subtitles = []
    audio_data = b""

    async for message in communicate.stream():

        if message["type"] == "audio":
            audio_data += message["data"]
            
        elif message["type"] in ("WordBoundary", "SentenceBoundary"):
            word = message["text"]
            offset = message["offset"]  # En ticks (100 nanosegundos)
            duration = message["duration"]  # En ticks
            
            # Convertir ticks a segundos
            start_time = offset / 10_000_000  # 10 millones de ticks = 1 segundo
            end_time = (offset + duration) / 10_000_000
            
            subtitles.append({
                "word": word,
                "start": start_time,
                "end": end_time
            })

    with open(AUDIO_FILE_NAME, "wb") as f:
        f.write(audio_data)

    with open(SRT_FILE_NAME, "w", encoding="utf-8") as f:
        
        for i, sub in enumerate(subtitles):
            start = seconds_to_srt_format_time(sub["start"])
            end = seconds_to_srt_format_time(sub["end"])
            f.write(f"{i}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{sub['word']}\n\n")
    
    print(f"✅ Audio guardado: {AUDIO_FILE_NAME}")
    print(f"✅ Subtítulos generados")
    return subtitles
    # print(f"📊 Total de palabras: {len(subtitles)}")

async def main():
    # 1️⃣ Listar voces en español
    voces_es = await listar_voces_espanol()
    texto = """¿sabias que la frase, \"La vida es lo que pasa mientras estás ocupado haciendo otros planes\",
    fue dicha por John Lennon en 1980?"""

    #  Elegir una voz (ejemplo: la primera)
    if voces_es:
        # voz_elegida = voces_es[0]["ShortName"]
        voz_elegida = "es-CO-SalomeNeural"
        
        print(f"\nUsando voz: {voz_elegida}")

        # 4️⃣ Generar el audio
        await generar_audio(texto, voz_elegida,"test")
    else:
        print("No se encontraron voces en español.")
       
    # for voz_es in voces_es:
    #     voz_elegida = voz_es["ShortName"]
    #     print(f"Usando voz: {voz_elegida}")
    #     await generar_audio(texto, voz_elegida)

if __name__ == "__main__":
    asyncio.run(main())