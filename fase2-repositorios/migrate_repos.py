import csv
import subprocess
import json
import sys
import argparse
import os
import shutil
import getpass
# Configuración de la Organización en GitHub
GITHUB_ORG = "altacrest" 
REPORT_FILE = "large_files_removed_report.txt"

def get_gitlab_token():
    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        print("⚠️ No se encontró la variable de entorno GITLAB_TOKEN.")
        token = getpass.getpass("Por favor, pega tu GitLab Personal Access Token para clonar sin prompts: ")
    return token.strip()

def run_command(cmd, cwd=None):
    """Ejecuta un comando en la terminal y maneja errores."""
    print(f"Ejecutando: {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, check=True, cwd=cwd)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"❌ Error ejecutando comando:")
        print(e.stderr)
        return None

def check_dependencies():
    """Verifica que las herramientas necesarias estén instaladas."""
    if shutil.which("git-filter-repo") is None:
        print("❌ Error: 'git-filter-repo' no está instalado.")
        print("Por favor instálalo ejecutando: brew install git-filter-repo")
        sys.exit(1)

def identify_large_files(temp_dir, github_repo_name):
    """Busca archivos mayores a 50MB en el historial y los guarda en un reporte."""
    cmd_rev_list = ["git", "rev-list", "--objects", "--all"]
    proc1 = subprocess.Popen(cmd_rev_list, stdout=subprocess.PIPE, cwd=temp_dir)
    
    cmd_cat_file = ["git", "cat-file", "--batch-check=%(objecttype) %(objectname) %(objectsize) %(rest)"]
    proc2 = subprocess.Popen(cmd_cat_file, stdin=proc1.stdout, stdout=subprocess.PIPE, universal_newlines=True, cwd=temp_dir)
    proc1.stdout.close()
    
    output, _ = proc2.communicate()
    
    large_files = set()
    limit = 50 * 1024 * 1024 # 50 MB
    for line in output.splitlines():
        if line.startswith("blob"):
            parts = line.split(maxsplit=3)
            if len(parts) >= 4:
                try:
                    size = int(parts[2])
                    path = parts[3]
                    if size > limit:
                        large_files.add(f"{path} ({size / 1024 / 1024:.2f} MB)")
                except ValueError:
                    pass
    
    if large_files:
        with open(REPORT_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n--- Repositorio: {github_repo_name} ---\n")
            for lf in sorted(large_files):
                f.write(f"- {lf}\n")
        print(f"⚠️ Se documentaron {len(large_files)} archivos >50MB en {REPORT_FILE}")

def fix_case_insensitive_refs(temp_dir):
    """Detecta y renombra ramas/tags que solo difieren en mayúsculas/minúsculas (ej. UOM_pick vs uom_pick).
    Esto es necesario porque macOS no distingue mayúsculas en el disco y git-filter-repo crashea."""
    cmd = ["git", "for-each-ref", "--format=%(refname)"]
    output = run_command(cmd, cwd=temp_dir)
    if not output:
        return
        
    refs = output.splitlines()
    seen_lower = {}
    for ref in refs:
        ref_lower = ref.lower()
        if ref_lower in seen_lower:
            clash_ref = ref
            original_ref = seen_lower[ref_lower]
            print(f"⚠️ Conflicto de mayúsculas detectado en Git: '{original_ref}' choca con '{clash_ref}'.")
            
            # Renombramos la referencia conflictiva
            new_ref_name = clash_ref + "_renombrado_por_conflicto_mac"
            print(f"Renombrando '{clash_ref}' a '{new_ref_name}'...")
            
            run_command(["git", "update-ref", new_ref_name, clash_ref], cwd=temp_dir)
            run_command(["git", "update-ref", "-d", clash_ref], cwd=temp_dir)
        else:
            seen_lower[ref_lower] = ref

def create_github_repo(repo_name):
    """Crea un repositorio privado en GitHub."""
    print(f"\n--- Creando repositorio {repo_name} en GitHub ---")
    cmd = [
        "gh", "repo", "create", f"{GITHUB_ORG}/{repo_name}",
        "--private",
        "--description", f"Migrated from GitLab"
    ]
    # Si el repo ya existe, gh CLI fallará, lo cual podemos ignorar o manejar
    output = run_command(cmd)
    if output is not None:
        print(f"✅ Repositorio {repo_name} creado exitosamente.")
    else:
        print(f"⚠️ El repositorio {repo_name} podría ya existir, continuando de todos modos...")

def assign_team_to_repo(repo_name, team_slug, permission):
    """Asigna un Team a un repositorio en GitHub usando la API."""
    print(f"Asignando equipo '{team_slug}' al repo '{repo_name}' (Permiso: {permission})...")
    cmd = [
        "gh", "api",
        "--method", "PUT",
        "-H", "Accept: application/vnd.github+json",
        f"/orgs/{GITHUB_ORG}/teams/{team_slug}/repos/{GITHUB_ORG}/{repo_name}",
        "-f", f"permission={permission}"
    ]
    output = run_command(cmd)
    if output is not None:
        print(f"✅ Equipo '{team_slug}' asignado con éxito.")

def process_teams(repo_name, teams_str):
    """Procesa el string de equipos del CSV y los asigna.
    Formato esperado: 'equipo1:push, equipo2:pull'
    """
    if not teams_str:
        return
        
    teams = [t.strip() for t in teams_str.split(',') if t.strip()]
    for team_entry in teams:
        parts = team_entry.split(':')
        team_slug = parts[0].strip()
        permission = parts[1].strip() if len(parts) > 1 else "pull"
        assign_team_to_repo(repo_name, team_slug, permission)

def migrate_repo(gitlab_url, github_repo_name, teams_str, token):
    """Clona desde GitLab y empuja a GitHub (Mirror)."""
    temp_dir = f"{github_repo_name}.git"
    
    # 1. Crear el repo en GitHub primero
    create_github_repo(github_repo_name)
    
    # 2. Clonar como mirror desde GitLab
    print(f"\n--- Clonando {gitlab_url} (Mirror) ---")
    if os.path.exists(temp_dir):
        print(f"Limpiando directorio temporal anterior {temp_dir}...")
        shutil.rmtree(temp_dir)
        
    if gitlab_url.startswith("https://") and "oauth2:" not in gitlab_url:
        auth_url = gitlab_url.replace("https://", f"https://oauth2:{token}@")
    else:
        auth_url = gitlab_url
        
    clone_cmd = ["git", "clone", "--mirror", auth_url, temp_dir]
    if run_command(clone_cmd) is None:
        print(f"❌ Abortando migración para {github_repo_name} por fallo en la clonación.")
        return

    # Extraer la rama por defecto original (master, main, develop, etc.)
    default_branch = run_command(["git", "symbolic-ref", "--short", "HEAD"], cwd=temp_dir)
    if default_branch:
        print(f"📌 Rama por defecto detectada en GitLab: {default_branch}")

    # 2.5 Limpiar archivos gigantes
    print(f"\n--- Limpiando archivos gigantes (>50MB) del historial de {github_repo_name} ---")
    
    # Reportar antes de borrar
    identify_large_files(temp_dir, github_repo_name)
    
    # Arreglar problema de macOS con ramas de igual nombre pero distinta mayúscula
    fix_case_insensitive_refs(temp_dir)
    
    # git-filter-repo elimina remotos y reescribe el historial limpiando basura
    filter_cmd = ["git", "filter-repo", "--strip-blobs-bigger-than", "50M"]
    if run_command(filter_cmd, cwd=temp_dir) is None:
        print(f"⚠️ Advertencia: No se pudo ejecutar git filter-repo o no hubo nada que limpiar.")

    # 3. Hacer push mirror a GitHub
    print(f"\n--- Empujando a GitHub {GITHUB_ORG}/{github_repo_name} (Mirror) ---")
    github_url = f"https://github.com/{GITHUB_ORG}/{github_repo_name}.git"
    push_cmd = ["git", "push", "--mirror", github_url]
    if run_command(push_cmd, cwd=temp_dir) is None:
        print(f"❌ Fallo al hacer push a GitHub para {github_repo_name}.")
    else:
        print(f"✅ Código migrado exitosamente a {github_repo_name}.")
        
        # 3.5 Restaurar rama por defecto
        if default_branch:
            print(f"\n--- Configurando '{default_branch}' como rama por defecto en GitHub ---")
            patch_cmd = [
                "gh", "api",
                "--method", "PATCH",
                "-H", "Accept: application/vnd.github+json",
                f"/repos/{GITHUB_ORG}/{github_repo_name}",
                "-f", f"default_branch={default_branch}"
            ]
            if run_command(patch_cmd) is not None:
                print(f"✅ Rama por defecto actualizada a {default_branch}.")
        
    # 4. Asignar Teams
    print(f"\n--- Asignando Teams a {github_repo_name} ---")
    process_teams(github_repo_name, teams_str)

    # 5. Limpieza local
    print(f"Limpiando carpeta temporal {temp_dir}...")
    shutil.rmtree(temp_dir)
    print(f"🎉 Migración de {github_repo_name} completada.\n")

def main():
    check_dependencies()
    
    parser = argparse.ArgumentParser(description="Migración masiva GitLab a GitHub con asignación de Teams.")
    parser.add_argument("csv_file", help="Ruta al archivo CSV con los repositorios")
    args = parser.parse_args()

    token = get_gitlab_token()

    if not os.path.isfile(args.csv_file):
        print(f"Error: No se encontró el archivo '{args.csv_file}'")
        return

    with open(args.csv_file, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            gitlab_url = row.get('gitlab_url', '').strip()
            github_repo_name = row.get('github_repo_name', '').strip()
            teams_str = row.get('teams', '').strip()

            if not gitlab_url or not github_repo_name:
                print(f"⚠️ Saltando fila incompleta: {row}")
                continue
            
            migrate_repo(gitlab_url, github_repo_name, teams_str, token)

if __name__ == "__main__":
    main()
