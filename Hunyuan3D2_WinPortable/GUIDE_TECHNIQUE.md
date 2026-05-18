# 🔧 OneClick3D - Guide Technique

## 📋 Table des Matières

1. [Architecture du Système](#architecture-du-système)
2. [Configuration Avancée](#configuration-avancée)
3. [API et Intégration](#api-et-intégration)
4. [Développement et Personnalisation](#développement-et-personnalisation)
5. [Optimisation des Performances](#optimisation-des-performances)
6. [Dépannage Technique](#dépannage-technique)
7. [Structure des Fichiers](#structure-des-fichiers)

---

## 🏗️ Architecture du Système

### Composants Principaux

#### 🧠 **Modèles IA**
- **HunyuanDiT** : Modèle de génération d'images
- **Shape Generator** : Conversion image → 3D
- **Texture Generator** : Ajout de textures
- **MultiView** : Génération multi-angles

#### 🔧 **Modules Techniques**
- **hy3dgen** : Génération de formes 3D
- **hy3dshape** : Optimisation des formes
- **hy3dpaint** : Génération de textures
- **custom_rasterizer** : Rendu personnalisé

#### 🎨 **Interface Utilisateur**
- **Gradio** : Interface web interactive
- **FastAPI** : Serveur backend
- **Static Files** : Gestion des assets

### Flux de Données

```
Input (Image/Text) 
    ↓
Preprocessing (Background Removal, Resize)
    ↓
AI Model (HunyuanDiT/Shape Generator)
    ↓
3D Mesh Generation
    ↓
Post-processing (Face Reduction, Optimization)
    ↓
Texture Generation (Optional)
    ↓
Export (STL/GLB/OBJ)
```

---

## ⚙️ Configuration Avancée

### Variables d'Environnement

#### 🎯 **Paramètres de Génération**
```python
# Dans gradio_app.py
MAX_SEED = int(1e7)  # Graine maximale
HTML_HEIGHT = 660    # Hauteur du viewer 3D
HTML_WIDTH = 790     # Largeur du viewer 3D
```

#### 💾 **Gestion Mémoire**
```python
# Mode Low VRAM
args.low_vram_mode = True
torch.cuda.empty_cache()  # Nettoyage mémoire
```

#### 📁 **Chemins de Fichiers**
```python
SAVE_DIR = "outputs"                    # Dossier de sortie
GENERATED_IMAGES_FILE = "generated_images.json"  # Métadonnées
HISTORY_FILE = "prompt_history.json"    # Historique prompts
```

### Configuration des Modèles

#### 🎛️ **Paramètres par Défaut**
```python
DEFAULT_STEPS = 50
DEFAULT_GUIDANCE_SCALE = 7.5
DEFAULT_OCTREE_RESOLUTION = 256
DEFAULT_SEED = 1234
```

#### 🔧 **Profils de Performance**
```python
# Profile 1: Maximum Quality
steps = 100
guidance_scale = 8.0
octree_resolution = 512

# Profile 5: Balanced (Default)
steps = 50
guidance_scale = 7.5
octree_resolution = 256

# Profile 10: Speed
steps = 30
guidance_scale = 7.0
octree_resolution = 128
```

---

## 🔌 API et Intégration

### API REST

#### 🚀 **Endpoints Disponibles**
```python
# Génération de forme
POST /api/generate_shape
{
    "image": "base64_encoded_image",
    "steps": 50,
    "guidance_scale": 7.5,
    "seed": 1234
}

# Génération avec texture
POST /api/generate_textured
{
    "image": "base64_encoded_image",
    "steps": 50,
    "guidance_scale": 7.5,
    "seed": 1234
}
```

#### 📝 **Exemple d'Utilisation**
```python
import requests
import base64

# Encoder l'image
with open("input.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Requête API
response = requests.post("http://localhost:7860/api/generate_shape", json={
    "image": image_data,
    "steps": 50,
    "guidance_scale": 7.5,
    "seed": 1234
})

# Télécharger le résultat
with open("output.stl", "wb") as f:
    f.write(response.content)
```

### Intégration Python

#### 🐍 **Utilisation Directe**
```python
from hy3dgen import shape_generator
from hy3dpaint import texture_generator

# Génération de forme
mesh = shape_generator.generate(
    image=image,
    steps=50,
    guidance_scale=7.5,
    seed=1234
)

# Ajout de texture
textured_mesh = texture_generator.generate(mesh, image)

# Export
mesh.export("output.stl")
textured_mesh.export("output.glb")
```

---

## 🛠️ Développement et Personnalisation

### Structure des Modules

#### 📁 **Organisation**
```
Hunyuan3D-2/
├── hy3dgen/           # Génération de formes
│   ├── shapegen/      # Modèles de génération
│   └── utils/         # Utilitaires
├── hy3dshape/         # Optimisation des formes
├── hy3dpaint/         # Génération de textures
├── prompt_enhancer.py # Amélioration des prompts
├── prompt_ui.py       # Interface prompts
└── gradio_app.py      # Application principale
```

#### 🔧 **Personnalisation des Prompts**
```python
# Dans prompt_enhancer.py
TRANSLATION_DICT = {
    "nouveau_terme": "new_term, additional_modifier",
    # Ajouter vos traductions
}

# Modificateurs personnalisés
CUSTOM_MODIFIERS = {
    "style_personnalisé": ["custom_style", "unique_aesthetic"],
    # Ajouter vos modificateurs
}
```

#### 🎨 **Interface Personnalisée**
```python
# Dans gradio_app.py
def create_custom_ui():
    with gr.Blocks() as custom_interface:
        # Votre interface personnalisée
        pass
    return custom_interface
```

### Ajout de Fonctionnalités

#### 🔧 **Nouveau Générateur**
```python
def custom_generator(image, params):
    # Votre logique de génération
    mesh = your_generation_logic(image, params)
    return mesh

# Intégration dans l'interface
custom_btn.click(
    fn=custom_generator,
    inputs=[image, custom_params],
    outputs=[mesh_output]
)
```

#### 📊 **Nouveaux Paramètres**
```python
# Ajout de paramètres
custom_param = gr.Slider(
    label="Paramètre Personnalisé",
    minimum=0,
    maximum=100,
    value=50
)

# Utilisation dans la génération
def generation_with_custom(image, custom_param, ...):
    # Logique avec nouveau paramètre
    pass
```

---

## ⚡ Optimisation des Performances

### Optimisation GPU

#### 🎯 **CUDA Optimization**
```python
# Optimisation mémoire
torch.cuda.empty_cache()
torch.backends.cudnn.benchmark = True

# Mode mixed precision
with torch.cuda.amp.autocast():
    output = model(input)
```

#### 💾 **Gestion Mémoire**
```python
# Mode Low VRAM
if args.low_vram_mode:
    # Réduction de la résolution
    octree_resolution = min(octree_resolution, 256)
    
    # Nettoyage fréquent
    torch.cuda.empty_cache()
    
    # Offload des modèles
    model.cpu()
```

### Optimisation CPU

#### 🔄 **Parallélisation**
```python
import multiprocessing as mp

# Traitement parallèle
with mp.Pool(processes=4) as pool:
    results = pool.map(process_image, image_list)
```

#### 📊 **Cache et Mise en Cache**
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_generation(image_hash, params):
    # Génération mise en cache
    return generate_mesh(image, params)
```

### Optimisation Réseau

#### 🌐 **Compression**
```python
# Compression des images
from PIL import Image
import io

def compress_image(image, quality=85):
    buffer = io.BytesIO()
    image.save(buffer, format='JPEG', quality=quality, optimize=True)
    return buffer.getvalue()
```

---

## 🔍 Dépannage Technique

### Logs et Debugging

#### 📋 **Activation des Logs**
```python
import logging

# Configuration des logs
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('oneclick3d.log'),
        logging.StreamHandler()
    ]
)
```

#### 🔍 **Debug des Modèles**
```python
# Vérification des modèles
def debug_model_loading():
    try:
        model = load_model()
        print(f"Model loaded: {model}")
        print(f"Model device: {next(model.parameters()).device}")
    except Exception as e:
        print(f"Model loading error: {e}")
```

### Problèmes Courants

#### ❌ **Erreurs CUDA**
```python
# Diagnostic CUDA
def check_cuda_setup():
    print(f"CUDA available: {torch.cuda.is_available()}")
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU count: {torch.cuda.device_count()}")
    if torch.cuda.is_available():
        print(f"Current GPU: {torch.cuda.get_device_name()}")
        print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
```

#### 💾 **Problèmes Mémoire**
```python
# Monitoring mémoire
def monitor_memory():
    if torch.cuda.is_available():
        allocated = torch.cuda.memory_allocated() / 1e9
        cached = torch.cuda.memory_reserved() / 1e9
        print(f"GPU Memory - Allocated: {allocated:.1f}GB, Cached: {cached:.1f}GB")
```

#### 🔧 **Réparation Installation**
```python
# Script de réparation
def repair_installation():
    import subprocess
    import os
    
    # Nettoyer le cache pip
    subprocess.run(["pip", "cache", "purge"])
    
    # Supprimer les installations corrompues
    site_packages = os.path.join(os.path.dirname(__file__), "python_standalone", "Lib", "site-packages")
    corrupted_dirs = [d for d in os.listdir(site_packages) if d.startswith("~")]
    for dir_name in corrupted_dirs:
        shutil.rmtree(os.path.join(site_packages, dir_name))
    
    # Réinstaller les packages
    subprocess.run(["pip", "install", "--force-reinstall", "custom_rasterizer"])
```

---

## 📁 Structure des Fichiers

### Organisation Complète

```
Hunyuan3D2_WinPortable/
├── Hunyuan3D-2/                    # Version principale
│   ├── hy3dgen/                    # Génération de formes
│   │   ├── shapegen/               # Modèles de génération
│   │   │   ├── models/             # Modèles pré-entraînés
│   │   │   ├── utils/              # Utilitaires
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── hy3dshape/                  # Optimisation des formes
│   ├── hy3dpaint/                  # Génération de textures
│   │   └── custom_rasterizer/      # Rendu personnalisé
│   ├── assets/                     # Assets statiques
│   │   ├── example_images/         # Images d'exemple
│   │   ├── modelviewer-template.html
│   │   └── example_prompts.txt
│   ├── examples/                   # Scripts d'exemple
│   ├── prompt_enhancer.py          # Amélioration des prompts
│   ├── prompt_ui.py                # Interface prompts
│   ├── gradio_app.py               # Application principale
│   ├── api_server.py               # Serveur API
│   ├── minimal_demo.py             # Démo minimale
│   └── README.txt
├── Hunyuan3D-2.1/                  # Version optimisée
├── Hunyuan3D-2-vanilla/            # Version originale
├── WinScripts-GUI/                 # Scripts de lancement
│   └── py/
│       └── launcher.en.py
├── python_standalone/              # Python portable
│   ├── Lib/
│   │   └── site-packages/          # Packages installés
│   └── python.exe
├── launcher_config.json            # Configuration du lanceur
├── GUIDE_UTILISATION.md            # Guide utilisateur
├── MANUEL_RAPIDE.md                # Manuel rapide
├── GUIDE_TECHNIQUE.md              # Guide technique
└── OneClick3D Launcher.exe         # Lanceur principal
```

### Fichiers de Configuration

#### ⚙️ **launcher_config.json**
```json
{
    "last_selected_program": "OneClick3D-2.1",
    "programs": {
        "OneClick3D-2": {
            "path": "Hunyuan3D-2/gradio_app.py",
            "args": ["--low_vram_mode", "--profile", "5"]
        },
        "OneClick3D-2.1": {
            "path": "Hunyuan3D-2.1/gradio_app.py", 
            "args": ["--low_vram_mode", "--profile", "5"]
        }
    }
}
```

#### 📊 **Fichiers de Métadonnées**
```json
// generated_images.json
[
    {
        "timestamp": "2024-01-15 14:30:25",
        "prompt": "a red sports car, photorealistic rendering",
        "image_path": "./outputs/gallery_images/generated_20240115_143025.png",
        "generation_params": {
            "steps": 50,
            "guidance_scale": 7.5,
            "seed": 1234,
            "octree_resolution": 256
        }
    }
]

// prompt_history.json
[
    {
        "timestamp": "2024-01-15 14:30:25",
        "original": "une voiture rouge",
        "enhanced": "a red sports car, photorealistic rendering, studio lighting",
        "options": "Options: Contraste=✅, Qualité=✅, Style=✅, Éclairage=✅"
    }
]
```

---

## 🚀 Déploiement et Production

### Configuration Serveur

#### 🌐 **Serveur Web**
```python
# Configuration production
if __name__ == "__main__":
    import uvicorn
    
    app = FastAPI()
    app = gr.mount_gradio_app(app, demo, path="/")
    
    uvicorn.run(
        app,
        host="0.0.0.0",  # Accessible depuis l'extérieur
        port=7860,
        workers=1,
        log_level="info"
    )
```

#### 🔒 **Sécurité**
```python
# Authentification basique
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "admin" or credentials.password != "password":
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return credentials.username
```

### Monitoring et Logs

#### 📊 **Métriques**
```python
import time
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        print(f"{func.__name__} took {end_time - start_time:.2f} seconds")
        return result
    return wrapper

# Utilisation
@monitor_performance
def generate_mesh(image, params):
    # Génération du mesh
    pass
```

---

## 📚 Ressources et Références

### Documentation Technique

- **PyTorch** : https://pytorch.org/docs/
- **Gradio** : https://gradio.app/docs/
- **FastAPI** : https://fastapi.tiangolo.com/
- **Trimesh** : https://trimsh.org/

### Modèles et Algorithmes

- **HunyuanDiT** : Modèle de génération d'images
- **DISO** : Algorithm d'optimisation de formes
- **Custom Rasterizer** : Rendu personnalisé
- **FlashVDM** : Optimisation mémoire

### Communauté et Support

- **Issues GitHub** : Signaler les bugs
- **Discussions** : Questions techniques
- **Wiki** : Documentation communautaire

---

**🔧 Guide technique OneClick3D - Pour développeurs et administrateurs**
