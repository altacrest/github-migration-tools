import os
import json
import subprocess
import urllib.request
import getpass
import sys

# --- CONFIGURACIÓN DE LA ORGANIZACIÓN ---
GITLAB_API_URL = "https://gitlab.com/api/v4"
GITHUB_ORG = "altacrest"

REPO_MAPPING = {
    "altacrest/ai-toolkit": "ai_toolkit",
    "altacrest/clarity-backend-gpu": "ai_clarity_backend_gpu",
    "altacrest/dcs_backend": "ai_dcs_backend",
    "altacrest/dcs_carousel": "ai_dcs_carousel",
    "altacrest/dcs_client": "ai_dcs_client",
    "altacrest/flowpilot": "ai_flowpilot",
    "altacrest/ionmind": "ai_ionmind",
    "altacrest/productmind": "ai_productmind",
    "altacrest/sandbox-ionmind": "ai_sandbox_ionmind",
    "altacrest/shopguide": "ai_shopguide",
    "altacrest/shopguide-backend": "ai_shopguide_backend",
    "altacrest/swaggermind": "ai_swaggermind",
    "altacrest/forecast": "data_forecast",
    "altacrest/forecasting-arch": "data_forecasting_arch",
    "altacrest/devops-scripts": "devops_scripts",
    "altacrest/GitOps": "devops_gitops",
    "howardr/cdn_netlify": "devops_cdn_netlify",
    "altacrest/edge-backend": "edge_backend",
    "altacrest/edge/binlogic": "edge_binlogic",
    "altacrest/edge/edge-frontend": "edge_edge_frontend",
    "altacrest/engine": "edge_engine",
    "altacrest/engine-backend": "edge_engine_backend",
    "altacrest/engine.backend": "edge_engine.backend",
    "altacrest/exos2": "edge_exos2",
    "altacrest/mobile_apps/endzone": "edge_mobile_apps_endzone",
    "altacrest/mobile_apps/exos": "edge_mobile_apps_exos",
    "altacrest/mobile_apps/pix": "edge_mobile_apps_pix",
    "altacrest/prototypes/binlogic": "edge_prototypes_binlogic",
    "altacrest/prototypes/edge": "edge_prototypes_edge",
    "altacrest/prototypes/endzone": "edge_prototypes_endzone",
    "altacrest/prototypes/shelfter": "edge_prototypes_shelfter",
    "altacrest/integrations/integrations": "integrations_integrations",
    "altacrest/integrations/routing": "integrations_routing",
    "altacrest/flow_binaries": "ion_flow_binaries",
    "altacrest/gateway-ion": "ion_gateway_ion",
    "altacrest/integrations/gateway": "ion_gateway",
    "altacrest/integrations/webcomponents-flow": "ion_webcomponents_flow",
    "altacrest/ion-dev-documentation": "ion_dev_documentation",
    "altacrest/ionflow-docs": "ionflow_docs",
    "altacrest/ionflow/ai_assets": "ionflow_ai_assets",
    "altacrest/ionflow/ionflow-landing": "ionflow_ionflow_landing",
    "altacrest/ionflow/template-maker": "ionflow_template_maker",
    "altacrest/pdfme": "ion_pdfme",
    "altacrest/templates": "ion_templates",
    "altacrest/marketing/atronova": "marketing_atronova",
    "altacrest/marketing/endzonemkt": "marketing_endzonemkt",
    "altacrest/marketing/novacrest-sites": "marketing_novacrest_sites",
    "altacrest/marketing/pics": "marketing_pics",
    "altacrest/integrations/omni-cli": "omnio_cli",
    "altacrest/k8s-omnio": "k8s_omnio",
    "altacrest/omnio/api-docs": "omnio_api_docs",
    "altacrest/omnio/api-docs-omnio": "omnio_api_docs_omnio",
    "altacrest/omnio/code_review": "omnio_code_review",
    "altacrest/omnio/condor": "omnio_condor",
    "altacrest/omnio/condor-server-exporter": "omnio_condor_server_exporter",
    "altacrest/omnio/flows": "omnio_flows",
    "altacrest/omnio/omnio": "omnio_omnio",
    "altacrest/omnio/omniorders-docs": "omnio_omniorders_docs",
    "altacrest/omnio/omniov2": "omnio_omniov2",
    "altacrest/omnio/omniovende/admin-panel": "omniovende_admin_panel",
    "altacrest/omnio/omniovende/backend": "omniovende_backend",
    "altacrest/omnio/omniovende/storefront": "omniovende_storefront",
    "altacrest/omnio/omniovende/vendor-panel": "omniovende_vendor_panel",
    "altacrest/omnio/omnitest": "omnio_omnitest",
    "altacrest/integrations/api-mock-server": "qa_api_mock_server",
    "altacrest/integrations/assertly": "qa_assertly",
    "altacrest/integrations/assertly-frontend": "qa_assertly_frontend",
    "altacrest/integrations/bot-test": "qa_bot_test",
    "altacrest/integrations/deploy-app-core": "shipedge_deploy_app_core",
    "altacrest/integrations/robo-deploy": "shipedge_robo_deploy",
    "altacrest/integrations/sleekplan-sso": "shipedge_sleekplan_sso",
    "altacrest/mobile_apps/pro": "shipedge_mobile_pro",
    "altacrest/shipedge-sed": "shipedge_sed",
    "altacrest/shipedge-subscriptions": "shipedge_subscriptions",
    "altacrest/shipedge.central": "shipedge.central",
    "altacrest/shipedge.core": "shipedge.core",
    "altacrest/Shipedge.Core.Compose": "shipedge.core.compose",
    "altacrest/shipedge.documentation": "shipedge.documentation",
    "altacrest/shipedge.documentation.mobile": "shipedge.documentation.mobile",
    "altacrest/shipedge.documentation.oms": "shipedge.documentation.oms",
    "altacrest/shipedge.manage": "shipedge.manage",
    "altacrest/shipedge.manufacture": "shipedge.manufacture",
    "altacrest/shipedge.node": "shipedge.node",
    "servers-ansible/deploy-app-core": "shipedge_deploy_app_core",
    "altacrest/cubing": "xenvio_cubing",
    "altacrest/x5": "x5",
    "altacrest/x5.angular": "x5.angular",
    "altacrest/x5.xenvio": "x5.xenvio",
    "altacrest/xenvio.docs": "xenvio_docs",
}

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

    # Extraemos el nombre del repositorio usando el mapeo oficial
    repo_path = ref.split('!')[0]
    repo_name = REPO_MAPPING.get(repo_path)
    if not repo_name:
        print(f"⚠️ No se encontró mapeo para el repositorio de GitLab: {repo_path}")
        return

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
    
    # Agrupar MRs por repositorio de GitHub usando el mapeo
    mrs_por_repo = {}
    for mr in mrs:
        ref = mr.get('references', {}).get('full', '')
        if not ref:
            continue
        repo_path = ref.split('!')[0]
        repo_name = REPO_MAPPING.get(repo_path, 'desconocido')
        
        if repo_name not in mrs_por_repo:
            mrs_por_repo[repo_name] = []
        mrs_por_repo[repo_name].append(mr)

    print("\nResumen por repositorio:")
    for repo, lista in mrs_por_repo.items():
        print(f" - {repo}: {len(lista)} MR(s)")

    print("\nATENCIÓN: Debes ejecutar este script ESTANDO DENTRO de la carpeta clonada del repositorio en GitHub correspondiente.")
    # Obtener el nombre del repositorio de GitHub desde la URL del remote
    remote_out = run_command(["git", "remote", "get-url", "origin"])
    if not remote_out or "github.com" not in remote_out:
        print("❌ Error: No se pudo determinar el repositorio de GitHub desde el comando 'git remote get-url origin'. ¿Estás en la carpeta correcta y conectada a GitHub?")
        return
        
    # Extraer nombre del repo de la URL (ej. git@github.com:altacrest/mobile_apps_pro.git -> mobile_apps_pro)
    repo_actual = remote_out.split('/')[-1].replace('.git', '').strip()
    print(f"Repositorio detectado (GitHub): {repo_actual}")
    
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
