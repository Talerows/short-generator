import re 
import os

def seconds_to_srt_format_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

def srt_time_to_seconds(time_str: str) -> float:
    """Convierte un tiempo de formato SRT (HH:MM:SS.ms) a segundos."""
    try:
        parts = re.split(r'[:.]', time_str)
        if len(parts) == 4:
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = int(parts[2])
            milliseconds = int(parts[3])
            return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000
    except Exception as e:
        print (f"srt error: {e}")
        return 0.0
    
def blend_srt_files(videos_data:list, output_file):
    counter = 0
    duration = 0.0
    with open(f"../shared_data/{output_file}.srt", "w", encoding="utf-8") as of:
        # of.write("Texto nuevo\n")
        for i, data in enumerate(videos_data):
            name, video_duration = data
            
            try:
                with open(f"../shared_data/{name}.srt", 'r', encoding='utf-8') as f:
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
                    lineas[1] = f"{format_time(inicio_segundos)} --> {format_time(fin_segundos)}"
                                            
                    of.write('\n'.join(lineas) + '\n\n')
                    counter += 1
            duration += video_duration 

def increment_srt_times(input_path, output_path, increment_seconds):
    """
    Incrementa todos los tiempos de un archivo SRT en 'increment_seconds' segundos.
    Guarda el resultado en 'output_path'.
    """
    with open(input_path, "r", encoding="utf-8") as f:
        contenido = f.read()

    bloques_srt = re.split(r'\n\s*\n', contenido.strip())
    nuevos_bloques = []
    for bloque in bloques_srt:
        lineas = bloque.split('\n')
        if len(lineas) >= 3:
            linea_tiempos = lineas[1].strip()
            match_tiempos = re.match(r'(\d{2}:\d{2}:\d{2}.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}.\d{3})', linea_tiempos)
            if match_tiempos:
                start_time_str, end_time_str = match_tiempos.groups()
                inicio_segundos = srt_time_to_seconds(start_time_str) + increment_seconds
                fin_segundos = srt_time_to_seconds(end_time_str) + increment_seconds
                lineas[1] = f"{seconds_to_srt_format_time(inicio_segundos)} --> {seconds_to_srt_format_time(fin_segundos)}"
        nuevos_bloques.append('\n'.join(lineas))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write('\n\n'.join(nuevos_bloques) + '\n')
        print(os.path.abspath(output_path))
    return os.path.abspath(output_path)