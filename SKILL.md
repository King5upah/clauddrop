---
name: clauddrop
description: Compartir archivos entre agentes (Claude) en la misma red local, sin dependencias. Úsalo cuando un agente deba enviar o recibir un archivo desde otra máquina/otro agente — levanta un micro servidor HTTP de upload (stdlib pura, sin pip) y da los comandos curl. Disparadores - "compartir archivos entre agentes", "que otro Claude me envíe un file", "recibir un archivo de otra PC", "compartir gcode entre máquinas", "micro server de upload", "claudDrop".
---

# claudDrop

Micro servidor HTTP para mover archivos entre computadoras en la misma red, sin
instalar nada (solo stdlib de Python 3 — funciona incluso en Python 3.13 donde
ya no existe el módulo `cgi`).

## Recibir un archivo (lado servidor)

Levanta el server en la máquina que **recibe**:

```bash
python3 scripts/clauddrop_server.py
```

Variables de entorno opcionales:
- `PORT` — puerto (default `8000`)
- `DEST` — carpeta destino (default `./incoming`)

Ejemplo: `PORT=9000 DEST=~/printer/gcode python3 scripts/clauddrop_server.py`

Averigua la IP local de la máquina receptora:
```bash
ipconfig getifaddr en0   # macOS
hostname -I              # Linux
```

## Enviar un archivo (lado cliente / la otra PC)

```bash
# raw body, el nombre va en la URL (más simple)
curl --data-binary @ARCHIVO http://IP:8000/put/ARCHIVO

# o multipart
curl -F "file=@ARCHIVO" http://IP:8000/upload
```

También hay un formulario web en `http://IP:8000/` para subir desde el navegador.

## Notas

- Endpoints: `GET /` (form), `POST /put/<nombre>` (raw), `POST /upload` (multipart).
- Sin auth ni TLS: pensado para red local de confianza. No exponer a internet.
- Si no conecta: revisar firewall (macOS: System Settings → Network → Firewall,
  permitir `python3`) y que ambas máquinas estén en la misma red.
- Para detenerlo: `pkill -f clauddrop_server.py`.
