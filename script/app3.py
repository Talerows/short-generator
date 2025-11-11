# pip install moviepy==2.2.1
# pip install Pillow==10.4.0
from moviepy import (
    ImageClip,
    AudioFileClip,
    VideoFileClip,
    concatenate_videoclips,
    TextClip,
    CompositeVideoClip,
    CompositeAudioClip,
    vfx,
    afx
)
import argparse
import os
from PIL import Image
import math
import numpy as np
import asyncio, re, platform, requests
from pprint import pprint

if platform.system() == "Windows":
    from audio_selector import selector ,Concepto
    from tts import generar_audio
    from srt_transformation import seconds_to_srt_format_time , srt_time_to_seconds
else:
    from .audio_selector import selector ,Concepto
    from .tts import generar_audio
    from .srt_transformation import seconds_to_srt_format_time , srt_time_to_seconds
    # if isWin:
    #     IMAGEMAGICK_BINARY = r"C:\Users\admin\Documents\Docker\python-app\tools\ImageMagick\magick.exe"
    # else:
    #     IMAGEMAGICK_BINARY = "/usr/bin/magick"

SHARED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..","shared_data"))
os.makedirs(SHARED_DIR, exist_ok=True)
TMP_DIR = os.path.abspath(os.path.join(SHARED_DIR ,"tmp"))
os.makedirs(TMP_DIR, exist_ok=True)

STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__),"static"))


def zoom_in_effect(clip, zoom_ratio=0.04):
    def effect(get_frame, t):
        img = Image.fromarray(get_frame(t))
        base_size = img.size

        new_size = [
            math.ceil(img.size[0] * (1 + (zoom_ratio * t))),
            math.ceil(img.size[1] * (1 + (zoom_ratio * t)))
        ]

        # The new dimensions must be even.
        new_size[0] = new_size[0] + (new_size[0] % 2)
        new_size[1] = new_size[1] + (new_size[1] % 2)

        img = img.resize(new_size, Image.LANCZOS)

        x = math.ceil((new_size[0] - base_size[0]) / 2)
        y = math.ceil((new_size[1] - base_size[1]) / 2)

        img = img.crop([
            x, y, new_size[0] - x, new_size[1] - y
        ]).resize(base_size, Image.LANCZOS)

        result = np.array(img)
        img.close()

        return result

    return clip.transform(effect)

def create_inter_line(text,limit = 12):
    buffer = text.strip().split(" ")
    # print (buffer)
    newText = ''
    lineas = []
    for i, word in enumerate(buffer):
        if len(newText) > limit:
            # newText = newText + "\n"
            lineas.append(newText)
            newText = word
        else:
            newText = newText + " " + word
    lineas.append(newText)
    # print (lineas)
    newText = ""

    for i,linea in enumerate(lineas):
        newText = newText + " " + linea +"\n"
    # print (newText)
    return newText

