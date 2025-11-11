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
import requests
import numpy as np
from AudioSelector import selector ,Concepto
from tts import generar_audio, srt_time_to_seconds
import asyncio
import re
from pprint import pprint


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

def add_sub_a_clip_from_srt(ruta_archivo_srt: str, frase: str) -> list[dict]:
    """
    Lee un archivo SRT (asumiendo que cada entrada es una palabra) y genera
    un TextClip animado por cada entrada con sus tiempos exactos.

    Args:
        ruta_archivo_srt (str): Ruta local al archivo de subtítulos (.srt).

    Returns:
        list[TextClip]: Un array con un TextClip por cada entrada SRT.
    """

    obj_sub = []

    try:
        with open(f"../shared_data/{ruta_archivo_srt}", 'r', encoding='utf-8') as f:
            contenido = f.read()
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en la ruta: {ruta_archivo_srt}")
        return []

    # 2. Dividir el contenido en bloques de subtítulos
    # Un bloque típico SRT se separa por líneas vacías.
    bloques_srt = re.split(r'\n\s*\n', contenido.strip())
    # 3. Procesar cada bloque

    frase_array = frase.strip().split(" ")

    inicio_frase = 0
    final_frase = 0
    texto_frase = ""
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

                if int(lineas[0]) > 3 and int(lineas[0]) < len(frase_array) + 4:
                    if int(lineas[0]) == 4:
                        inicio_frase = inicio_segundos
                    texto_frase = texto_frase + " " + texto_subtitulo
                    final_frase = fin_segundos
                    continue
                obj_sub.append(
                    {
                        "linea": texto_subtitulo,
                        "inicio_segundos": inicio_segundos,
                        "fin_segundos": fin_segundos,
                        "duracion": duracion
                    }
                )
                # clip = TextClip(
                #     text=texto_subtitulo.upper(),
                #     font='RockSalt-Regular.ttf',
                #     font_size= 70,
                #     # font= "Arial-Bold",
                #     color= "yellow",  # Color resaltado
                #     stroke_color= "black",
                #     stroke_width= 2
                # )

                # # Asignar tiempo y duración

                # clip = clip.with_position(("center", "bottom")).with_duration(duracion).with_start(inicio_segundos)
                # # clip = clip.fx(lambda c: c.resize(lambda t: 1 + 0.1 * (t < 0.2)))

    # duration_frase = final_frase - inicio_frase

    obj_sub.append(
        {
            "linea": texto_frase,
            "inicio_segundos": inicio_frase,
            "fin_segundos": final_frase,
            "duracion": final_frase - inicio_frase,
            "special": True
        }
    )
    # pprint(obj_sub)
    return obj_sub

def get_bg_resourse(url):
    response = requests.get(url)
    extention = url.split(".")[-1]
    if response.status_code == 200:
        with open(f"../shared_data/tmp.{extention}", "wb") as f:
            f.write(response.content)
    else:
        print(f"Error al descargar: {url}")

    if extention == "mp4":
        return True
    return False

async def voice_synthetize(frase: str, autor: str, nombre: str) -> list[dict]:
    # voz = "es-PY-TaniaNeural"
    voz = "es-CO-SalomeNeural"
    texto_locutor =f"¿sabias que la frase - \"{frase}\" \n fue dicha por {autor}?"
    texto_locutor = """
    "LA IMAGINACÍON ES MÁS IMPORTANTE QUE EL CONOCIMIENTO", fue dicha por Albert Einstein es 1929 - 
    Einstein dijo esta frase en una entrevista para la revista 'Saturday Evening Post', enfatizando el valor de la creatividad en el proceso científico. Aunque el conocimiento es limitado a lo que ya sabemos, la imaginación abre puertas a lo que podría ser descubierto. Esta visión era coherente con sus propios métodos, pues muchas de sus teorías surgieron primero como pensamientos experimentales antes de ser validadas científicamente. En un mundo dominado por lo técnico, Einstein reivindicaba lo creativo."
    """
    subtitles = await generar_audio(texto_locutor, voz, "tmp_audio", nombre)
    return subtitles

