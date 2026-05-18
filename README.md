<p align="center">
  <img src="Hunyuan3D2_WinPortable/assets/branding/banner.png" alt="OneClick3D Banner" width="800"/>
</p>

<h1 align="center">OneClick3D — Hunyuan3D 2.1 Windows Portable</h1>

<p align="center">
  <strong>One-click Windows installer for Tencent Hunyuan3D 2.1 — state-of-the-art AI 3D generation</strong><br>
  No Python setup &bull; No command line &bull; No manual dependencies
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> &bull;
  <a href="#-features">Features</a> &bull;
  <a href="#-system-requirements">Requirements</a> &bull;
  <a href="#-user-guide">User Guide</a> &bull;
  <a href="#-api-reference">API</a> &bull;
  <a href="#-building-from-source">Build</a> &bull;
  <a href="#-faq">FAQ</a>
</p>

<p align="center">
  <a href="#-version-française">🇫🇷 Lire en français</a>
</p>

---

# English

## 🚀 Quick Start

1. **Download** `Hunyuan3D2_Setup.exe` from [Releases](../../releases/latest)
2. **Run** the installer — it detects your NVIDIA GPU automatically
3. **Launch** from the Desktop or Start Menu shortcut
4. **Wait** for the first-launch model download (~31 GB, one-time only)
5. **Drop an image** or **type a text prompt** → get a textured 3D model

> **Slim installer** — the setup is ~7 GB. AI models are downloaded from HuggingFace Hub on first launch so you always get the latest weights.

---

## ✨ Features

### Core Generation
| Feature | Description |
|---------|-------------|
| **Image → 3D** | Drop any image (photo, drawing, render) → textured 3D mesh in seconds |
| **Text → 3D** | Describe what you want in natural language → AI generates the image, then the 3D model |
| **PBR Textures** | Physically-based rendering with albedo, roughness, and metallic maps |
| **Multi-view** | 6-view consistency for high-quality textures from every angle |
| **Background Removal** | Automatic subject isolation, no manual masking needed |

### Model Variants
| Model | Size | VRAM | Best for |
|-------|------|------|----------|
| **Hunyuan3D-2.1** (default) | ~13 GB | 8 GB+ | General purpose, highest quality |
| Hunyuan3D-2.0 | ~26 GB | 12 GB+ | Original full model |
| Hunyuan3D-2.0-mini | ~22 GB | 6 GB+ | Low-VRAM GPUs |
| Hunyuan3D-2.0-mv | ~9 GB | 8 GB+ | Multi-view variant |
| HunyuanDiT-1.1 | ~14 GB | 8 GB+ | Text-to-image (used by Text→3D) |
| DINOv2-giant | ~4 GB | 2 GB+ | Visual encoder for texture painting |

### Export Formats
- **GLB** — Universal format, works in Blender, Unity, Unreal, web viewers
- **OBJ** — Classic mesh format with MTL materials
- **STL** — 3D printing ready
- **PLY** — Point cloud / mesh with vertex colors
- **FBX** — via post-conversion (Blender pipeline)
- **ZIP** — Batch export of all generated assets

### Advanced Features
- **Generation Presets** — Save and load parameter sets (steps, seed, CFG scale, etc.)
- **Prompt Enhancer** — AI-powered prompt improvement for better results
- **Batch Generation** — Queue multiple prompts, process sequentially
- **Generation Gallery** — Auto-saved thumbnails of all your creations
- **LRU Cache** — Repeated prompts return instantly from SHA256-keyed cache
- **Real-time GPU Monitor** — VRAM usage, temperature, utilization in the UI
- **Smart Memory Manager** — Automatic VRAM cleanup, OOM prevention, emergency recovery
- **MMGP Off-loading** — Automatic model offloading for low-VRAM GPUs (profile 1-5)

### Technical Stack
- **Frontend**: Gradio 4.x web UI with custom CSS, 3D model viewer (Three.js)
- **Backend**: FastAPI with ASGI (Uvicorn), static file serving
- **Runtime**: Embedded Python 3.12 + PyTorch 2.x + CUDA 12.9
- **GPU Optimization**: xformers, FlashVDM, torch.compile support
- **Process Safety**: Windows Job Object (KILL_ON_JOB_CLOSE) prevents orphaned GPU processes
- **i18n**: Full English / French / Chinese interface via `i18n.py`

