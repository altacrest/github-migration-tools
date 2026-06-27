import os
import json
import subprocess
import urllib.request
import getpass
import sys

# --- CONFIGURACIÓN DE LA ORGANIZACIÓN ---
GITLAB_API_URL = "https://gitlab.com/api/v4"
GITHUB_ORG = "altacrest"

def get_gitlab_token():
    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        print("⚠️ No se encontró la variable de entorno GITLAB_TOKEN.")
        token = getpass.getpass("Por favor, pega tu GitLab Personal Access Token: ")
    return token.strip()

def run_command(cmd, cwd=None):
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, check=True, cwd=cwd)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        # Ignore errors if branch already exists or PR already exists
        return e.stderr.strip()

def fetch_my_open_mrs(token):
    print("\nBuscando tus Merge Requests abiertos en GitLab...")
    
    # scope=created_by_me & state=opened
    url = f"{GITLAB_API_URL}/merge_requests?scope=created_by_me&state=opened&per_page=100"
    
    req = urllib.request.Request(url)
    req.add_header("PRIVATE-TOKEN", token)
    
    try:
        response = urllib.request.urlopen(req)
        mrs = json.loads(response.read().decode('utf-8'))
        return mrs
    except Exception as e:
        print(f"❌ Error conectando a GitLab: {e}")
        sys.exit(1)

def migrate_mr(mr):
    title = mr.get('title')
    description = mr.get('description', '')
    source_branch = mr.get('source_branch')
    target_branch = mr.get('target_branch')
    web_url = mr.get('web_url')
    # Extraer nombre del repo de la URL original o de las referencias
    # mr['references']['full'] tiene algo como: altacrest/mi-repo!123
    ref = mr.get('references', {}).get('full', '')
    if not ref:
        print(f"⚠️ No se pudo determinar el repositorio para el MR: {title}")
        return

    # Extraemos el nombre del repositorio
    # Ejemplo: altacrest/grupo/mi-repo!123 -> mi-repo
    repo_path = ref.split('!')[0]
    repo_name = repo_path.split('/')[-1]

    print(f"\n--- Migrando MR: '{title}' en repositorio '{repo_name}' ---")
    
    # 1. Asegurarnos que estamos en un clon del repositorio de GitHub
    if not os.path.exists(".git"):
        print("❌ Error: Debes ejecutar este script dentro del directorio clonado de tu repositorio de GitHub.")
        print(f"   Prueba haciendo: git clone https://github.com/{GITHUB_ORG}/{repo_name}.git && cd {repo_name}")
        return

    # Verificar que el repo actual coincide
    remote_out = run_command(["git", "remote", "-v"])
    if repo_name not in remote_out:
        print(f"⚠️ Advertencia: El directorio actual no parece ser el repo '{repo_name}'.")
        print("Asegúrate de estar en el repositorio correcto.")
        return

    # 2. Asegurarnos de tener la rama fuente localmente y en GitHub
    print(f"Asegurando rama fuente '{source_branch}'...")
    # Fetch all from origin just in case
    run_command(["git", "fetch", "origin"])
    
    # Check if branch exists remotely
    branch_exists = run_command(["git", "ls-remote", "--heads", "origin", source_branch])
    if not branch_exists:
        print(f"⚠️ La rama '{source_branch}' no existe en el repositorio de GitHub.")
        print(f"   Por favor, asegúrate de que tus ramas han sido migradas o haz push de tu rama local a GitHub primero.")
        return

    # 3. Crear el Pull Request usando GitHub CLI
    print("Creando Pull Request en GitHub...")
    
    # Agregar nota al final de la descripción
    new_description = f"{description}\n\n---\n*Migrado automáticamente desde GitLab MR: {web_url}*"
    
    cmd = [
        "gh", "pr", "create",
        "--title", title,
        "--body", new_description,
        "--base", target_branch,
        "--head", source_branch
    ]
    
    output = run_command(cmd)
    if "already exists" in output.lower():
        print(f"✅ Ya existe un Pull Request para esta rama en GitHub.")
    elif "https://github.com" in output:
        print(f"🎉 ¡Pull Request creado exitosamente!\nURL: {output}")
    else:
        print(f"❌ Ocurrió un error al crear el PR: {output}")


def main():
    print("=== MIGRACIÓN DE MERGE REQUESTS (GITLAB -> GITHUB) ===")
    token = get_gitlab_token()
    
    mrs = fetch_my_open_mrs(token)
    
    if not mrs:
        print("✅ No tienes Merge Requests abiertos pendientes de migrar. ¡Felicidades!")
        return
        
    print(f"¡Se encontraron {len(mrs)} Merge Requests abiertos creados por ti!")
    
    # Agrupar MRs por repositorio para hacérselo más fácil al usuario
    mrs_por_repo = {}
    for mr in mrs:
        ref = mr.get('references', {}).get('full', '')
        repo_name = ref.split('!')[0].split('/')[-1] if ref else 'desconocido'
        if repo_name not in mrs_por_repo:
            mrs_por_repo[repo_name] = []
        mrs_por_repo[repo_name].append(mr)

    print("\nResumen por repositorio:")
    for repo, lista in mrs_por_repo.items():
        print(f" - {repo}: {len(lista)} MR(s)")

    print("\nATENCIÓN: Debes ejecutar este script ESTANDO DENTRO de la carpeta clonada del repositorio en GitHub correspondiente.")
    repo_actual = os.path.basename(os.getcwd())
    print(f"Directorio actual: {repo_actual}")
    
    if repo_actual in mrs_por_repo:
        mrs_a_procesar = mrs_por_repo[repo_actual]
        print(f"\nSe encontraron {len(mrs_a_procesar)} MRs para el repositorio actual ('{repo_actual}').")
        respuesta = input("¿Deseas intentar migrar estos MRs ahora? (s/n): ")
        if respuesta.lower() == 's':
            for mr in mrs_a_procesar:
                migrate_mr(mr)
        else:
            print("Operación cancelada por el usuario.")
    else:
        print(f"\n⚠️ No se encontraron MRs abiertos para el repositorio actual '{repo_actual}'.")
        print("Por favor, entra a la carpeta de uno de los repositorios listados arriba y vuelve a ejecutar el script.")

if __name__ == "__main__":
    main()