def video_render(texto: str, texto2: str, nombre: str,mood , duracion: int | None = None ,subtitles :list[dict] = None, bg_is_video=False):

    clips = []
    size = (720, 1280)
    locutor = AudioFileClip(f"../shared_data/tmp_audio.mp3").with_effects([afx.MultiplyVolume(1.2)])

    if not duracion:
        duracion = locutor.duration
    else:
        locutor = locutor.subclipped(0,duracion)

    cliped_audio = selector(mood, duracion).with_effects([afx.MultiplyVolume(0.2)])

    audio_final = CompositeAudioClip([cliped_audio, locutor])

    if bg_is_video:
        video = VideoFileClip("../shared_data/tmp.mp4").without_audio().resized(new_size=(720, 1280))
        if duracion > video.duration:
            clip = video
        else:
            clip = video.subclipped(0, duracion) #segundos
    else:
        clip = ImageClip("../shared_data/tmp.jpg").with_duration(duracion).with_fps(24).resized(size)

    # texto = ("""   \"No puedo cambiar la dirección del viento, pero sí ajustar mis velas para llegar siempre a mi destino.\" """)
    fontsize = 45
    video_w, video_h = clip.size
    y_pos = video_h/5 + 100

    txt_clip1 = (TextClip(
        text=f"\"{create_inter_line(texto).strip()}\"",
        font='RockSalt-Regular.ttf',
        font_size=40,  # Tamaño del texto
        # stroke_color='black',
        # stroke_width = 2,
        color='#EDDABE',
        size=(500, None),  # Ancho del recuadro de texto, altura automática
        margin =(55, 0),
        # bg_color="black",
        method='label',
        interline=-12,
        text_align="center"
    ).with_position(("center",  "center"))
    .with_duration(duracion - 0.2)
    .with_start(0.2)
    ).with_effects([
    vfx.CrossFadeIn(1)
    ])

    delay = 4
    txt_clip2 = (TextClip(
        text=create_inter_line(texto2.strip(),13),
        font='Rindu Hujan.otf',
        margin =(0, 40),
        font_size=fontsize,
        stroke_color='black',
        stroke_width = 2,
        color='#CAB57F',
        text_align="center"
    ).with_position((230,  video_h/2 + txt_clip1.h/2))
    .with_duration(duracion - delay)
    .with_start(delay)
    )

    logoFont ="Poesing.ttf"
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
    clip = clip.with_effects([
    vfx.MultiplyColor(0.9)  # 0 -->black   1< -->bright
    ])
    # bg_clip = [clip,txt_clip1,txt_clip2,logo,logo2]
    bg_clip = [clip,logo,logo2]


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

            if "special" in sub:
                sub_TextClip.append((TextClip(
                    text=f"\"{create_inter_line(sub["linea"]).strip()}\"",
                    font='RockSalt-Regular.ttf',
                    font_size=40,  # Tamaño del texto
                    # stroke_color='black',
                    # stroke_width = 2,
                    color='#EDDABE',
                    size=(500, None),  # Ancho del recuadro de texto, altura automática
                    margin =(55, 0),
                    # bg_color="black",
                    method='label',
                    interline=-12,
                    text_align="center"
                ).with_position(("center", "center"))).with_duration(sub["duracion"]).with_start(sub["inicio_segundos"]).with_effects([vfx.CrossFadeIn(1),vfx.CrossFadeOut(0.5)])
                )

            else:
                sub_TextClip.append((TextClip(
                    text=sub["linea"],
                    font='Montserrat-ExtraBold.ttf',
                    font_size= 75,
                    color= "white",  # Color resaltado
                    stroke_color= "blue",
                    stroke_width= 4
                ).with_position(("center", "center"))).with_duration(sub["duracion"]).with_start(sub["inicio_segundos"]))

        clip_final = CompositeVideoClip(bg_clip + sub_TextClip)
    else:
        clip_final = CompositeVideoClip(bg_clip)

    clips.append(clip_final)

    # Unir todos los clips
    video = concatenate_videoclips(clips, method="compose")

    from PIL import Image
    # ultimo_frame = video.get_frame(video.duration - 1)
    ultimo_frame = video.get_frame(4)
    ultimo_frame_uint8 = ultimo_frame.astype(np.uint8)
    ultimo_frame_img = Image.fromarray(ultimo_frame_uint8)
    ultimo_frame_img.save(f"../shared_data/{nombre}_ultimo_frame.png")

    # Exportar video final

    # video = video.with_audio(audio_final)

    # video.write_videofile(f"../shared_data/{nombre}.mp4", fps=24, codec="libx264", audio_codec="aac")

def arguments_check(texto1,texto2,nombre,bg_url,isWin,mood):
    try:
        mood = Concepto(mood.strip().lower())
        # print (mood)
    except ValueError:
        mood = None

    if isWin:
        IMAGEMAGICK_BINARY = r"C:\Users\admin\Documents\Docker\python-app\tools\ImageMagick\magick.exe"
    else:
        IMAGEMAGICK_BINARY = "/usr/bin/magick"

    if(texto1,texto2,nombre,bg_url):
        arguments = {
            "texto1": texto1,
            "texto2": texto2,
            "nombre": nombre,
            "bg_url": bg_url
        }
    arguments["mood"] = mood
    return arguments

async def main():
    parser = argparse.ArgumentParser(description="Recibe tres entradas de texto.")
    parser.add_argument("--texto1", help="frase", default='Esto es un test')
    parser.add_argument("--texto2", help="autor", default='-Imaginario-')
    parser.add_argument("--nombre", help="nombre", default='nombre')
    parser.add_argument("--bg_url", help="background url [image or video]", default='https://images.pexels.com/photos/799443/pexels-photo-799443.jpeg?auto=compress&cs=tinysrgb&fit=crop&h=1200&w=800')
    parser.add_argument('--isWin', action='store_true', help='Activa modo windows')
    parser.add_argument('--mood', help="mood de la frase", default='Rage')

    args = parser.parse_args()

    arguments = arguments_check(args.texto1,args.texto2,args.nombre,args.bg_url,args.isWin,args.mood)

    print(f"\033[95m[Started]\033[0m {arguments["nombre"]}")

    # duracion = 3  # segundos
    duracion = None  # segundos

    # bg_is_video = get_bg_resourse(arguments["bg_url"])
    # bg_is_video = get_bg_resourse("https://videos.pexels.com/video-files/4040354/4040354-hd_720_1280_60fps.mp4")
    # bg_is_video = False
    # await voice_synthetize(arguments["texto1"], arguments["texto2"], arguments["nombre"])
    # subtitles = add_sub_a_clip_from_srt(f'{arguments["nombre"]}.srt', f'{arguments["texto1"]}')
    # video_render(arguments["texto1"], arguments["texto2"], arguments["nombre"], arguments["mood"], duracion, subtitles, bg_is_video)
    video_render(arguments["texto1"], arguments["texto2"], arguments["nombre"], arguments["mood"], duracion)
    print(f"\033[92m[FINISHED]\033[0m {args.nombre}")

if __name__ == "__main__":
    asyncio.run(main())