def add_sub_a_clip_from_srt(ruta_archivo_srt: str, divide_by_phrases: bool = False) -> list[dict]:
    """
    Lee un archivo SRT (asumiendo que cada entrada es una palabra) y genera
    un TextClip animado por cada entrada con sus tiempos exactos.

    Args:
        ruta_archivo_srt (str): Ruta local al archivo de subtítulos (.srt).

    Returns:
        list[TextClip]: Un array con un TextClip por cada entrada SRT.
    """
    obj_sub = []
    if divide_by_phrases is None:
        print (f"divide_by_phrases is not define - no subtitle will be added to video")
        return obj_sub
    try:
        with open(f"{TMP_DIR}/{ruta_archivo_srt}", 'r', encoding='utf-8') as f:
            contenido = f.read()
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en la ruta: {ruta_archivo_srt}")
        return []

    # 2. Dividir el contenido en bloques de subtítulos
    # Un bloque típico SRT se separa por líneas vacías.
    bloques_srt = re.split(r'\n\s*\n', contenido.strip())
    # 3. Procesar cada bloque

    phrase = ""
    start_phrase = 0.0
    count = 1
    for bloque in bloques_srt:

        lineas = bloque.strip().split('\n')
        if len(lineas) >= 3:
            # La línea de tiempos es la segunda
            linea_tiempos = lineas[1].strip()
            # El texto puede estar en la línea 3 o más
            texto_subtitulo = " ".join(lineas[2:]).strip()
            # Extraer tiempos de inicio y fin
            match_tiempos = re.match(r'(\d{2}:\d{2}:\d{2}.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}.\d{3})', linea_tiempos)

            if match_tiempos and texto_subtitulo:
                start_time_str, end_time_str = match_tiempos.groups()
                inicio_segundos = srt_time_to_seconds(start_time_str)
                fin_segundos = srt_time_to_seconds(end_time_str)
                duracion = fin_segundos - inicio_segundos
                # pprint (f"Subtítulo: '{texto_subtitulo}' | Inicio: {inicio_segundos}s | Fin: {fin_segundos}s | Duración: {duracion}s")
                
                if divide_by_phrases:
                    phrase += texto_subtitulo + " "
                    if count == 1:
                        obj_sub.append(
                        {
                            "linea": texto_subtitulo,
                            "inicio_segundos": inicio_segundos,
                            "fin_segundos": fin_segundos,
                            "duracion": duracion,            
                            "special": True
                        }
                        )
                        
                    obj_sub[len(obj_sub) -1]["linea"] = phrase
                    obj_sub[len(obj_sub) -1]["fin_segundos"] = fin_segundos
                    obj_sub[len(obj_sub) -1]["duracion"] = fin_segundos - obj_sub[len(obj_sub) -1]["inicio_segundos"]
                    
                    if count == 5:
                        count = 0
                        phrase = ""
                    count += 1
                else:
                    obj_sub.append(
                        {
                            "linea": texto_subtitulo,
                            "inicio_segundos": inicio_segundos,
                            "fin_segundos": fin_segundos,
                            "duracion": duracion
                        }
                    )
                    
    # pprint(obj_sub)
    return obj_sub

def get_bg_resourse(urls: list, duration: float = None):
    print (f"urls: {urls}  -duration: {duration}")
    videos_duration = 0
    if len(urls) > 0:
        for i, url in enumerate(urls):
            response = requests.get(urls[i])
            extention = url.split(".")[-1]
            if response.status_code == 200 and (("jpeg" in extention) or ("jpg" in extention)):
                with open(f"{TMP_DIR}/tmp.jpg", "wb") as f:
                    f.write(response.content)
                return (False, 1)
            elif response.status_code == 200 and (("mp4" in extention)):
                
                with open(f"{TMP_DIR}/tmp_{i}.mp4", "wb") as f:
                    f.write(response.content)
                video = VideoFileClip(f"{TMP_DIR}/tmp_{i}.mp4")
                print (f"Saving video resource {i}: {urls[i]} - duration: {video.duration}")
                videos_duration += video.duration
                if duration < videos_duration:
                    return (True, i+1)
                else:
                    if len(urls) == i+1:
                        return (True, i+1)
                    else:
                        continue
            else:
                print(f"Error al descargar: {url}")
    return (None, None)

async def voice_synthetize(dialogo: str, nombre: str, voz :str) -> list[dict]:
    # voz = "es-PY-TaniaNeural"
    # texto_locutor = """
    # "LA IMAGINACÍON ES MÁS IMPORTANTE QUE EL CONOCIMIENTO", fue dicha por Albert Einstein es 1929 - 
    # Einstein dijo esta frase en una entrevista para la revista 'Saturday Evening Post', enfatizando el valor de la creatividad en el proceso científico. Aunque el conocimiento es limitado a lo que ya sabemos, la imaginación abre puertas a lo que podría ser descubierto. Esta visión era coherente con sus propios métodos, pues muchas de sus teorías surgieron primero como pensamientos experimentales antes de ser validadas científicamente. En un mundo dominado por lo técnico, Einstein reivindicaba lo creativo."
    # """
    subtitles = await generar_audio(dialogo, voz, "tmp_audio", nombre)
    locutor = AudioFileClip(f"{TMP_DIR}/tmp_audio.mp3")
    return (subtitles ,locutor.duration)

