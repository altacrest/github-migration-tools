# Fase 2: Migración de Repositorios

Este script consolida el proceso de migración de repositorios. Lee un archivo CSV, y por cada repositorio hace lo siguiente:

1.  Crea un nuevo repositorio privado en tu organización de GitHub (`gh repo create`).
2.  Clona desde GitLab localmente de forma "espejo" (`git clone --mirror`).
3.  Empuja este clon a GitHub de forma "espejo" (`git push --mirror`), conservando así el historial, todas las ramas y todas las etiquetas (tags).
4.  Asigna los Equipos (Teams) con los niveles de permisos especificados usando la API de GitHub.
5.  Elimina la copia temporal de la máquina local.

## Requisitos Previos

1.  **GitHub CLI (`gh`)**: Instalado y logueado como administrador (`gh auth login`).
2.  **Git**: Instalado y configurado para acceder a los repositorios de GitLab (ya sea por SSH o token/PAT en cache).
3.  **Python 3**: Instalado en tu máquina local.

## Formato del Archivo CSV

El script espera un archivo CSV con las siguientes cabeceras:

*   `gitlab_url`: La URL completa para clonar desde GitLab (ej. `https://gitlab.com/mi-org/frontend.git`).
*   `github_repo_name`: El nombre que le darás al repositorio dentro de la organización en GitHub (ej. `frontend-web`).
*   `teams`: Los identificadores (slugs) de tus equipos y sus permisos, separados por comas y usando el formato `team-slug:permiso`. (Permisos válidos: `pull`, `triage`, `push`, `maintain`, `admin`).

Puedes ver un ejemplo en `example_repos.csv`.

## Ejecución

Abre tu terminal y ejecuta:

```bash
python3 migrate_repos.py ruta/a/tu/archivo.csv
```
