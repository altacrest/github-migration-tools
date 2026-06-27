import csv
import os
import sys
import getpass
import urllib.request
import urllib.parse
import urllib.error

def get_gitlab_token():
    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        print("⚠️ No se encontró la variable de entorno GITLAB_TOKEN.")
        token = getpass.getpass("Por favor, pega tu GitLab Personal Access Token: ")
    return token.strip()

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 archive_gitlab_repos.py <ruta_al_csv>")
        sys.exit(1)
        
    csv_file = sys.argv[1]
    
    if not os.path.isfile(csv_file):
        print(f"❌ Error: No se encontró el archivo '{csv_file}'")
        sys.exit(1)
        
    token = get_gitlab_token()
    
    print("\n🚀 Iniciando el proceso de archivado de repositorios en GitLab...\n")
    
    with open(csv_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            gitlab_url = row.get("gitlab_url", "").strip()
            if not gitlab_url:
                continue
                
            # Extraer la ruta del proyecto (ej: altacrest/mobile_apps/pro)
            path = gitlab_url.replace("https://gitlab.com/", "").replace(".git", "")
            
            # La API de GitLab necesita que la ruta esté codificada (ej: altacrest%2Fmobile_apps%2Fpro)
            encoded_path = urllib.parse.quote(path, safe="")
            
            # Endpoint para archivar el proyecto
            api_url = f"https://gitlab.com/api/v4/projects/{encoded_path}/archive"
            
            req = urllib.request.Request(api_url, method="POST")
            req.add_header("PRIVATE-TOKEN", token)
            
            print(f"Archivando {path}... ", end="", flush=True)
            
            try:
                urllib.request.urlopen(req)
                print("✅ Éxito")
            except urllib.error.HTTPError as e:
                if e.code == 403:
                    print("⚠️ Falló (Error 403: Puede que ya esté archivado o no tengas permisos)")
                elif e.code == 404:
                    print("⚠️ Falló (Error 404: Proyecto no encontrado)")
                else:
                    print(f"⚠️ Falló ({e.code} - {e.reason})")
            except Exception as e:
                print(f"❌ Error: {e}")
                
    print("\n🎉 Proceso finalizado. Ningún desarrollador podrá hacer push a GitLab para estos repositorios.")

if __name__ == "__main__":
    main()