def video_render(texto: str, nombre: str, duracion: float | None = None ,subtitles :list[dict] = None, bg_is_video=False, number_resources: int = 1, time_out :float = 0):

    size = (720, 1280)
    locutor = AudioFileClip(f"{TMP_DIR}/tmp_audio.mp3").with_effects([afx.MultiplyVolume(1.2)])

    if not duracion:
        duracion = locutor.duration + time_out

    else:
        locutor = locutor.subclipped(0,duracion)
        
    bg_clip = []
    print (f"bg_is_video: {bg_is_video} - number_resources: {number_resources}")
    if bg_is_video:
        time_to_finish = duracion
        for i in range(number_resources):
            video = VideoFileClip(f"{TMP_DIR}/tmp_{i}.mp4").without_audio().resized(new_size=(720, 1280))
            if time_to_finish > video.duration:
                clip = video
            else:
                clip = video.subclipped(0, time_to_finish) #segundos
            clip = clip.with_effects([
                vfx.MultiplyColor(0.9)  # 0 -->black   1< -->bright
                ]).with_start(duracion - time_to_finish)
            bg_clip.append(clip)
            print (f"Added video {i} with duration {clip.duration} - {bg_clip}")
            time_to_finish -= clip.duration
    else:
        clip = ImageClip(f"{TMP_DIR}/tmp.jpg").with_duration(duracion).with_fps(24).resized(size)
        clip = clip.with_effects([
            vfx.MultiplyColor(0.9)  # 0 -->black   1< -->bright
            ])
        bg_clip.append(clip)

    # texto = ("""   \"No puedo cambiar la dirección del viento, pero sí ajustar mis velas para llegar siempre a mi destino.\" """)
    fontsize = 45
    video_w, video_h = bg_clip[0].size
    y_pos = video_h/5 + 100

    delay = 4
    logoFont =f"{STATIC_DIR}/Poesing.ttf"
    logo = (TextClip(
        text="ElPerroDeDiogenes",
        font=logoFont,
        font_size=30,
        stroke_color='black',
        stroke_width = 2,
        color='white'
        # bg_color="black"
    ).with_position(("center" ,20 ))
    .with_duration(duracion - delay)
    .with_start(delay)
    )

    logo2 = (TextClip(
        text="@",
        font=logoFont,
        font_size=30,
        stroke_color='black',
        stroke_width = 2,
        color='#CAB57F',
        text_align="center"
    ).with_position(((video_w-logo.w)/2 -25, 20 ))
    .with_duration(duracion - delay)
    .with_start(delay)
    )

    # Aplicar Fx dinámico
    # clip = zoom_in_effect(clip, 0.04)
    
    # bg_clip = [clip,txt_clip1,txt_clip2,logo,logo2]
    bg_clip = bg_clip + [logo, logo2]

    if subtitles:
        sub_TextClip = []
        """
        sub = {
                                "linea": texto_subtitulo,
                                "inicio_segundos": inicio_segundos,
                                "fin_segundos": fin_segundos,
                                "duracion": duracion
                }
        """
        for sub in subtitles:
            if sub["fin_segundos"] > duracion:
                continue

            # if "special" in sub:
            #     sub_TextClip.append((TextClip(
            #         text=f"{create_inter_line(sub["linea"]).strip()}",
            #         font='RockSalt-Regular.ttf',
            #         font_size=40,  # Tamaño del texto
            #         # stroke_color='black',
            #         # stroke_width = 2,
            #         color='#EDDABE',
            #         size=(500, None),  # Ancho del recuadro de texto, altura automática
            #         margin =(55, 0),
            #         # bg_color="black",
            #         method='label',
            #         interline=-12,
            #         text_align="center"
            #     ).with_position(("center", "center"))).with_duration(sub["duracion"]).with_start(sub["inicio_segundos"]).with_effects([vfx.CrossFadeIn(1),vfx.CrossFadeOut(0.5)])
            #     )
            if "special" in sub:
                sub_TextClip.append((TextClip(
                    text=f'{create_inter_line(sub["linea"]).strip()}',
                    font=f"{STATIC_DIR}/Montserrat-ExtraBold.ttf",
                    font_size=45,  # Tamaño del texto
                    color= "white",  # Color resaltado
                    stroke_color= "blue",
                    stroke_width= 4,
                    size=(500, None),  # Ancho del recuadro de texto, altura automática
                    margin =(55, 0),
                    # bg_color="black",
                    method='label',
                    text_align="center"
                ).with_position(("center", "center"))).with_duration(sub["duracion"]).with_start(sub["inicio_segundos"]).with_effects([vfx.CrossFadeIn(0.1),vfx.CrossFadeOut(0.1)])
                )
                # # clip = clip.fx(lambda c: c.resize(lambda t: 1 + 0.1 * (t < 0.2)))
            else:
                sub_TextClip.append((TextClip(
                    text=sub["linea"],
                    font=f"{STATIC_DIR}/Montserrat-ExtraBold.ttf",
                    font_size= 75,
                    color= "white",  # Color resaltado
                    stroke_color= "blue",
                    stroke_width= 4
                ).with_position(("center", "center"))).with_duration(sub["duracion"]).with_start(sub["inicio_segundos"]))

        clip_final = CompositeVideoClip(bg_clip + sub_TextClip)
    else:
        clip_final = CompositeVideoClip(bg_clip)
    clips = []
    clips.append(clip_final)

    # Unir todos los clips
    video = concatenate_videoclips(clips, method="compose")

    # from PIL import Image
    # # ultimo_frame = video.get_frame(video.duration - 1)
    # ultimo_frame = video.get_frame(video.duration - 0.1)
    # ultimo_frame_uint8 = ultimo_frame.astype(np.uint8)
    # ultimo_frame_img = Image.fromarray(ultimo_frame_uint8)
    # ultimo_frame_img.save(f"{TMP_DIR}/{nombre}_ultimo_frame.png")

    # Exportar video final
    audio = [locutor]

    audio_final = CompositeAudioClip(audio)
    video = video.with_audio(audio_final)

    video.write_videofile(f"{TMP_DIR}/{nombre}.mp4", fps=24, codec="libx264", audio_codec="aac")
    return (nombre,video.duration)
    
