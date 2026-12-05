# Modulo-1-Ingenieria-de-software
# Plataforma UDINT

## Arranque rápido con Docker
1. Levantar servicios: `docker compose up --build`
2. Reiniciar base de datos desde cero (tras nuevas migraciones): `docker compose down -v && docker compose up --build`

## URLs locales
- Frontend unificado: http://localhost:5173
- Backend API (Swagger): http://localhost:8000/docs
- PostgreSQL (pgvector): localhost:5432

## Reglas de contribución
- Crear rama `feature/eqXX-<tarea>` desde `main` y abrir Pull Request.
- Vistas frontend dentro de `frontend/src/modules/<modulo>/`.
- Migraciones SQL en la raíz con formato `V<AAAAMMDDHHMM>__eqXX_<nombre>.sql`.
Documentos y código del proyecto final UDINT.

- `backend/`: API de casos.
- `skill-alexa/`: skill de voz del equipo 11. Ver `skill-alexa/README.md`.