---

## 💻 System Requirements

### Minimum
| Component | Requirement |
|-----------|-------------|
| **OS** | Windows 10 x64 (build 1903+) |
| **GPU** | NVIDIA RTX 2060 (8 GB VRAM) |
| **Driver** | CUDA 12.x compatible (Game Ready 535+) |
| **RAM** | 16 GB |
| **Disk** | SSD, 30 GB free (app) + 31 GB (core models) |
| **Internet** | Required for first launch (model downloads) |

### Recommended
| Component | Requirement |
|-----------|-------------|
| **OS** | Windows 11 |
| **GPU** | NVIDIA RTX 3080 (12+ GB VRAM) |
| **Driver** | Latest Game Ready or Studio driver |
| **RAM** | 32 GB |
| **Disk** | NVMe SSD, 120+ GB free |
| **Internet** | 50+ Mbps for faster model downloads |

### VRAM Usage by Profile
| MMGP Profile | VRAM Needed | Speed | Notes |
|-------------|-------------|-------|-------|
| Profile 1 | ~6 GB | Slow | Aggressive offloading, CPU pinned memory |
| Profile 3 | ~8 GB | Medium | Balanced offloading |
| Profile 5 (default) | ~10 GB | Fast | Minimal offloading, 2.2 GB budget |

---

## 📖 User Guide

### Installation

1. Download the installer from [Releases](../../releases/latest)
2. Run `Hunyuan3D2_Setup.exe` — Windows SmartScreen may warn (click "Run anyway")
3. The installer checks for an NVIDIA GPU via `nvidia-smi`
4. Choose install location (default: `C:\Program Files\Hunyuan3D2`)
5. Optional: create a Desktop shortcut
6. First launch info screen explains the model download process

### Launching

**Option A — Desktop Launcher (recommended)**
- Double-click the `Hunyuan3D2 OneClick3D` shortcut
- The PySide6 GUI opens with configuration tabs
- Click "Start" to launch the Gradio web server
- Your browser opens `http://localhost:8080` automatically

**Option B — Direct batch file**
- Navigate to the install folder
- Run `RUN.bat` (English) or `启动.bat` (Chinese)
- The web UI opens in your default browser

### Image → 3D Workflow

1. Upload an image (PNG, JPG, WEBP) in the **"Image to 3D"** tab
2. Adjust parameters:
   - **Steps**: 30-50 (higher = better quality, slower)
   - **CFG Scale**: 5.5-7.5 (guidance strength)
   - **Seed**: -1 for random, or set a specific value for reproducibility
   - **Octree resolution**: 256-512 (mesh density)
3. Click **"Generate Shape"** → wait 30-120s depending on GPU
4. Click **"Generate Texture"** → PBR textures in ~60s
5. Export as GLB/OBJ/STL using the format dropdown

### Text → 3D Workflow

1. Go to the **"Text to 3D"** tab
2. Enter a description (e.g., "a red sports car, 3D model, white background")
3. Optionally use the **Prompt Enhancer** to improve your prompt
4. Click **"Generate"** — the pipeline:
   - Generates an image via HunyuanDiT
   - Removes the background
   - Creates the 3D shape
   - Applies PBR textures
5. The full pipeline takes 2-5 minutes

### Generation Presets

- **Save**: Configure parameters → click 💾 → enter a name
- **Load**: Select a preset from the dropdown → parameters auto-fill
- **Delete**: Select → click 🗑️
- Presets are stored as JSON in `Hunyuan3D-2.1/presets/`
- Built-in presets: `default`, `high_quality`, `fast_preview`

### Launcher Configuration

The PySide6 launcher (`RUN.bat`) provides a GUI to configure:

| Tab | Options |
|-----|---------|
| **General Settings** | HTTP proxy, working directory |
| **Hunyuan3D-2.1** | Model path, subfolder, port, MMGP profile, language, Text→3D toggle, Flash VDM, texture toggle, compile mode, low VRAM mode |

