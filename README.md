# claudDrop

Micro servidor HTTP para **compartir archivos entre agentes (Claude) en la misma
red local**, sin instalar nada — solo la librería estándar de Python 3 (funciona
incluso en Python 3.13, donde ya no existe el módulo `cgi`).

Pensado para que un agente en una máquina pueda enviar/recibir archivos
(gcode, modelos, logs, lo que sea) de un agente en otra máquina, con un solo
comando `curl` y cero dependencias.

## Uso rápido

**Máquina que recibe:**
```bash
python3 scripts/clauddrop_server.py
# escucha en 0.0.0.0:8000, guarda en ./incoming
```

Averigua su IP local: `ipconfig getifaddr en0` (macOS) o `hostname -I` (Linux).

**Máquina que envía (la otra PC / el otro agente):**
```bash
curl --data-binary @ARCHIVO http://IP:8000/put/ARCHIVO   # raw, simple
curl -F "file=@ARCHIVO"      http://IP:8000/upload         # multipart
```

O abre `http://IP:8000/` en el navegador para subir con un formulario.

## Configuración

| Variable | Default     | Descripción            |
|----------|-------------|------------------------|
| `PORT`   | `8000`      | Puerto de escucha      |
| `DEST`   | `./incoming`| Carpeta destino        |

```bash
PORT=9000 DEST=~/printer/gcode python3 scripts/clauddrop_server.py
```

## Endpoints

- `GET /` — formulario web de subida
- `POST /put/<nombre>` — guarda el body crudo como `<nombre>`
- `POST /upload` — multipart/form-data, campo `file`

## Seguridad

Sin auth ni TLS: diseñado para una **red local de confianza**. No exponer a
internet. Si no conecta, revisa el firewall (macOS: System Settings → Network →
Firewall, permitir `python3`) y que ambas máquinas estén en la misma red.

## Como skill de Claude Code

Este repo es un skill de Claude Code. Clónalo en `~/.claude/skills/clauddrop/`
y los agentes lo invocarán automáticamente cuando necesiten compartir un archivo
entre máquinas.