def arguments_check(dialogo,nombre,bg_url,time_out,voz,subtitles_by_sentence):
    arguments = {}

    if (dialogo and nombre and bg_url):
            arguments.update({
                "dialogo": dialogo,
                "nombre": nombre
            })
    
    # Agregar time_out si existe
    if time_out:
        try:
            arguments["time_out"] = float(time_out)
        except (ValueError, TypeError):
            arguments["time_out"] = 0.0
    else:
        arguments["time_out"] = 0.0
        
    # Agregar voz si existe
    if voz:
        try:
            arguments["voz"] = voz
        except (ValueError, TypeError):
            arguments["voz"] = None
    else:
        arguments["voz"] = None
            
    if bg_url:
        try:
            import ast
            arguments["bg_url"] = ast.literal_eval(bg_url)
        except (ValueError, TypeError):
            arguments["bg_url"] = []
            
    arguments["subtitles_by_sentence"] = subtitles_by_sentence
    
    return arguments

async def main(argv=None):
    parser = argparse.ArgumentParser(description="Recibe entradas para generar video")
    parser.add_argument("--dialogo", help="diaglogo que sera creado para el video", default='Esto es un test')
    parser.add_argument("--nombre", help="nombre", default='nombre')
    parser.add_argument("--bg_url", help="background url [image or video]", default='https://images.pexels.com/photos/799443/pexels-photo-799443.jpeg?auto=compress&cs=tinysrgb&fit=crop&h=1200&w=800')
    parser.add_argument('--time_out', help="tiempo extra desde el final del dialogo y el fina ldel video", default=0)
    parser.add_argument('--voz', help="voz que se utilizara en el video", default=None)
    parser.add_argument('--subtitles_by_sentence', help="tipo de sub para el video", default=False)

    args = parser.parse_args(argv)

    arguments = arguments_check(args.dialogo,args.nombre,args.bg_url,args.time_out,args.voz,args.subtitles_by_sentence)
    pprint(arguments)

    print(f'\033[95m[Started]\033[0m {arguments["nombre"]}')

    # # duracion = 3  # segundos
    # duracion = None  # segundos

    # bg_is_video = get_bg_resourse("https://videos.pexels.com/video-files/4040354/4040354-hd_720_1280_60fps.mp4")
    # bg_is_video = False
    audio_info = await voice_synthetize(arguments["dialogo"], arguments["nombre"], arguments["voz"])
    subtitles , duration = audio_info
    bg_is_video , number_resources = get_bg_resourse(arguments["bg_url"], duration)
    subtitles = add_sub_a_clip_from_srt(f'{arguments["nombre"]}.srt', arguments["subtitles_by_sentence"])
    video_data = video_render(
        texto = arguments["dialogo"], 
        nombre = arguments["nombre"],
        subtitles = subtitles, 
        bg_is_video = bg_is_video, 
        number_resources = number_resources, 
        time_out = arguments["time_out"]
        )
    # video_render(arguments["dialogo"], arguments["nombre"], duracion)
    print(f"\033[92m[FINISHED]\033[0m {args.nombre}")
    return video_data

def test():
    return "test"

if __name__ == "__main__":
    asyncio.run(main())