Settings are saved to `launcher_config.json` and persist between sessions.

---

## 🔌 API Reference

The app exposes a FastAPI REST API alongside the Gradio UI.

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/generate` | Synchronous 3D generation from base64 image |
| `POST` | `/send` | Async generation — returns a task UID |
| `GET` | `/status/{uid}` | Poll task progress |
| `GET` | `/health` | Service health check |
| `GET` | `/docs` | Interactive Swagger documentation |

### Example Request

```bash
curl -X POST http://localhost:8080/generate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key-here" \
  -d '{
    "image": "data:image/png;base64,iVBOR...",
    "texture": true,
    "seed": 42,
    "steps": 30,
    "guidance_scale": 6.0,
    "octree_resolution": 256
  }'
```

### Authentication

API key authentication is optional. To enable:

1. The first key is auto-generated on startup (see console output)
2. Pass via `X-API-Key` header or `?api_key=` query parameter
3. Rate limiting: configurable per-IP, stale entries cleaned every 5 minutes

### OpenAI-Compatible Endpoint

An optional OpenAI-compatible wrapper is available for integration with tools that support the OpenAI API format. See `GUIDE_OPENAI.md` for setup.

---

## 🔧 Building from Source

### Prerequisites

1. **Inno Setup 6.x** — [Download](https://jrsoftware.org/isdl.php) (add `iscc.exe` to PATH)
2. **PowerShell 5.1+** (built into Windows 10/11)
3. **~25 GB free disk space** on the build drive

### Build Steps

```powershell
cd installer

# 1) Build staging (~1 min, 10.5 GB output)
powershell -ExecutionPolicy Bypass -File build_staging.ps1

# 2) Compile installer (~15-25 min LZMA2 compression)
iscc installer.iss
```

Output: `installer/Output/Hunyuan3D2_Setup.exe`

### What the Build Strips

The staging script (`build_staging.ps1`) excludes from the installer:
- **All HuggingFace models** (~88 GB) — auto-downloaded on first launch
- **Generated outputs** (`save_dir/`, `generated_gallery/`)
- **Python bytecode** (`__pycache__/`, `*.pyc`)
- **User data** (`prompt_history.json`, custom presets)

### Customization

Edit `installer/installer.iss`:
| Setting | Default | Description |
|---------|---------|-------------|
| `DefaultDirName` | `{autopf}\Hunyuan3D2` | Install location |
| `Compression` | `lzma2/ultra64` | Change to `lzma2/normal` for 2x faster build |
| `PrivilegesRequired` | `admin` | Set to `lowest` for per-user install |
| `DiskSliceSize` | 2.1 GB | Max size per slice file |

---

## 🗂️ Project Structure

```
.
├── README.md                          # This file
├── .gitignore
├── installer/
│   ├── build_staging.ps1              # Robocopy staging builder
│   ├── installer.iss                  # Inno Setup 6.x script
│   ├── first_run.bat                  # Post-install info screen
│   └── BUILD_README.md               # Build instructions
│
└── Hunyuan3D2_WinPortable/
    ├── RUN.bat                        # English launcher
    ├── 启动.bat                        # Chinese launcher
    ├── UPDATE.bat                     # Git-based self-updater
    ├── assets/branding/               # Icons, logos, banner
    │
    ├── WinScripts-GUI/
    │   ├── py/launcher.en.py          # PySide6 GUI launcher (EN)
    │   ├── py/launcher.zh.py          # PySide6 GUI launcher (ZH)
    │   └── bat/                       # Launcher batch files
    │
    └── Hunyuan3D-2.1/                 # Application source
        ├── gradio_app.py              # Main web UI (1559 lines)
        ├── memory_manager.py          # GPU VRAM manager
        ├── model_worker.py            # Background model inference
        ├── error_handler.py           # Structured errors + i18n
        ├── api_server.py              # FastAPI REST server
        ├── api_auth.py                # API key auth + rate limiter
        ├── api_models.py              # Pydantic v2 request/response
        ├── cache_manager.py           # LRU gen cache (SHA256)
        ├── validators.py              # Input validation
        ├── i18n.py                    # Internationalization (EN/FR/ZH)
        ├── presets_manager.py         # JSON presets with path traversal guard
        ├── text2image.py              # HunyuanDiT text-to-image
        ├── openai_integration.py      # OpenAI API compatibility
        ├── prompt_enhancer.py         # AI prompt improvement
        ├── logger_utils.py            # Logging with stream capture
        ├── constants.py               # API metadata
        ├── hy3dshape/                 # Tencent shape generation pipeline
        │   ├── pipelines.py           # DiT flow matching pipeline
        │   ├── rembg.py               # Background removal
        │   └── utils/utils.py         # smart_load_model (auto-download)
        └── hy3dpaint/                 # Tencent PBR texture pipeline
            ├── textureGenPipeline.py  # Paint pipeline
            ├── hunyuanpaintpbr/       # Diffusion-based PBR painting
            └── DifferentiableRenderer/# Custom mesh rasterizer
