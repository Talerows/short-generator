import argparse, json, subprocess, asyncio, re, os, platform
from moviepy import (
    VideoFileClip,
    CompositeAudioClip,
    concatenate_videoclips,
    afx
)
import numpy as np

if platform.system() == "Windows":
    from audio_selector import selector ,Concepto
    from srt_transformation import srt_time_to_seconds, seconds_to_srt_format_time
    import app3
    import atlas
else:
    from .audio_selector import selector ,Concepto
    from .srt_transformation import srt_time_to_seconds, seconds_to_srt_format_time
    from . import app3
    from . import atlas
    
SHARED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..","shared_data"))
os.makedirs(SHARED_DIR, exist_ok=True)
TMP_DIR = os.path.abspath(os.path.join(SHARED_DIR ,"tmp"))
os.makedirs(TMP_DIR, exist_ok=True)

# python assambly.py --obj config.json

def blend_srt_files(videos_data:list, output_file):
    counter = 0
    duration = 0.0
    with open(f"{SHARED_DIR}/{output_file}.srt", "w", encoding="utf-8") as of:
        # of.write("Texto nuevo\n")
        for i, data in enumerate(videos_data):
            name, video_duration = data
            
            try:
                with open(f"{TMP_DIR}/{name}.srt", 'r', encoding='utf-8') as f:
                    contenido = f.read()
            except FileNotFoundError:
                print(f"Error: No se encontró el archivo en la ruta: {ruta_archivo_srt}")
                return []

            bloques_srt = re.split(r'\n\s*\n', contenido.strip())
            for bloque in bloques_srt:
                lineas = bloque.split('\n')
                if len(lineas) >= 3:
                    # Modificar el número de secuencia
                    lineas[0] = str(counter)

                    linea_tiempos = lineas[1].strip()
                    # Extraer tiempos de inicio y fin
                    match_tiempos = re.match(r'(\d{2}:\d{2}:\d{2}.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}.\d{3})', linea_tiempos)
                    start_time_str, end_time_str = match_tiempos.groups()
                    inicio_segundos = srt_time_to_seconds(start_time_str)
                    fin_segundos = srt_time_to_seconds(end_time_str)
                    inicio_segundos += duration
                    fin_segundos += duration
                    lineas[1] = f"{seconds_to_srt_format_time(inicio_segundos)} --> {seconds_to_srt_format_time(fin_segundos)}"
                                            
                    of.write('\n'.join(lineas) + '\n\n')
                    counter += 1
            duration += video_duration 

def main_from_dict(objetos: dict):
    """
    Punto de entrada seguro para llamadas internas.
    Recibe un dict validado y devuelve resultado.
    """
    # validación mínima / sanitización
    if not isinstance(objetos, dict):
        raise TypeError("obj debe ser un dict")
    
    print(objetos["config"]["nombre"])
    
    try:
        mood = objetos["config"].get("mood", None)
        if mood is not None:
            mood = Concepto(mood.strip().lower())
        
    except ValueError:
        mood = None
    print (f"mood: {mood}")

    try:
        voz = objetos["config"].get("voz", None)
    except ValueError:
        voz = None

    videos_data = []
    for i, scene in enumerate(objetos["scenes"]):
        bg_url = f'{scene["bg_url"]}'
        dialogo = f'{scene["dialogo"]}'
        name = f'{objetos["config"]["nombre"]}_tmp_{i}'
        subtitles_by_sentence = f'{objetos["config"].get("subtitles_by_sentence", None)}'

        argv = [
            "--nombre", name,
            "--dialogo", dialogo,
            "--bg_url", bg_url,
            "--voz", voz,
            "--subtitles_by_sentence" , subtitles_by_sentence
        ]
        if "time_out" in scene:
            argv.append("--time_out")
            argv.append(str(scene["time_out"]))
        print(f"argv - {argv} ")
        video_data = asyncio.run(app3.main(argv))
        videos_data.append(video_data)
    # videos_data = [('test_multi_tmp_0', 7.0), ('test_multi_tmp_1', 15.98), ('test_multi_tmp_2', 16)]
    print(f"videos_data: {videos_data}")

    if len(videos_data) > 0:
   
        clips = []
        duracion = 0
        for data in videos_data:
            name, video_duration = data
            clip = VideoFileClip(f"{TMP_DIR}/{name}.mp4")
            clips.append(clip)
            duracion += clip.duration
            
        final_clip = concatenate_videoclips(clips, method="compose")
        
        if mood is not None:
            print(f"Seleccionando audio para mood: {mood}")
            cliped_audio = selector(mood, duracion).with_effects([afx.MultiplyVolume(0.2)])
            audio_final = CompositeAudioClip([final_clip.audio, cliped_audio])
            final_clip = final_clip.with_audio(audio_final)
        
        from PIL import Image
        ultimo_frame = final_clip.get_frame(final_clip.duration - 0.1)
        ultimo_frame_uint8 = ultimo_frame.astype(np.uint8)
        ultimo_frame_img = Image.fromarray(ultimo_frame_uint8)
        ultimo_frame_img.save(f'{SHARED_DIR}/{objetos["config"]["nombre"]}_ultimo_frame.png')


        final_clip.write_videofile(f'{SHARED_DIR}/{objetos["config"]["nombre"]}.mp4', codec="libx264", audio_codec="aac")
        blend_srt_files(videos_data, objetos["config"]["nombre"])
        # blend_srt_files(videos_data, 'test_multi')


        atlas.update_atlas_status(objetos["config"]["nombre"], "finished", f"{SHARED_DIR}/{objetos['config']['nombre']}.mp4")

        # Limpiar archivos temporales      
        for nombre in os.listdir(TMP_DIR):
            ruta = os.path.join(TMP_DIR, nombre)
            try:
                if os.path.isfile(ruta) or os.path.islink(ruta):
                    os.unlink(ruta)  # Elimina archivos o enlaces simbólicos
            except Exception as e:
                print(f"No se pudo eliminar {ruta}. Razón: {e}")
    # return {"status": "ok", "scenes": len(obj.get("scenes", []))}

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--obj", help="Ruta del archivo JSON")
    args = parser.parse_args()

    with open(args.obj, "r", encoding="utf-8") as f:
        objetos = json.load(f)
    print(objetos)
    main_from_dict(objetos)

if __name__ == "__main__":
    main()
    