"""
Script d'installation de l'intégration OpenAI pour OneClick3D
"""

import subprocess
import sys
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_EXE = os.path.join(SCRIPT_DIR, "python_standalone", "python.exe")
if os.path.exists(PYTHON_EXE):
    python_path = PYTHON_EXE
else:
    python_path = sys.executable

def install_openai():
    """Installe le package openai"""
    try:
        print("🚀 Installation de l'intégration OpenAI...")
        print("📦 Installation du package openai...")

        # Installation du package
        result = subprocess.run([
            python_path, "-m", "pip", "install", "openai>=1.0.0"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Installation réussie !")
            print("🤖 OpenAI est maintenant disponible dans OneClick3D")
            print("\n📋 Prochaines étapes :")
            print("1. Obtenez votre clé API sur : https://platform.openai.com/api-keys")
            print("2. Lancez OneClick3D avec RUN.bat")
            print("3. Allez dans l'onglet 'Text Prompt'")
            print("4. Ouvrez l'accordéon '🤖 Intégration OpenAI'")
            print("5. Collez votre clé API et connectez-vous")
            return True
        else:
            print("❌ Erreur lors de l'installation :")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Erreur : {e}")
        return False

def check_installation():
    """Vérifie si l'installation est correcte"""
    try:
        import openai
        print("✅ Package openai installé correctement")
        print(f"📊 Version : {openai.__version__}")
        return True
    except ImportError as e:
        print(f"❌ Package non trouvé : {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🤖 OneClick3D - Installation OpenAI")
    print("=" * 60)
    
    # Vérifier si déjà installé
    if check_installation():
        print("✅ OpenAI est déjà installé !")
    else:
        # Installer
        if install_openai():
            print("\n🎉 Installation terminée avec succès !")
        else:
            print("\n💥 Échec de l'installation")
            sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 Prêt à utiliser OpenAI avec OneClick3D !")
    print("=" * 60)