```

---

## ❓ FAQ

**Q: The installer says "No NVIDIA GPU detected" — can I continue?**
A: You can click "Yes" to install anyway, but Hunyuan3D requires CUDA for inference. AMD and Intel GPUs are not supported.

**Q: First launch is stuck downloading models — how long does it take?**
A: Core models total ~31 GB. At 50 Mbps, expect ~80 minutes. The download is resumable — if interrupted, it picks up where it left off.

**Q: I get an Out of Memory (OOM) error**
A: Try: (1) Lower the MMGP profile to 3 or 1 in the launcher, (2) Enable "Low VRAM mode", (3) Reduce octree resolution to 256, (4) Close other GPU-intensive apps.

**Q: Can I use this commercially?**
A: The Hunyuan3D model is under the Tencent Community License. Check `LICENSE` for the full terms — it has territorial and commercial use conditions.

**Q: How do I update to a newer version?**
A: Run `UPDATE.bat` — it pulls the latest code via Git. Model weights are separate and don't need re-downloading.

**Q: Which export format should I use?**
A: GLB for most use cases (Blender, Unity, web). OBJ for legacy pipelines. STL for 3D printing (no textures).

---

## 🙏 Credits

- **[Tencent Hunyuan3D](https://github.com/Tencent/Hunyuan3D-2)** — Core AI model, shape & texture pipelines
- **[MMGP](https://github.com/deepbeepmeep/mmgp)** — Model memory management & GPU offloading
- **[Gradio](https://gradio.app)** — Web UI framework
- **[HuggingFace](https://huggingface.co)** — Model hosting & `transformers` / `diffusers` libraries
- **OneClick3D** — Windows portable, installer, launcher GUI, memory manager, API layer, i18n, error handling

## 📄 License

- **Hunyuan3D 2.1 model**: [Tencent Hunyuan 3D Community License](Hunyuan3D2_WinPortable/Hunyuan3D-2.1/LICENSE)
- **OneClick3D wrapper code** (installer, launcher, memory manager, API layer): MIT

---
---

<a name="-version-française"></a>
# 🇫🇷 Version Française

<p align="center">
  <img src="Hunyuan3D2_WinPortable/assets/branding/banner.png" alt="Bannière OneClick3D" width="800"/>
</p>

<h2 align="center">OneClick3D — Hunyuan3D 2.1 Portable Windows</h2>

<p align="center">
  <strong>Installeur Windows en un clic pour Tencent Hunyuan3D 2.1 — génération 3D par IA de pointe</strong><br>
  Aucune installation Python &bull; Aucune ligne de commande &bull; Aucune dépendance manuelle
</p>

---

## 🚀 Démarrage Rapide

1. **Téléchargez** `Hunyuan3D2_Setup.exe` depuis [Releases](../../releases/latest)
2. **Exécutez** l'installeur — il détecte automatiquement votre GPU NVIDIA
3. **Lancez** depuis le raccourci Bureau ou Menu Démarrer
4. **Patientez** pendant le téléchargement initial des modèles (~31 Go, une seule fois)
5. **Déposez une image** ou **tapez une description** → obtenez un modèle 3D texturé

> **Installeur léger** — le setup pèse ~7 Go. Les modèles IA sont téléchargés depuis HuggingFace Hub au premier lancement pour garantir les derniers poids.

---

## ✨ Fonctionnalités

### Génération Principale
| Fonctionnalité | Description |
|----------------|-------------|
| **Image → 3D** | Déposez n'importe quelle image (photo, dessin, rendu) → maillage 3D texturé en quelques secondes |
| **Texte → 3D** | Décrivez ce que vous voulez en langage naturel → l'IA génère l'image puis le modèle 3D |
| **Textures PBR** | Rendu physiquement réaliste avec cartes albedo, rugosité et métallique |
| **Multi-vues** | Cohérence sur 6 vues pour des textures haute qualité sous tous les angles |
| **Suppression de fond** | Isolation automatique du sujet, aucun détourage manuel nécessaire |

### Variantes de Modèles
| Modèle | Taille | VRAM | Idéal pour |
|--------|--------|------|------------|
| **Hunyuan3D-2.1** (défaut) | ~13 Go | 8 Go+ | Usage général, meilleure qualité |
| Hunyuan3D-2.0 | ~26 Go | 12 Go+ | Modèle complet original |
| Hunyuan3D-2.0-mini | ~22 Go | 6 Go+ | GPU avec peu de VRAM |
| Hunyuan3D-2.0-mv | ~9 Go | 8 Go+ | Variante multi-vues |
| HunyuanDiT-1.1 | ~14 Go | 8 Go+ | Texte-vers-image (utilisé par Texte→3D) |
| DINOv2-giant | ~4 Go | 2 Go+ | Encodeur visuel pour le texturage |

### Formats d'Export
- **GLB** — Format universel, fonctionne dans Blender, Unity, Unreal, visualiseurs web
- **OBJ** — Format de maillage classique avec matériaux MTL
- **STL** — Prêt pour l'impression 3D
- **PLY** — Nuage de points / maillage avec couleurs de sommets
- **FBX** — Via post-conversion (pipeline Blender)
- **ZIP** — Export groupé de tous les assets générés

### Fonctionnalités Avancées
- **Préréglages de génération** — Sauvegardez et chargez des jeux de paramètres (étapes, seed, CFG, etc.)
- **Améliorateur de prompts** — Amélioration IA des descriptions pour de meilleurs résultats
- **Génération par lots** — Empilez plusieurs prompts, traitement séquentiel
- **Galerie de générations** — Miniatures sauvegardées automatiquement de toutes vos créations
- **Cache LRU** — Les prompts répétés sont retournés instantanément via cache SHA256
- **Moniteur GPU temps réel** — Usage VRAM, température, utilisation directement dans l'UI
- **Gestionnaire mémoire intelligent** — Nettoyage automatique VRAM, prévention OOM, récupération d'urgence
- **Déchargement MMGP** — Déchargement automatique des modèles pour GPU à faible VRAM (profil 1-5)

### Stack Technique
- **Frontend** : Interface web Gradio 4.x avec CSS personnalisé, visualiseur 3D (Three.js)
- **Backend** : FastAPI avec ASGI (Uvicorn), service de fichiers statiques
- **Runtime** : Python 3.12 embarqué + PyTorch 2.x + CUDA 12.9
- **Optimisation GPU** : xformers, FlashVDM, support torch.compile
- **Sécurité processus** : Windows Job Object (KILL_ON_JOB_CLOSE) empêche les processus GPU orphelins
- **i18n** : Interface complète Anglais / Français / Chinois via `i18n.py`

---

## 💻 Configuration Requise

### Minimum
| Composant | Requis |
|-----------|--------|
| **OS** | Windows 10 x64 (build 1903+) |
| **GPU** | NVIDIA RTX 2060 (8 Go VRAM) |
| **Pilote** | Compatible CUDA 12.x (Game Ready 535+) |
| **RAM** | 16 Go |
| **Disque** | SSD, 30 Go libre (app) + 31 Go (modèles de base) |
| **Internet** | Requis au premier lancement (téléchargement modèles) |

### Recommandé
| Composant | Requis |
|-----------|--------|
| **OS** | Windows 11 |
| **GPU** | NVIDIA RTX 3080 (12+ Go VRAM) |
| **Pilote** | Dernier Game Ready ou Studio |
| **RAM** | 32 Go |
| **Disque** | SSD NVMe, 120+ Go libre |
| **Internet** | 50+ Mbps pour des téléchargements plus rapides |

### Utilisation VRAM par Profil
| Profil MMGP | VRAM Nécessaire | Vitesse | Notes |
|-------------|-----------------|---------|-------|
| Profil 1 | ~6 Go | Lent | Déchargement agressif, mémoire épinglée CPU |
| Profil 3 | ~8 Go | Moyen | Déchargement équilibré |
| Profil 5 (défaut) | ~10 Go | Rapide | Déchargement minimal, budget 2.2 Go |

---

## 📖 Guide Utilisateur

### Installation

1. Téléchargez l'installeur depuis [Releases](../../releases/latest)
2. Lancez `Hunyuan3D2_Setup.exe` — Windows SmartScreen peut avertir (cliquez « Exécuter quand même »)
3. L'installeur vérifie la présence d'un GPU NVIDIA via `nvidia-smi`
4. Choisissez le dossier d'installation (défaut : `C:\Program Files\Hunyuan3D2`)
5. Optionnel : créer un raccourci Bureau
6. L'écran de premier lancement explique le processus de téléchargement des modèles

### Lancement

**Option A — Lanceur Bureau (recommandé)**
- Double-cliquez le raccourci `Hunyuan3D2 OneClick3D`
- L'interface PySide6 s'ouvre avec des onglets de configuration
- Cliquez « Start » pour lancer le serveur web Gradio
- Votre navigateur ouvre automatiquement `http://localhost:8080`

