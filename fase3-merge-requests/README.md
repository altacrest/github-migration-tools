# Guía para Desarrolladores: Migración de Merge Requests a GitHub

¡Bienvenido a GitHub! Como parte de nuestra migración, necesitamos trasladar los **Merge Requests** (MRs) que tenías abiertos (Work In Progress o en revisión) en GitLab hacia nuestra nueva organización en GitHub.

Para conservar tu autoría correcta y no mezclar el trabajo, cada desarrollador ejecutará este pequeño script localmente. 

## Requisitos Previos

Necesitarás tener instaladas dos herramientas en tu computadora. Si usas macOS, la forma más fácil es con Homebrew:

1.  **Python 3**: Para ejecutar el script de migración.
2.  **GitHub CLI (`gh`)**: La herramienta oficial de línea de comandos de GitHub.
    *   Si no lo tienes, instálalo en la terminal: `brew install gh`
    *   Una vez instalado, **debes iniciar sesión**: `gh auth login`
        *   Selecciona "GitHub.com"
        *   Selecciona "HTTPS" o "SSH" según prefieras.
        *   Selecciona "Login with a web browser" y sigue los pasos.

## Paso 1: Generar un Token de GitLab

El script necesita leer tus MRs de GitLab. Para eso, necesitamos un Token:

1.  Entra a GitLab y ve a tus **Preferences** (Preferencias) > **Access Tokens** (Tokens de acceso). (O entra directo a `https://gitlab.com/-/profile/personal_access_tokens`).
2.  Haz clic en **Add new token** (Añadir nuevo token).
3.  Ponle un nombre (ej. "Migracion GitHub").
4.  En los "Scopes" (Permisos), marca únicamente la casilla **`api`** o **`read_api`**.
5.  Haz clic en **Create personal access token**.
6.  **Copia el token** generado. Lo necesitarás en el paso 3.

## Paso 2: Preparar tu repositorio local de GitHub

El script funciona empujando tus ramas actuales hacia GitHub. Para que esto funcione, debes estar dentro de la carpeta del repositorio migrado de GitHub.

1.  Abre tu terminal.
2.  Clona el repositorio de GitHub a tu computadora (o si ya lo tienes, entra a la carpeta):
    ```bash
    git clone https://github.com/altacrest/TU_REPOSITORIO.git
    cd TU_REPOSITORIO
    ```

## Paso 3: Ejecutar el Script de Migración

Teniendo tu terminal abierta **dentro** de la carpeta del repositorio, ejecuta el script de migración apuntando hacia donde se encuentre descargado este repositorio de utilidades:

```bash
# Cambia la ruta según dónde hayas descargado esta carpeta
python3 /ruta/a/github-migration-tools/fase3-merge-requests/migrate_mrs.py
```

**¿Qué pasará?**
1.  El script te pedirá que pegues el **Token de GitLab** que generaste en el Paso 1. Pégalo y presiona Enter. (Nota: por seguridad, a veces al pegar contraseñas/tokens en la terminal no se ve que escribas nada, pero sí está ahí).
2.  El script buscará en GitLab todos los Merge Requests abiertos creados por ti.
3.  Te mostrará un resumen de en qué repositorios están esos MRs.
4.  Verificará que te encuentres en la carpeta correcta y te preguntará si deseas proceder. Escribe `s` para sí.
5.  Creará automáticamente los **Pull Requests** (PRs) en GitHub equivalentes a tus MRs.

¡Felicidades! Tus MRs ahora son Pull Requests en GitHub y puedes continuar tu trabajo.
