# Herramientas de Migración: GitLab a GitHub

Este repositorio contiene los scripts y la documentación necesaria para realizar la migración completa de tu organización desde GitLab hacia GitHub de forma automatizada y estructurada en tres fases principales.

## Fases de la Migración

La migración está dividida lógicamente en tres carpetas:

### [Fase 1: Invitaciones de Usuarios](fase1-invitaciones/README.md)
Scripts diseñados para administradores. Permite enviar invitaciones a la organización de GitHub de forma masiva a través de un archivo CSV y agregar automáticamente a los usuarios a sus respectivos Teams de GitHub con el nivel de acceso base adecuado.

### [Fase 2: Migración de Repositorios](fase2-repositorios/README.md)
Scripts diseñados para administradores. Ejecuta un proceso "todo en uno" que:
1. Crea repositorios privados en GitHub.
2. Clona el historial completo (todas las ramas y tags) desde GitLab usando `--mirror`.
3. Empuja todo el historial a GitHub.
4. Asigna automáticamente los Equipos (Teams) correctos y permisos de acceso a cada repositorio mediante la API de GitHub.

### [Fase 3: Migración de Merge Requests](fase3-merge-requests/README.md)
Script **diseñado para los desarrolladores**. 
Para preservar la autoría real de cada Pull Request, cada desarrollador ejecutará este script localmente. El script se conectará a GitLab, identificará sus propios MRs abiertos, y automáticamente creará los Pull Requests equivalentes en GitHub usando el `gh cli`.

## Cómo usar este repositorio

Si eres **Administrador**:
Revisa primero las guías en `fase1-invitaciones` y luego en `fase2-repositorios`. Asegúrate de tener configurado `gh auth login` y que los permisos base de tu organización estén en `None`.

Si eres **Desarrollador**:
Dirígete directamente a la carpeta `fase3-merge-requests` y sigue la guía paso a paso para migrar tu trabajo en progreso hacia el nuevo entorno de GitHub.