**Option B — Fichier batch direct**
- Naviguez vers le dossier d'installation
- Lancez `RUN.bat` (anglais) ou `启动.bat` (chinois)
- L'interface web s'ouvre dans votre navigateur par défaut

### Workflow Image → 3D

1. Uploadez une image (PNG, JPG, WEBP) dans l'onglet **« Image to 3D »**
2. Ajustez les paramètres :
   - **Steps (étapes)** : 30-50 (plus = meilleure qualité, plus lent)
   - **CFG Scale** : 5.5-7.5 (force du guidage)
   - **Seed** : -1 pour aléatoire, ou une valeur fixe pour la reproductibilité
   - **Résolution octree** : 256-512 (densité du maillage)
3. Cliquez **« Generate Shape »** → patientez 30-120s selon le GPU
4. Cliquez **« Generate Texture »** → textures PBR en ~60s
5. Exportez en GLB/OBJ/STL via le menu déroulant de format

### Workflow Texte → 3D

1. Allez dans l'onglet **« Text to 3D »**
2. Entrez une description (ex : « une voiture de sport rouge, modèle 3D, fond blanc »)
3. Utilisez optionnellement l'**Améliorateur de prompts** pour améliorer votre description
4. Cliquez **« Generate »** — le pipeline :
   - Génère une image via HunyuanDiT
   - Supprime le fond
   - Crée la forme 3D
   - Applique les textures PBR
