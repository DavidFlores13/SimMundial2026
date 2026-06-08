# SimMundial2026

Proyecto de API para simular la fase de grupos del Mundial 2026 con `FastAPI` y `SQLite`.

## Resumen

- CRUD de equipos, grupos y partidos
- Simulación automática de resultados
- Tabla de posiciones por grupo
- Clasificados: `primeros_lugares`, `segundos_lugares` y `mejores_terceros`
- Documentación automática en `/docs`
- Base real en `SQLite` con tablas inicializadas automáticamente al iniciar

## Requisitos

- Python 3.11 o superior
- `pip`

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
uvicorn app.main:app --reload
```

La base de datos se guarda en `simmundial2026.db`.
Los `GET /groups` y `GET /groups/{group_id}` muestran tanto `team_ids` como los datos básicos de cada selección.

## Reconstruir grupos

Usa `POST /rebuild-groups` para reconstruir los 12 grupos y los 72 partidos usando las 48 selecciones ya cargadas.
La API expone `codigo_pais` y `codigo_grupo`; por compatibilidad, también acepta `country_code` y `code`.

## Flujo recomendado

1. Levanta la API.
2. Abre `/docs`.
3. Ejecuta `POST /rebuild-groups` solo si quieres rehacer grupos y partidos desde cero.
4. Ejecuta `POST /simulation/groups`.
5. Revisa `GET /classification/qualified` y `GET /groups/{group_id}/standings`.

## Endpoints principales

### Equipos

- `POST /teams`
- `GET /teams`
- `GET /teams/{team_id}`
- `PUT /teams/{team_id}`
- `DELETE /teams/{team_id}`

### Grupos

- `POST /groups`
- `GET /groups`
- `GET /groups/{group_id}`
- `PUT /groups/{group_id}`
- `DELETE /groups/{group_id}`

### Partidos

- `POST /matches`
- `GET /matches`
- `GET /matches/{match_id}`
- `PUT /matches/{match_id}`
- `DELETE /matches/{match_id}`

### Simulación y clasificación

- `POST /rebuild-groups`
- `POST /simulation/groups`
- `POST /groups/{group_id}/simulate`
- `GET /groups/{group_id}/standings`
- `GET /standings`
- `GET /classification/qualified`

## Ejemplos

### Crear equipo

```bash
curl -X POST http://127.0.0.1:8000/teams ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Mexico\",\"codigo_pais\":\"MEX\"}"
```

### Crear grupo

```bash
curl -X POST http://127.0.0.1:8000/groups ^
  -H "Content-Type: application/json" ^
  -d "{\"codigo_grupo\":\"A\",\"name\":\"Grupo A\",\"team_ids\":[1,2,3,4]}"
```

### Simular fase de grupos

```bash
curl -X POST http://127.0.0.1:8000/simulation/groups
```

### Ver clasificados

```bash
curl http://127.0.0.1:8000/classification/qualified
```

## Formato de respuesta

La API responde con mensajes en español y usa estas claves principales:

- `codigo_pais`
- `codigo_grupo`
- `primeros_lugares`
- `segundos_lugares`
- `mejores_terceros`

## Evidencia sugerida

- Capturas de `/docs`
- Capturas de pruebas en Postman
- Repositorio en GitHub con el código final

## Postman

Importa los archivos `postman/SimMundial2026.postman_collection.json` y `postman/SimMundial2026.postman_environment.json` para probar la API con valores listos para usar.
