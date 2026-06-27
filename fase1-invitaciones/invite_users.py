import csv
import subprocess
import json
import sys
import argparse

# Configuración de la Organización
ORG_NAME = "altacrest" # Reemplaza con el nombre de tu organización si es diferente

def invite_user(email, role, team_ids_str):
    # Base command
    cmd = [
        "gh", "api",
        "--method", "POST",
        "-H", "Accept: application/vnd.github+json",
        f"/orgs/{ORG_NAME}/invitations",
        "-f", f"email={email}",
        "-f", f"role={role}"
    ]
    
    # Process team_ids if provided (comma-separated string in CSV)
    if team_ids_str and team_ids_str.strip():
        team_ids = [t.strip() for t in team_ids_str.split(',')]
        for tid in team_ids:
            if tid:
                # Add each team ID as an integer using -F for raw fields
                cmd.extend(["-F", f"team_ids[]={tid}"])

    print(f"Enviando invitación a {email} (Rol: {role}, Teams: {team_ids_str})...")
    
    try:
        # Ejecutar el comando de GitHub CLI
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, check=True)
        response = json.loads(result.stdout)
        print(f"✅ Éxito: Invitación enviada a {email}. ID de Invitación: {response.get('id')}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al invitar a {email}:")
        try:
            err_data = json.loads(e.stderr)
            print(f"   Mensaje: {err_data.get('message')}")
            for error in err_data.get('errors', []):
                print(f"   - {error.get('message')}")
        except json.JSONDecodeError:
            print(f"   {e.stderr.strip()}")

def main():
    parser = argparse.ArgumentParser(description="Invitar usuarios a GitHub org en bulk desde un CSV.")
    parser.add_argument("csv_file", help="Ruta al archivo CSV con los usuarios")
    args = parser.parse_args()

    try:
        with open(args.csv_file, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Verificar headers esperados
            expected_headers = ['email']
            for header in expected_headers:
                if header not in reader.fieldnames:
                    print(f"Error: El CSV debe contener la columna '{header}'")
                    sys.exit(1)

            for row in reader:
                email = row.get('email', '').strip()
                # Defaults: role=direct_member if not provided, empty teams
                role = row.get('role', 'direct_member').strip() or 'direct_member'
                # Support both 'team_ids' and 'teams' column names
                team_ids = (row.get('team_ids') or row.get('teams') or '').strip()

                if not email:
                    continue
                
                invite_user(email, role, team_ids)
                
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{args.csv_file}'")
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")

if __name__ == "__main__":
    main()
