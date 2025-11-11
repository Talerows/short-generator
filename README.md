# Videos Cortos - generator
Este proyecto consiste en la creación de un servicio que permite crear videos de corta duración, generando audio a partir de texto y pegando los respectivos subtítulos.

Las entradas son:
+ configuraciones generales para el video y texto.
+ Recursos visuales (URL de videos o imagenes) para las escenas.

para ver en detalle  los end-points de la app se pueden ver en 

>      localhost:8000/docs

una vez ejecutado el contenedor

la aplicacion esta contenida en una imagen de docker para facil uso
se puede ejecutar con el siguiente comando 

```powershell
docker run -it --rm -p 8000:8000 --name api -v ./shared_data:/app/shared_data fastapi uvicorn script.main:app --host 0.0.0.0
```

`-v ./shared_data:/app/shared_data` es la carpeta donde se guardan los videos internamente en el contenedor si se monta un volumen en una carpeta local los videos podran ser extraidos de forma simple

actualmente tiene soporte para dos idiomas **inglés** y **español** y los subtítulos se puede presentar de dos formas por **frases** o **palabra por palabra**

<figure style="text-align:center;">
  <img src="en.png" alt="ejemplo de video con subtitulos en ingles por palabra" style="width:30%;">
    <img src="es.png" alt="ejemplo de video con subtitulos en ingles por palabra" style="width:30%; margin: 0 20px;">
  <figcaption style="text-align:center;">Figura 1. Ejemplo de video con subtítulos en inglés por palabra y español por frase</figcaption>
</figure>