5. Le pipeline complet prend 2-5 minutes

### Préréglages de Génération

- **Sauvegarder** : Configurez les paramètres → cliquez 💾 → entrez un nom
- **Charger** : Sélectionnez un préréglage dans le menu → les paramètres se remplissent automatiquement
- **Supprimer** : Sélectionnez → cliquez 🗑️
- Les préréglages sont stockés en JSON dans `Hunyuan3D-2.1/presets/`
- Préréglages intégrés : `default`, `high_quality`, `fast_preview`

### Configuration du Lanceur

Le lanceur PySide6 (`RUN.bat`) fournit une interface pour configurer :

| Onglet | Options |
|--------|---------|
| **Paramètres Généraux** | Proxy HTTP, répertoire de travail |
| **Hunyuan3D-2.1** | Chemin modèle, sous-dossier, port, profil MMGP, langue, toggle Texte→3D, Flash VDM, toggle texture, mode compilation, mode faible VRAM |

Les paramètres sont sauvegardés dans `launcher_config.json` et persistent entre les sessions.

---

## 🔌 Référence API

L'application expose une API REST FastAPI en parallèle de l'interface Gradio.

### Points d'Accès

| Méthode | Chemin | Description |
|---------|--------|-------------|
| `POST` | `/generate` | Génération 3D synchrone depuis une image base64 |
| `POST` | `/send` | Génération asynchrone — retourne un UID de tâche |
| `GET` | `/status/{uid}` | Interroger la progression d'une tâche |
| `GET` | `/health` | Vérification de santé du service |
| `GET` | `/docs` | Documentation Swagger interactive |

