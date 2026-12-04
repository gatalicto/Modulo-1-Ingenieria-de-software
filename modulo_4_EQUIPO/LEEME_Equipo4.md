# Equipo 4 · Módulo Capturista — paquete para el equipo

## Contenido

| Archivo | Para qué |
|---|---|
| `modulo_4/` | Código completo (backend FastAPI + frontend React + migración + pruebas). Va en la raíz del repositorio común. |
| `Avance3_Equipo4_Capturista.pdf / .docx` | Documento del Avance 3 |
| `Reporte_Pruebas_Equipo4.pdf / .docx` | Reporte de pruebas (entrega final) |
| `Manual_Tecnico_Equipo4.pdf / .docx` | Manual técnico (entrega final) |
| `Manual_Usuario_Equipo4.pdf / .docx` | Manual de usuario (entrega final) |

## Cómo subirlo al repositorio común

1. Pedir a Manuel (Equipo 1) que agregue los usuarios de GitHub de los 4 integrantes al repo
   `Manuel181850/Modulo-1-Ingenieria-de-software`.
2. Clonar y crear la rama desde `main`:
   ```bash
   git clone https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software
   cd Modulo-1-Ingenieria-de-software
   git checkout -b feature/eq04-capturista
   ```
3. Copiar la carpeta `modulo_4/` a la raíz del repo.
4. Para la coevaluación (10 %), que **cada integrante haga sus propios commits** con su parte:
   - Luis Arturo: `modulo_4/modulo_capturista/app/` (models, routers de evidencias y archivos, services) y la migración
   - Moisés: `modulo_4/modulo_capturista_ui/` y `modulo_4/modulo_capturista/tests/`
   - Héctor: `app/routers/relaciones.py`, `app/services/validacion.py` y `docs/`
   - Juan: `app/seguridad.py`, `app/routers/integracion.py`, `README.md` y la revisión del PR
   ```bash
   git add <archivos de tu parte>
   git commit -m "feat(eq04): <qué agregaste>"
   git push -u origin feature/eq04-capturista
   ```
5. Abrir el Pull Request hacia `main`, pedir revisión a otro integrante y fusionar.

## Probarlo en su computadora

```bash
# Backend
cd modulo_4/modulo_capturista
python -m venv .venv && .venv\Scripts\activate      # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                               # ajustar DATABASE_URL
python -m app.semilla                                # datos ficticios de demo
uvicorn app.main:app --reload --port 8000            # http://localhost:8000/docs
pytest                                               # 75 pruebas

# Frontend (otra terminal)
cd modulo_4/modulo_capturista_ui
npm install
npm run dev                                          # http://localhost:5173
```

Sin PostgreSQL: `set DATABASE_URL=sqlite:///./demo_eq04.db` antes de `python -m app.semilla` y de `uvicorn`.

## Guion de la demostración (2 de diciembre, máx. 10 min)

| Min | Quién | Qué mostrar |
|---|---|---|
| 0–1 | Juan | Objetivo del módulo y con qué equipos se integra |
| 1–2 | Moisés | Casos asignados: solo los del capturista, estatus y última actualización (RF-04.01) |
| 2–4 | Moisés | Nueva evidencia: elegir tipo, formulario dinámico, fuente/herramienta/fecha; mostrar el error con una IP inválida (RF-04.02, 03, 08) |
| 4–5 | Luis Arturo | Subir una imagen, ver su SHA-256 y "Verificar" (RF-04.04) |
| 5–6 | Luis Arturo | Editar con motivo y enseñar la cadena de custodia; dar de baja sin borrar (RF-04.05) |
| 6–7 | Héctor | Relacionar persona → correo → dominio, etiquetas y el grafo (RF-04.06) |
| 7–8 | Héctor | Búsqueda por texto, tipo, etiqueta y fechas (RF-04.07) |
| 8–9 | Juan | Seguridad: entrar como investigador (solo lectura), `/docs` con los endpoints para Eq. 3 y Eq. 8, y `pytest` con 75 pruebas en verde |
| 9–10 | Juan | Pendientes (JWT del Eq. 2, URL de plantillas del Eq. 5) y preguntas |

## Pendientes que dependen de otros equipos

- **Eq. 2:** cuando publiquen el login, poner `AUTH_MODO=jwt` y el `JWT_SECRETO` acordado.
- **Eq. 5:** poner la URL de sus plantillas en `PLANTILLAS_URL`.
- **Eq. 1 / Eq. 3:** avisar en el Comité que `backend/app/models.py` de `main` mapea `bitacora_auditoria`
  con columnas distintas a la migración oficial; el Equipo 4 usa las de la migración.
