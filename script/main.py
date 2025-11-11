from fastapi import FastAPI, HTTPException, status, UploadFile, File, BackgroundTasks , Path
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional
from pprint import pprint
import json, uuid
import os
from . import atlas
from . import app3
from . import assambly
from .audio_selector import return_mood_list
from .tts import listar_voces_espanol ,listar_voces_ingles

SHARED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..","shared_data"))
app = FastAPI(title="crear-shorts-API", version="1.0.0")

# --- Modelos de datos ---

class Config(BaseModel):
    """La configuracion general para la creación del Short."""
    nombre: str
    mood: Optional[str] = Field(default=None, description="Estado de ánimo opcional")
    voz: Optional[str] = Field(default=None, description="Estado de ánimo opcional")
    subtitles_by_sentence: Optional[bool] = Field(default=None, description="por defecto se genera subtitulos por palabra")

class Scene(BaseModel):
    """La configuracion individual de cada escena para la creación del Short."""
    dialogo: str
    bg_url: List[str]
    time_out: Optional[float] = Field(default=None, description="Tiempo de espera opcional")

class RequestData(BaseModel):
    """El cuerpo completo de la solicitud para la creación del Short."""
    config: Config = Field(description="Configuración global del Short.")
    scenes: List[Scene] = Field(description="Lista de escenas que componen el Short.")

# --- Endpoint principal ---

def _assambly_wrapper(data_dict: dict):
    """
    Wrapper síncrono que llama a la función de procesamiento.
    Aquí puedes actualizar el estado en atlas (por ejemplo 'processing' -> 'done'/'error').
    """
    try:
        assambly.main_from_dict(data_dict)
        # atlas.update_atlas_status(data_dict["config"]["nombre"], "done")  # ejemplo: implementar update_status en atlas
    except Exception as e:
        atlas.update_atlas_status(data_dict["config"]["nombre"], "error", f"{e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"{e}",
            headers={"X-Error": "Internal processing error"},
        )

@app.post(
    "/create_short/",
    status_code=status.HTTP_202_ACCEPTED, # Usa 202 para tareas en segundo plano
    summary="Crear un Short y procesarlo en segundo plano" # Título breve
)
def procesar_datos(data: RequestData, background_tasks: BackgroundTasks):
    """
    **Inicia la creación y el procesamiento de un nuevo Short de video.**

    La función valida que el `nombre` en la configuración sea único. Si es válido, 
    registra el nuevo Short y añade la tarea de ensamblaje (`_assambly_wrapper`) 
    a las tareas de fondo.

    Dado que el procesamiento del video puede llevar tiempo, esta API responde 
    inmediatamente con un código **202 Accepted**, indicando que la solicitud 
    ha sido aceptada para su procesamiento posterior.
    """
    data_dict = data.model_dump()
    id_value = uuid.uuid4()
    validate = atlas.add_atlas(id_value, data.config.nombre)
    
    if not validate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El nombre '{data.config.nombre}' ya existe. Elija otro nombre.",
            headers={"X-Error": "Name already exists"},
        )
    
    data_dict["uuid"] = str(id_value)
    # pprint (data_dict)
    background_tasks.add_task(_assambly_wrapper, data_dict)
    return atlas.return_atlas_obj(data.config.nombre)
    
@app.get(
    "/status/{name_value}",
    summary="Obtener el estado actual de un Short registrado",
    status_code=status.HTTP_200_OK
)
def get_atlas_status(name_value: str = Path(
        ...,
        title="Nombre del Short",
        description="El nombre único (atlas) del Short cuyo estado se desea consultar."
        )
    ):
    """
    **Consulta el estado actual de procesamiento y los metadatos de un Short (video) previamente registrado.**

    Si el Short existe, devuelve su UUID, el estado de procesamiento (e.g., 'PROCESANDO', 'COMPLETADO') 
    y la ruta local de almacenamiento si ya está disponible.

    ### Respuestas:
    - **200 OK:** Éxito al encontrar y devolver los metadatos del Short.
    - **404 NOT FOUND:** El nombre del Short proporcionado no está registrado en el sistema.
    """
    atlas_obj = atlas.return_atlas_obj(name_value)
    if atlas_obj is not None:
        return {
            "nombre": name_value,
            "uuid": atlas_obj.get("uuid"),
            "status": atlas_obj.get("status"),
            "local_path": atlas_obj.get("local_path", None)
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El nombre '{name_value}' no existe esta registrado",
            headers={"X-Error": "Value not found"},
        )
        
@app.get("/video/{video_name}",
    summary="Descargar un Short de video por su nombre de archivo",
    response_description="El video binario solicitado (media/mp4).",
    status_code=status.HTTP_200_OK)
async def get_video(video_name: str = Path(
        ...,
        title="Nombre del Video",
        description="Nombre completo del archivo de video, incluyendo la extensión (e.g., 'mi_short_verano.mp4')."
    )
    ):
    """
    **Permite la descarga directa de un archivo de video (Short) completo.**

    La función busca el archivo especificado por `video_name` dentro del directorio 
    compartido (`SHARED_DIR`). Si el archivo existe, se devuelve como una respuesta 
    de tipo `video/mp4` con el nombre de archivo original, iniciando la descarga 
    en el navegador.

    ### Respuestas:
    - **200 OK:** Éxito al encontrar el archivo y se inicia el streaming/descarga.
    - **404 NOT FOUND:** El archivo de video con el nombre especificado no se encuentra 
      en la ubicación de almacenamiento configurada.
    """
    # Define video directory path
    video_path = os.path.join(SHARED_DIR, video_name)
    print(f"Requested video path: {video_path}")
    # Check if file exists
    if not os.path.isfile(video_path):
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Return video file with proper media type
    return FileResponse(
        path=video_path,
        media_type="video/mp4",
        filename=video_name
    )

@app.get("/return_mood_list/")
def get_atlas_status():
    """Devuelve una lista de los estados de ánimo disponibles, para seleccionar la musica de fondo."""
    return return_mood_list()

@app.get("/listar_voces_espanol/")
async def get_atlas_status():
    """Devuelve una lista de las voces de TTS disponibles en español."""
    return await listar_voces_espanol()

@app.get("/listar_voces_ingles/")
async def get_atlas_status():
    """Devuelve una lista de las voces de TTS disponibles en ingles."""
    return await listar_voces_ingles()

# @app.post("/upload/")
# async def upload_file(file: UploadFile = File(...)):
#     # Validate file type
#     allowed_types = ["video/mp4", "audio/mpeg", "audio/mp3"]
#     if file.content_type not in allowed_types:
#         raise HTTPException(400, f"File type not allowed. Must be: {allowed_types}")
    
#     try:
#         # Create upload directory if it doesn't exist
#         upload_dir = os.path.join(os.getcwd(), "uploads")
#         os.makedirs(upload_dir, exist_ok=True)
        
#         # Save file
#         file_path = os.path.join(upload_dir, file.filename)
#         with open(file_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)
            
#         return JSONResponse({
#             "filename": file.filename,
#             "content_type": file.content_type,
#             "file_path": file_path
#         })
        
#     except Exception as e:
#         raise HTTPException(500, f"Error uploading file: {str(e)}")
#     finally:
#         file.file.close()
    
    
"""    

docker run -it --rm -p 8000:8000 --name api -v .:/app/script -v../shared_data:/app/shared_data fastapi uvicorn script.main:app --host 0.0.0.0 --reload

"""