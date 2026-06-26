# Fase 1: Invitaciones de Usuarios

Este script permite enviar invitaciones masivas a usuarios para unirse a la organización en GitHub, y opcionalmente agregarlos a equipos específicos al momento de la invitación.

## Requisitos Previos

1.  **GitHub CLI (`gh`)**: Debes tener instalado y configurado el GitHub CLI en tu máquina.
    *   Instalación (macOS): `brew install gh`
    *   Autenticación: `gh auth login` (Asegúrate de loguearte con una cuenta que tenga permisos de Administrador en la organización).
2.  **Python 3**: Instalado en tu máquina local.
3.  **Configuración de Seguridad en GitHub**: ANTES de correr este script, asegúrate de que los "Base Permissions" (Permisos Base) de la organización en GitHub estén en **None**. Esto garantiza que los usuarios no tengan acceso a ningún repositorio hasta ser asignados a un Team.

## Formato del Archivo CSV

El script espera un archivo CSV con las siguientes cabeceras:

*   `email`: (Requerido) El correo del usuario.
*   `role`: (Opcional) El rol en la organización. Para casi todos los casos debe ser `direct_member`.
*   `teams` o `team_ids`: (Opcional) Los identificadores o IDs de los equipos separados por comas y entre comillas si son varios.

Puedes ver un ejemplo en `example_users.csv`.

## Ejecución

Para ejecutar el script, abre tu terminal y usa el siguiente comando:

```bash
python3 invite_users.py ruta/a/tu/archivo.csv
```

## Consideraciones
- Si cambiaste el nombre de la organización, recuerda editar la variable `ORG_NAME` dentro del script `invite_users.py`.