### Exemple de Requête

```bash
curl -X POST http://localhost:8080/generate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: votre-clé-ici" \
  -d '{
    "image": "data:image/png;base64,iVBOR...",
    "texture": true,
    "seed": 42,
    "steps": 30,
    "guidance_scale": 6.0,
    "octree_resolution": 256
  }'
```

### Authentification

L'authentification par clé API est optionnelle. Pour l'activer :

1. La première clé est auto-générée au démarrage (voir la sortie console)
2. Passez-la via l'en-tête `X-API-Key` ou le paramètre `?api_key=`
3. Limitation de débit : configurable par IP, entrées périmées nettoyées toutes les 5 minutes

### Endpoint Compatible OpenAI

Un wrapper optionnel compatible OpenAI est disponible pour l'intégration avec les outils supportant le format API OpenAI. Voir `GUIDE_OPENAI.md` pour la mise en place.

---

## 🔧 Compilation depuis les Sources

### Prérequis

1. **Inno Setup 6.x** — [Télécharger](https://jrsoftware.org/isdl.php) (ajouter `iscc.exe` au PATH)
2. **PowerShell 5.1+** (intégré à Windows 10/11)
3. **~25 Go d'espace disque libre** sur le lecteur de compilation

### Étapes de Compilation

```powershell
cd installer

# 1) Construire le staging (~1 min, 10.5 Go en sortie)
powershell -ExecutionPolicy Bypass -File build_staging.ps1

# 2) Compiler l'installeur (~15-25 min compression LZMA2)
iscc installer.iss
```

Sortie : `installer/Output/Hunyuan3D2_Setup.exe`

### Ce Que la Compilation Exclut

Le script de staging (`build_staging.ps1`) exclut de l'installeur :
- **Tous les modèles HuggingFace** (~88 Go) — téléchargés automatiquement au premier lancement
- **Les sorties générées** (`save_dir/`, `generated_gallery/`)
- **Le bytecode Python** (`__pycache__/`, `*.pyc`)
- **Les données utilisateur** (`prompt_history.json`, préréglages personnalisés)

### Personnalisation

Éditez `installer/installer.iss` :
| Paramètre | Défaut | Description |
|-----------|--------|-------------|
| `DefaultDirName` | `{autopf}\Hunyuan3D2` | Emplacement d'installation |
| `Compression` | `lzma2/ultra64` | Passer à `lzma2/normal` pour une compilation 2x plus rapide |
| `PrivilegesRequired` | `admin` | Mettre à `lowest` pour une installation par utilisateur |
| `DiskSliceSize` | 2.1 Go | Taille max par fichier slice |

---

## 🗂️ Structure du Projet

```
.
├── README.md                          # Ce fichier
├── .gitignore
├── installer/
│   ├── build_staging.ps1              # Constructeur de staging (robocopy)
│   ├── installer.iss                  # Script Inno Setup 6.x
│   ├── first_run.bat                  # Écran d'info post-installation
│   └── BUILD_README.md               # Instructions de compilation
│
└── Hunyuan3D2_WinPortable/
    ├── RUN.bat                        # Lanceur anglais
    ├── 启动.bat                        # Lanceur chinois
    ├── UPDATE.bat                     # Auto-mise à jour via Git
    ├── assets/branding/               # Icônes, logos, bannière
    │
    ├── WinScripts-GUI/
    │   ├── py/launcher.en.py          # Lanceur GUI PySide6 (EN)
    │   ├── py/launcher.zh.py          # Lanceur GUI PySide6 (ZH)
    │   └── bat/                       # Fichiers batch du lanceur
    │
    └── Hunyuan3D-2.1/                 # Code source de l'application
        ├── gradio_app.py              # Interface web principale (1559 lignes)
        ├── memory_manager.py          # Gestionnaire VRAM GPU
        ├── model_worker.py            # Inférence modèle en arrière-plan
        ├── error_handler.py           # Erreurs structurées + i18n
        ├── api_server.py              # Serveur REST FastAPI
        ├── api_auth.py                # Auth par clé API + limiteur de débit
        ├── api_models.py              # Modèles Pydantic v2 requête/réponse
        ├── cache_manager.py           # Cache LRU de génération (SHA256)
        ├── validators.py              # Validation des entrées
        ├── i18n.py                    # Internationalisation (EN/FR/ZH)
        ├── presets_manager.py         # Préréglages JSON avec protection path traversal
        ├── text2image.py              # HunyuanDiT texte-vers-image
        ├── openai_integration.py      # Compatibilité API OpenAI
        ├── prompt_enhancer.py         # Amélioration IA des prompts
        ├── logger_utils.py            # Journalisation avec capture de flux
        ├── constants.py               # Métadonnées API
        ├── hy3dshape/                 # Pipeline de génération de formes Tencent
        │   ├── pipelines.py           # Pipeline DiT flow matching
        │   ├── rembg.py               # Suppression de fond
        │   └── utils/utils.py         # smart_load_model (auto-téléchargement)
        └── hy3dpaint/                 # Pipeline de textures PBR Tencent
            ├── textureGenPipeline.py  # Pipeline de peinture
            ├── hunyuanpaintpbr/       # Peinture PBR par diffusion
            └── DifferentiableRenderer/# Rastériseur de maillage personnalisé
```

---

## ❓ FAQ

**Q : L'installeur dit « No NVIDIA GPU detected » — puis-je continuer ?**
R : Vous pouvez cliquer « Oui » pour installer quand même, mais Hunyuan3D nécessite CUDA pour l'inférence. Les GPU AMD et Intel ne sont pas supportés.

**Q : Le premier lancement est bloqué sur le téléchargement des modèles — combien de temps ?**
R : Les modèles de base totalisent ~31 Go. À 50 Mbps, comptez ~80 minutes. Le téléchargement est repris automatiquement — en cas d'interruption, il reprend là où il s'est arrêté.

**Q : J'obtiens une erreur Out of Memory (OOM)**
R : Essayez : (1) Baisser le profil MMGP à 3 ou 1 dans le lanceur, (2) Activer « Low VRAM mode », (3) Réduire la résolution octree à 256, (4) Fermer les autres applications GPU.

**Q : Puis-je utiliser ceci commercialement ?**
R : Le modèle Hunyuan3D est sous la Licence Communautaire Tencent. Consultez `LICENSE` pour les termes complets — elle comporte des conditions territoriales et d'usage commercial.

**Q : Comment mettre à jour vers une version plus récente ?**
R : Lancez `UPDATE.bat` — il récupère le dernier code via Git. Les poids des modèles sont séparés et n'ont pas besoin d'être re-téléchargés.

**Q : Quel format d'export utiliser ?**
R : GLB pour la plupart des cas (Blender, Unity, web). OBJ pour les pipelines classiques. STL pour l'impression 3D (sans textures).

---

## 🙏 Crédits

- **[Tencent Hunyuan3D](https://github.com/Tencent/Hunyuan3D-2)** — Modèle IA, pipelines de formes et textures
- **[MMGP](https://github.com/deepbeepmeep/mmgp)** — Gestion mémoire modèle et déchargement GPU
- **[Gradio](https://gradio.app)** — Framework d'interface web
- **[HuggingFace](https://huggingface.co)** — Hébergement de modèles et bibliothèques `transformers` / `diffusers`
- **OneClick3D** — Portable Windows, installeur, lanceur GUI, gestionnaire mémoire, couche API, i18n, gestion d'erreurs

## 📄 Licence

- **Modèle Hunyuan3D 2.1** : [Licence Communautaire Tencent Hunyuan 3D](Hunyuan3D2_WinPortable/Hunyuan3D-2.1/LICENSE)
- **Code wrapper OneClick3D** (installeur, lanceur, gestionnaire mémoire, couche API) : MIT
