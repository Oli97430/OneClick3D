# Hunyuan 3D is licensed under the TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT
# except for the third-party components listed below.
# Hunyuan 3D does not impose any additional limitations beyond what is outlined
# in the repsective licenses of these third-party components.
# Users must comply with all terms and conditions of original licenses of these third-party
# components and must ensure that the usage of the third party components adheres to
# all relevant laws and regulations.

# For avoidance of doubts, Hunyuan 3D means the large language models and
# their software and algorithms, including trained model weights, parameters (including
# optimizer states), machine-learning model code, inference-enabling code, training-enabling code,
# fine-tuning enabling code and other elements of the foregoing made publicly available
# by Tencent in accordance with TENCENT HUNYUAN COMMUNITY LICENSE AGREEMENT.

# Apply torchvision compatibility fix before other imports

import sys
sys.path.insert(0, './hy3dshape')
sys.path.insert(0, './hy3dpaint')

import logging
_init_logger = logging.getLogger(__name__)

from mmgp import offload

try:
    from torchvision_fix import apply_fix
    apply_fix()
except ImportError:
    _init_logger.warning("torchvision_fix module not found, proceeding without compatibility fix")
except Exception as e:
    _init_logger.warning(f"Failed to apply torchvision fix: {e}")

import os
import random
import shutil
import subprocess
import time
import json
from datetime import datetime
from glob import glob
from pathlib import Path

import gradio as gr
import torch
import trimesh
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uuid
import numpy as np

from hy3dshape.utils import logger
from hy3dpaint.convert_utils import create_glb_with_pbr_materials

from i18n import t, set_language

# Import OpenAI integration
try:
    from openai_integration import (init_openai, create_openai_ui, connect_openai, disconnect_openai,
                                   test_openai_connection, clear_openai_history, get_usage_stats)
except ImportError:
    logger.warning("openai_integration module not found, OpenAI features will be disabled")
    def init_openai():
        pass
    def create_openai_ui():
        return (None,) * 10  # 10 Nones to match the number of unpacked outputs
    def connect_openai(*args, **kwargs):
        return None
    def disconnect_openai(*args, **kwargs):
        return None
    def test_openai_connection(*args, **kwargs):
        return None
    def clear_openai_history(*args, **kwargs):
        return None
    def get_usage_stats(*args, **kwargs):
        return None

# Import Prompt Enhancer UI
try:
    from prompt_ui import create_prompt_enhancer_ui
except ImportError:
    logger.warning("prompt_ui module not found, prompt enhancement features will be disabled")
    def create_prompt_enhancer_ui():
        return (None, None, None)

# Phase 1 modules
try:
    from error_handler import handle_generation_error, handle_export_error, format_error_for_ui, CUDAMemoryError
    from validators import ImageValidator, PromptValidator, GenerationParamsValidator
    from memory_manager import get_memory_manager
    HAS_PHASE1_MODULES = True
except ImportError:
    logger.warning("Phase 1 modules not found (error_handler/validators/memory_manager)")
    HAS_PHASE1_MODULES = False
    def handle_generation_error(stage=""):
        def decorator(func): return func
        return decorator
    def handle_export_error(func): return func
    def format_error_for_ui(e): return str(e)
    def get_memory_manager(**kwargs): return None

# Phase 3 modules
try:
    from presets_manager import list_presets, load_preset, save_preset, delete_preset
    HAS_PRESETS = True
except ImportError:
    HAS_PRESETS = False
    def list_presets(): return []
    def load_preset(name): return None
    def save_preset(name, params): return "Presets unavailable"
    def delete_preset(name): return "Presets unavailable"

# File used to persist metadata for generated images
GENERATED_IMAGES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_images.json")

def save_generated_image_metadata(prompt, image_path, generation_params=None):
    """Persist metadata for a generated image."""
    if not os.path.exists(image_path):
        return

    metadata = load_generated_images_metadata()

    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "prompt": prompt,
        "image_path": image_path,
        "generation_params": generation_params or {}
    }

    # Prepend (most recent first) and keep only the last 50 entries
    metadata.insert(0, entry)
    metadata = metadata[:50]

    try:
        with open(GENERATED_IMAGES_FILE, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
    except OSError as e:
        logger.warning(f"Could not write {GENERATED_IMAGES_FILE}: {e}")

    return metadata

def load_generated_images_metadata():
    """Load the persisted metadata for generated images."""
    if os.path.exists(GENERATED_IMAGES_FILE):
        try:
            with open(GENERATED_IMAGES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"Could not read {GENERATED_IMAGES_FILE}: {e}")
            return []
    return []

def get_generated_images_for_gallery():
    """Return the list of [path, prompt] pairs for the gallery — only real generations."""
    metadata = load_generated_images_metadata()

    valid_images = []
    for entry in metadata:
        if os.path.exists(entry['image_path']):
            # Keep only images that came from the generator (not sample assets)
            image_path = entry['image_path']
            if 'generated_gallery' in image_path or 'txt_generated_' in image_path:
                valid_images.append([image_path, entry['prompt']])

    # Most recent first (timestamps are embedded in filenames)
    valid_images.sort(key=lambda x: x[0], reverse=True)

    return valid_images

def refresh_generated_gallery():
    """Refresh the generated-images gallery."""
    return get_generated_images_for_gallery()


# Stable gallery folder (relative to this script, not CWD)
_GALLERY_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_gallery")
os.makedirs(_GALLERY_FOLDER, exist_ok=True)

# Allow Gradio to serve thumbnails from the gallery folder.
# When the app is mounted via gr.mount_gradio_app() (instead of demo.launch(allowed_paths=...)),
# set_static_paths is the only way to whitelist absolute paths outside CWD — without this,
# the Gallery component receives the entries but the browser silently fails to load each image.
try:
    gr.set_static_paths(paths=[_GALLERY_FOLDER])
except (AttributeError, TypeError):
    # Older Gradio versions (<4.21) don't have set_static_paths — gracefully skip.
    logger.debug("gr.set_static_paths unavailable (Gradio < 4.21?); gallery may not display.")


def _save_gallery_thumbnail(caption, seed, steps, octree_resolution, guidance_scale, mesh_path, image=None):
    """Persist a gallery thumbnail + metadata for a generation. Returns None on failure.

    If `image` (the actual generated/input PIL image) is provided, a resized copy of
    THAT image is stored as the thumbnail — this is what the user actually generated.
    The Gallery component shows the prompt as a caption separately, so no text overlay
    is needed. Only when no image is available do we fall back to a text-only card.
    """
    if not caption or not caption.strip():
        return
    try:
        # _GALLERY_FOLDER already created at module load, but re-ensure on each save
        # in case the directory was deleted at runtime.
        os.makedirs(_GALLERY_FOLDER, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        gallery_image_path = os.path.join(_GALLERY_FOLDER, f"txt_generated_{timestamp}.png")

        from PIL import Image as _Image, ImageDraw, ImageFont

        if isinstance(image, _Image.Image):
            # Store a thumbnail of the REAL generated image (AI image for Text->3D,
            # or the input image for Image->3D). This is the visual the user expects.
            thumb = image.convert("RGB").copy()
            thumb.thumbnail((512, 512), _Image.LANCZOS)
            thumb.save(gallery_image_path)
        else:
            # Fallback: text-only placeholder card when no source image is available.
            placeholder_img = _Image.new('RGB', (512, 512), color=(240, 248, 255))
            draw = ImageDraw.Draw(placeholder_img)

            try:
                font = ImageFont.load_default()
            except Exception:
                font = None

            draw.text((50, 50), t("gallery.caption_title"), fill='darkblue', font=font)

            text_lines = [caption[i:i+40] for i in range(0, len(caption), 40)]
            y_offset = 120
            for line in text_lines[:6]:
                draw.text((50, y_offset), line, fill='black', font=font)
                y_offset += 30

            draw.text((50, 350), f"Seed: {seed}", fill='darkgreen', font=font)
            draw.text((50, 380), f"Steps: {steps}", fill='darkgreen', font=font)
            draw.text((50, 410), t("gallery.caption_resolution", octree_resolution=octree_resolution), fill='darkgreen', font=font)
            draw.text((50, 450), t("gallery.caption_date", date=timestamp[:10]), fill='gray', font=font)

            placeholder_img.save(gallery_image_path)

        generation_params = {
            "steps": steps,
            "guidance_scale": guidance_scale,
            "seed": seed,
            "octree_resolution": octree_resolution,
            "type": "text_to_3d",
            "mesh_file": mesh_path,
        }
        save_generated_image_metadata(caption, gallery_image_path, generation_params)
    except Exception as e:
        logger.warning(f"Could not save gallery thumbnail: {e}")

MAX_SEED = 2**32 - 1  # Match api_models.py / validators.py

# No-op `spaces.GPU` decorator stub so code written for HF Spaces runs locally.
class spaces:
    class GPU:
        def __init__(self, duration=60):
            self.duration = duration
        def __call__(self, func):
            return func

def replace_property_getter(instance, property_name, new_getter):
    # Get the original class and property
    original_class = type(instance)
    original_property = getattr(original_class, property_name)

    # Create a custom subclass for this instance
    custom_class = type(f'Custom{original_class.__name__}', (original_class,), {})

    # Create a new property with the new getter but same setter
    new_property = property(new_getter, original_property.fset)
    setattr(custom_class, property_name, new_property)

    # Change the instance's class
    instance.__class__ = custom_class

    return instance

def get_example_img_list():
    """
    Load and return a sorted list of example image file paths.

    Searches recursively for PNG images under the './assets/example_images/' directory.

    Returns:
        list[str]: Sorted list of file paths to example PNG images.
    """
    logger.info('Loading example img list ...')
    return sorted(glob('./assets/example_images/**/*.png', recursive=True))

def get_example_txt_list():
    """
    Load and return a list of example text prompts.

    Reads lines from the './assets/example_prompts.txt' file, stripping whitespace.

    Returns:
        list[str]: List of example text prompts.
    """
    logger.info('Loading example txt list ...')
    txt_list = list()
    with open('./assets/example_prompts.txt', encoding='utf-8') as f:
        for line in f:
            txt_list.append(line.strip())
    return txt_list

def gen_save_folder(max_size=200):
    """
    Generate a new save folder inside SAVE_DIR, maintaining a maximum number of folders.

    If the number of existing folders in SAVE_DIR exceeds `max_size`, the oldest folder is removed.

    Args:
        max_size (int, optional): Maximum number of folders to keep in SAVE_DIR. Defaults to 200.

    Returns:
        str: Path to the newly created save folder.
    """
    os.makedirs(SAVE_DIR, exist_ok=True)
    dirs = [f for f in Path(SAVE_DIR).iterdir() if f.is_dir()]
    if len(dirs) >= max_size:
        oldest_dir = min(dirs, key=lambda x: x.stat().st_ctime)
        try:
            shutil.rmtree(oldest_dir)
        except Exception:
            pass  # Another process may have already deleted it
        logger.info(f"Removed the oldest folder: {oldest_dir}")
    new_folder = os.path.join(SAVE_DIR, str(uuid.uuid4()))
    os.makedirs(new_folder, exist_ok=True)
    logger.info(f"Created new folder: {new_folder}")
    return new_folder

# Removed complex PBR conversion functions - using simple trimesh-based conversion
def export_mesh(mesh, save_folder, textured=False, file_type='stl'):
    """
    Export a mesh to a file in the specified folder, optionally including textures.

    Args:
        mesh (trimesh.Trimesh): The mesh object to export.
        save_folder (str): Directory path where the mesh file will be saved.
        textured (bool, optional): Whether to include textures/normals in the export. Defaults to False.
        file_type (str, optional): File format to export ('glb', 'obj', or 'stl' supported). Defaults to 'stl'.

    Returns:
        str: The full path to the exported mesh file.
    """
    # Validate file type, default to glb if unknown
    if file_type is None or file_type not in ['glb', 'obj', 'ply', 'stl']:
        logger.warning("Invalid file type: %s, defaulting to 'glb'", file_type)
        file_type = 'glb'

    if textured:
        path = os.path.join(save_folder, f'textured_mesh.{file_type}')
    else:
        path = os.path.join(save_folder, f'white_mesh.{file_type}')
    if file_type == 'stl':
        mesh.export(path)
    elif file_type in ['glb', 'obj']:
        mesh.export(path, include_normals=textured)
    else:
        mesh.export(path)

    # Also export as GLB for web viewer compatibility (skip if already GLB)
    if file_type != 'glb':
        glb_path = os.path.join(save_folder, 'textured_mesh.glb' if textured else 'white_mesh.glb')
        mesh.export(glb_path, include_normals=textured)

    return path

def quick_convert_with_obj2gltf(obj_path: str, glb_path: str) -> bool:
    # Perform OBJ-to-GLB conversion with PBR textures
    textures = {
        'albedo': obj_path.replace('.obj', '.jpg'),
        'metallic': obj_path.replace('.obj', '_metallic.jpg'),
        'roughness': obj_path.replace('.obj', '_roughness.jpg')
        }
    try:
        create_glb_with_pbr_materials(obj_path, textures, glb_path)
        return True
    except Exception as e:
        logger.warning(f"GLB conversion failed: {e}")
        return False

def randomize_seed_fn(seed: int, randomize_seed: bool) -> int:
    if randomize_seed:
        seed = random.randint(0, MAX_SEED)
    return seed

def build_model_viewer_html(save_folder, height=660, width=790, textured=False):
    # Remove first folder from path to make relative path
    if textured:
        related_path = f"./textured_mesh.glb"
        template_name = './assets/modelviewer-textured-template.html'
        output_html_path = os.path.join(save_folder, f'textured_mesh.html')
    else:
        related_path = f"./white_mesh.glb"
        template_name = './assets/modelviewer-template.html'
        output_html_path = os.path.join(save_folder, f'white_mesh.html')
    offset = 50 if textured else 10
    with open(os.path.join(CURRENT_DIR, template_name), 'r', encoding='utf-8') as f:
        template_html = f.read()

    with open(output_html_path, 'w', encoding='utf-8') as f:
        template_html = template_html.replace('#height#', f'{height - offset}')
        template_html = template_html.replace('#width#', f'{width}')
        template_html = template_html.replace('#src#', f'{related_path}')
        f.write(template_html)

    rel_path = os.path.relpath(output_html_path, SAVE_DIR)
    iframe_tag = f'<iframe src="/static/{rel_path}" \
height="{height}" width="100%" frameborder="0"></iframe>'
    logger.debug(f'Find html file {output_html_path}, \
{os.path.exists(output_html_path)}, relative HTML path is /static/{rel_path}')

    return f"""
        <div style='height: {height}; width: 100%;'>
        {iframe_tag}
        </div>
    """

def _batch_generate(files, steps, cfg, seed_val, octree, rembg, chunks, rand_seed, progress=gr.Progress()):
    """Generate 3D models for a batch of images and return a ZIP file."""
    import zipfile
    import tempfile
    from PIL import Image

    if not files:
        return t("error.no_file_provided"), None

    results = []
    status_lines = []

    for i, file_obj in enumerate(files):
        file_name = os.path.basename(file_obj.name) if hasattr(file_obj, 'name') else f"image_{i}"
        progress(i / len(files), desc=f"Image {i+1}/{len(files)}: {file_name}")
        try:
            image = Image.open(file_obj.name).convert("RGB")
            mesh, main_image, save_folder, stats, seed_used = _gen_shape(
                image=image,
                steps=steps,
                guidance_scale=cfg,
                seed=seed_val,
                octree_resolution=octree,
                check_box_rembg=rembg,
                num_chunks=chunks,
                randomize_seed=rand_seed
            )
            base_name = os.path.splitext(file_name)[0]
            export_path = os.path.join(save_folder, f"batch_{base_name}.glb")
            mesh.export(export_path)
            results.append((export_path, f"batch_{base_name}.glb"))
            status_lines.append(f"✓ {file_name}")
        except Exception as e:
            status_lines.append(f"✗ {file_name}: {e}")

    progress(1.0, desc=t("progress.zip_creating"))

    if not results:
        return "\n".join(status_lines) + "\n\n" + t("error.no_model_generated"), None

    zip_fd, zip_path = tempfile.mkstemp(suffix=".zip", prefix="batch_output_")
    os.close(zip_fd)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path, arc_name in results:
            if os.path.exists(file_path):
                zf.write(file_path, arc_name)

    summary = "\n".join(status_lines)
    summary += t("status.batch_summary", ok=len(results), total=len(files))
    return summary, zip_path


@handle_generation_error(stage="shape generation")
@spaces.GPU(duration=60)
def _gen_shape(
    caption=None,
    image=None,
    mv_image_front=None,
    mv_image_back=None,
    mv_image_left=None,
    mv_image_right=None,
    steps=50,
    guidance_scale=7.5,
    seed=1234,
    octree_resolution=256,
    check_box_rembg=False,
    num_chunks=200000,
    randomize_seed: bool = False,
    progress=gr.Progress(track_tqdm=True),
):
    progress(0, desc="Initialisation...")
    if not MV_MODE and image is None and caption is None:
        raise gr.Error("Please provide either a caption or an image.")
    if MV_MODE:
        if mv_image_front is None and mv_image_back is None \
            and mv_image_left is None and mv_image_right is None:
            raise gr.Error("Please provide at least one view image.")
        image = {}
        if mv_image_front:
            image['front'] = mv_image_front
        if mv_image_back:
            image['back'] = mv_image_back
        if mv_image_left:
            image['left'] = mv_image_left
        if mv_image_right:
            image['right'] = mv_image_right

    seed = int(randomize_seed_fn(seed, randomize_seed))

    # Input validation
    if HAS_PHASE1_MODULES:
        if image is not None and not isinstance(image, dict):
            img_result = ImageValidator.validate(image)
            if not img_result.valid:
                raise gr.Error(img_result.error)
            image = img_result.value
        if caption is not None and image is None and not MV_MODE:
            prompt_result = PromptValidator.validate(caption)
            if not prompt_result.valid:
                raise gr.Error(prompt_result.error)
            caption = prompt_result.value

    octree_resolution = int(octree_resolution)
    if caption: logger.info(f"prompt is {caption}")
    save_folder = gen_save_folder()
    stats = {
        'model': {
            'shapegen': f'{args.model_path}/{args.subfolder}',
            'texgen': f'{args.texgen_model_path}',
        },
        'params': {
            'caption': caption,
            'steps': steps,
            'guidance_scale': guidance_scale,
            'seed': seed,
            'octree_resolution': octree_resolution,
            'check_box_rembg': check_box_rembg,
            'num_chunks': num_chunks,
        }
    }
    time_meta = {}

    if image is None:
        start_time = time.time()
        try:
            image = t2i_worker(caption)
        except Exception as e:
            raise gr.Error(f"Text to 3D is disable. \
            Please enable it by `python gradio_app.py --enable_t23d`.")
        time_meta['text2image'] = time.time() - start_time

    # remove disk io to make responding faster, uncomment at your will.
    # image.save(os.path.join(save_folder, 'input.png'))
    progress(0.05, desc="Processing image...")
    if MV_MODE:
        start_time = time.time()
        for k, v in image.items():
            if check_box_rembg or v.mode == "RGB":
                img = rmbg_worker(v.convert('RGB'))
                image[k] = img
        time_meta['remove background'] = time.time() - start_time
    else:
        if check_box_rembg or image.mode == "RGB":
            start_time = time.time()
            image = rmbg_worker(image.convert('RGB'))
            time_meta['remove background'] = time.time() - start_time

    # remove disk io to make responding faster, uncomment at your will.
    # image.save(os.path.join(save_folder, 'rembg.png'))

    # image to white model
    start_time = time.time()
    progress(0.15, desc=t("progress.shape_generating"))
    generator = torch.Generator()
    generator = generator.manual_seed(int(seed))
    _mem = get_memory_manager()
    _ctx = _mem.generation_context("shape") if _mem else None
    if _ctx: _ctx.__enter__()
    try:
        outputs = i23d_worker(
            image=image,
            num_inference_steps=steps,
            guidance_scale=guidance_scale,
            generator=generator,
            octree_resolution=octree_resolution,
            num_chunks=num_chunks,
            output_type='mesh'
        )
    except BaseException:
        import sys
        if _ctx: _ctx.__exit__(*sys.exc_info())
        raise
    else:
        if _ctx: _ctx.__exit__(None, None, None)
    time_meta['shape generation'] = time.time() - start_time
    logger.info("---Shape generation takes %s seconds ---" % (time.time() - start_time))
    progress(0.85, desc="Post-processing mesh...")
    tmp_start = time.time()
    mesh = export_to_trimesh(outputs)[0]
    time_meta['export to trimesh'] = time.time() - tmp_start

    stats['number_of_faces'] = mesh.faces.shape[0]
    stats['number_of_vertices'] = mesh.vertices.shape[0]

    stats['time'] = time_meta
    main_image = image if not MV_MODE else image['front']
    progress(1.0, desc=t("progress.shape_ready"))
    return mesh, main_image, save_folder, stats, seed

@handle_generation_error(stage="textured generation")
@spaces.GPU(duration=60)
def generation_all(
    caption=None,
    image=None,
    mv_image_front=None,
    mv_image_back=None,
    mv_image_left=None,
    mv_image_right=None,
    steps=50,
    guidance_scale=7.5,
    seed=1234,
    octree_resolution=256,
    check_box_rembg=False,
    num_chunks=200000,
    randomize_seed: bool = False,
    progress=gr.Progress(track_tqdm=True),
):
    progress(0, desc=t("progress.full_start"))
    start_time_0 = time.time()
    mesh, image, save_folder, stats, seed = _gen_shape(
        caption,
        image,
        mv_image_front=mv_image_front,
        mv_image_back=mv_image_back,
        mv_image_left=mv_image_left,
        mv_image_right=mv_image_right,
        steps=steps,
        guidance_scale=guidance_scale,
        seed=seed,
        octree_resolution=octree_resolution,
        check_box_rembg=check_box_rembg,
        num_chunks=num_chunks,
        randomize_seed=randomize_seed,
        progress=progress,
    )
    path = export_mesh(mesh, save_folder, textured=False)

    logger.debug(path)
    logger.debug('='*40)

    # tmp_time = time.time()
    # mesh = floater_remove_worker(mesh)
    # mesh = degenerate_face_remove_worker(mesh)
    # logger.info("---Postprocessing takes %s seconds ---" % (time.time() - tmp_time))
    # stats['time']['postprocessing'] = time.time() - tmp_time

    tmp_time = time.time()
    mesh = face_reduce_worker(mesh)

    path = export_mesh(mesh, save_folder, textured=False, file_type='obj')

    logger.info("---Face Reduction takes %s seconds ---" % (time.time() - tmp_time))
    stats['time']['face reduction'] = time.time() - tmp_time

    tmp_time = time.time()
    progress(0.5, desc=t("progress.textures_generating"))
    text_path = os.path.join(save_folder, f'textured_mesh.obj')
    path_textured = tex_pipeline(mesh_path=path, image_path=image, output_mesh_path=text_path, save_glb=False)

    logger.info("---Texture Generation takes %s seconds ---" % (time.time() - tmp_time))
    stats['time']['texture generation'] = time.time() - tmp_time

    tmp_time = time.time()
    progress(0.9, desc="GLB conversion...")
    # Convert textured OBJ to GLB for export and web viewer
    glb_path_textured = os.path.join(save_folder, 'textured_mesh.glb')
    conversion_success = quick_convert_with_obj2gltf(path_textured, glb_path_textured)

    if not conversion_success:
        # Fallback: use trimesh to create GLB
        mesh_textured = trimesh.load(path_textured)
        mesh_textured.export(glb_path_textured, include_normals=True)

    logger.info("---Convert textured OBJ to GLB takes %s seconds ---" % (time.time() - tmp_time))
    stats['time']['convert textured OBJ to GLB'] = time.time() - tmp_time
    stats['time']['total'] = time.time() - start_time_0
    model_viewer_html_textured = build_model_viewer_html(save_folder,
                                                         height=HTML_HEIGHT,
                                                         width=HTML_WIDTH, textured=True)
    _mem = get_memory_manager()
    if _mem:
        _mem.clear_cache()
    elif args.low_vram_mode:
        torch.cuda.empty_cache()
    # Save gallery thumbnail for text-to-3D generations (use the real generated image)
    _save_gallery_thumbnail(caption, seed, steps, octree_resolution, guidance_scale, glb_path_textured, image)

    progress(1.0, desc=t("progress.textured_ready"))
    return (
        gr.update(value=path),
        gr.update(value=glb_path_textured),
        model_viewer_html_textured,
        stats,
        seed,
    )

@spaces.GPU(duration=60)
def shape_generation(
    caption=None,
    image=None,
    mv_image_front=None,
    mv_image_back=None,
    mv_image_left=None,
    mv_image_right=None,
    steps=50,
    guidance_scale=7.5,
    seed=1234,
    octree_resolution=256,
    check_box_rembg=False,
    num_chunks=200000,
    randomize_seed: bool = False,
    progress=gr.Progress(track_tqdm=True),
):
    start_time_0 = time.time()
    mesh, image, save_folder, stats, seed = _gen_shape(
        caption,
        image,
        mv_image_front=mv_image_front,
        mv_image_back=mv_image_back,
        mv_image_left=mv_image_left,
        mv_image_right=mv_image_right,
        steps=steps,
        guidance_scale=guidance_scale,
        seed=seed,
        octree_resolution=octree_resolution,
        check_box_rembg=check_box_rembg,
        num_chunks=num_chunks,
        randomize_seed=randomize_seed,
        progress=progress,
    )
    stats['time']['total'] = time.time() - start_time_0
    mesh.metadata['extras'] = stats

    path = export_mesh(mesh, save_folder, textured=False)
    model_viewer_html = build_model_viewer_html(save_folder, height=HTML_HEIGHT, width=HTML_WIDTH)
    
    # Save gallery thumbnail for text-to-3D generations (use the real generated image)
    _save_gallery_thumbnail(caption, seed, steps, octree_resolution, guidance_scale, path, image)

    if args.low_vram_mode:
        torch.cuda.empty_cache()
    return (
        gr.update(value=path),
        model_viewer_html,
        stats,
        seed,
    )


def build_app():
    # Initialize OpenAI at startup
    init_openai()

    title = 'OneClick3D: High Resolution Textured 3D Assets Generation'
    if MV_MODE:
        title = 'OneClick3D-mv: Image to 3D Generation with 1-4 Views'
    if 'mini' in args.subfolder:
        title = t("ui.title_mini")

    title = 'OneClick3D-2.1'

    if TURBO_MODE:
        title = title.replace(':', '-Turbo: Fast ')

    title_html = f"""
    <div style="font-size: 2em; font-weight: bold; text-align: center; margin-bottom: 5px">

    {title}
    </div>
    <div align="center">
    100% FREE • 100% OFFLINE
    </div>
    """
    custom_css = """
    .app.svelte-wpkpf6.svelte-wpkpf6:not(.fill_width) {
        max-width: 1480px;
    }
    .mv-image button .wrap {
        font-size: 10px;
    }

    .mv-image .icon-wrap {
        width: 20px;
    }

    #app-banner { margin: 0 auto; }
    #app-banner img {
        width: auto !important;
        max-width: 100% !important;
        height: 260px !important;
        max-height: 260px !important;
        object-fit: contain !important;
        display: block;
        margin: 0 auto;
    }

    """

    _favicon = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'branding', 'favicon_lg.png')
    _favicon_path = _favicon if os.path.exists(_favicon) else None

    with gr.Blocks(theme=gr.themes.Base(), title='OneClick3D-2.1', analytics_enabled=False, css=custom_css) as demo:
        demo.favicon_path = _favicon_path
        _banner = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'branding', 'banner.png')
        if os.path.exists(_banner):
            gr.Image(value=_banner, show_label=False, show_download_button=False,
                     show_fullscreen_button=False, interactive=False, height=260,
                     container=False, elem_id="app-banner")
        gr.HTML(title_html)

        # Startup status — confirms model is ready when the page loads
        model_status = gr.HTML(
            value='<div style="text-align:center;color:#aaa;font-size:0.85em;padding:2px 0;">Loading...</div>'
        )

        def _on_startup():
            """Called on page load — confirms model is ready (loaded synchronously at startup)."""
            return '<div style="text-align:center;color:#4caf50;font-size:0.85em;padding:2px 0;">&#10003; Model loaded and ready</div>'

        demo.load(fn=_on_startup, inputs=[], outputs=[model_status])

        with gr.Row():
            with gr.Column(scale=3):
                with gr.Tabs(selected='tab_img_prompt') as tabs_prompt:
                    with gr.Tab('Image Prompt', id='tab_img_prompt', visible=not MV_MODE) as tab_ip:
                        image = gr.Image(label='Image', type='pil', image_mode='RGBA', height=290)
                        # Hidden caption — used as empty text input for the Image Prompt path
                        caption = gr.Textbox(visible=False, value="")

                        # Generation buttons — Image Prompt tab
                        with gr.Row():
                            btn_img = gr.Button(value='🚀 Gen Shape', variant='primary', min_width=120)
                            btn_img_all = gr.Button(value='🎨 Gen Textured Shape',
                                                    variant='primary',
                                                    visible=HAS_TEXTUREGEN,
                                                    min_width=150)

                    with gr.Tab('Text Prompt', id='tab_txt_prompt', visible=HAS_T2I and not MV_MODE) as tab_tp:
                        caption_text = gr.Textbox(
                            label='Text Prompt',
                            placeholder=t("ui.text_prompt_placeholder"),
                            info=t("ui.text_prompt_info"),
                        )

                        # OpenAI integration UI
                        openai_ui, api_key_input, connect_btn, disconnect_btn, connection_status, test_btn, clear_btn, usage_btn, usage_display, openai_history = create_openai_ui()

                        # Prompt enhancement UI
                        with gr.Accordion(t("ui.accordion_prompt_enhancer"), open=True):
                            prompt_enhancer_ui, auto_copy_btn, enhanced_english_prompt = create_prompt_enhancer_ui()

                            auto_copy_btn.click(
                                fn=lambda p: p,
                                inputs=[enhanced_english_prompt],
                                outputs=[caption_text]
                            )

                        # Generation buttons — Text Prompt tab
                        with gr.Row():
                            btn = gr.Button(value='🚀 Gen Shape', variant='primary', min_width=120)
                            btn_all = gr.Button(value='🎨 Gen Textured Shape',
                                                variant='primary',
                                                visible=HAS_TEXTUREGEN,
                                                min_width=150)

                    with gr.Tab('MultiView Prompt', visible=MV_MODE) as tab_mv:
                        # gr.Label('Please upload at least one front image.')
                        # Hidden components for wiring (not used in MultiView mode)
                        caption_mv = gr.Textbox(visible=False, value="")
                        image_mv = gr.Image(visible=False)
                        with gr.Row():
                            mv_image_front = gr.Image(label='Front', type='pil', image_mode='RGBA', height=140,
                                                      min_width=100, elem_classes='mv-image')
                            mv_image_back = gr.Image(label='Back', type='pil', image_mode='RGBA', height=140,
                                                     min_width=100, elem_classes='mv-image')
                        with gr.Row():
                            mv_image_left = gr.Image(label='Left', type='pil', image_mode='RGBA', height=140,
                                                     min_width=100, elem_classes='mv-image')
                            mv_image_right = gr.Image(label='Right', type='pil', image_mode='RGBA', height=140,
                                                      min_width=100, elem_classes='mv-image')
                        
                        # Generation buttons — MultiView tab
                        with gr.Row():
                            btn_mv = gr.Button(value='🚀 Gen Shape', variant='primary', min_width=120)
                            btn_mv_all = gr.Button(value='🎨 Gen Textured Shape',
                                                   variant='primary',
                                                   visible=HAS_TEXTUREGEN,
                                                   min_width=150)
                        
                        # Output file components
                        with gr.Group():
                            file_out = gr.File(label="File", visible=False)
                            file_out2 = gr.File(label="File", visible=False)
                    
                    with gr.Tabs(selected='tab_options' if TURBO_MODE else 'tab_export'):
                        with gr.Tab("Options", id='tab_options', visible=TURBO_MODE):
                            gen_mode = gr.Radio(
                                label='Generation Mode',
                                info='Recommendation: Turbo for most cases, \
Fast for very complex cases, Standard seldom use.',
                                choices=['Turbo', 'Fast', 'Standard'], 
                                value='Turbo')
                            decode_mode = gr.Radio(
                                label='Decoding Mode',
                                info='The resolution for exporting mesh from generated vectset',
                                choices=['Low', 'Standard', 'High'],
                                value='Standard')
                        with gr.Tab('Advanced Options', id='tab_advanced_options'):
                            with gr.Row():
                                check_box_rembg = gr.Checkbox(
                                    value=False, 
                                    label='Remove Background', 
                                    min_width=100)
                                randomize_seed = gr.Checkbox(
                                    label="Randomize seed", 
                                    value=False, 
                                    min_width=100)
                            seed = gr.Slider(
                                label="Seed",
                                minimum=0,
                                maximum=MAX_SEED,
                                step=1,
                                value=1234,
                                min_width=100,
                            )
                            with gr.Row():
                                num_steps = gr.Slider(maximum=100,
                                                      minimum=1,
                                                      value=5 if 'turbo' in args.subfolder else 30,
                                                      step=1, label='Inference Steps')
                                octree_resolution = gr.Slider(maximum=512, 
                                                              minimum=16, 
                                                              value=256, 
                                                              label='Octree Resolution')
                            with gr.Row():
                                cfg_scale = gr.Number(value=5.0, label='Guidance Scale', min_width=100)
                                num_chunks = gr.Slider(maximum=5000000, minimum=1000, value=8000,
                                                   label='Number of Chunks', min_width=100)
                        with gr.Tab("Presets", id='tab_presets'):
                            with gr.Row():
                                preset_dropdown = gr.Dropdown(
                                    choices=list_presets(),
                                    label="Preset",
                                    scale=3
                                )
                                btn_load_preset = gr.Button("Load", scale=1, variant="secondary")
                                btn_delete_preset = gr.Button("Delete", scale=1, variant="stop")
                            with gr.Row():
                                preset_name_input = gr.Textbox(label="Preset name", placeholder="My preset...", scale=3)
                                btn_save_preset = gr.Button("Save", scale=1, variant="primary")
                            preset_status = gr.Textbox(label="Status", interactive=False, max_lines=1)
                        with gr.Tab("Export", id='tab_export'):
                            with gr.Row():
                                file_type = gr.Dropdown(label='File Type', 
                                                        choices=SUPPORTED_FORMATS,
                                                        value='stl', min_width=100)
                                reduce_face = gr.Checkbox(label='Simplify Mesh', 
                                                          value=False, min_width=100)
                                export_texture = gr.Checkbox(label='Include Texture', value=False,
                                                             visible=False, min_width=100)
                            target_face_num = gr.Slider(maximum=1000000, minimum=100, value=10000,
                                                        label='Target Face Number')
                            with gr.Row():
                                confirm_export = gr.Button(value="Transform", min_width=100)
                                file_export = gr.DownloadButton(label="Download", variant='primary',
                                                            interactive=False, min_width=100)

            with gr.Column(scale=6):
                with gr.Tabs(selected='gen_mesh_panel') as tabs_output:
                    with gr.Tab('Generated Mesh', id='gen_mesh_panel'):
                        html_gen_mesh = gr.HTML(HTML_OUTPUT_PLACEHOLDER, label='Output')
                    with gr.Tab('Exporting Mesh', id='export_mesh_panel'):
                        html_export_mesh = gr.HTML(HTML_OUTPUT_PLACEHOLDER, label='Output')
                    with gr.Tab('Mesh Statistic', id='stats_panel'):
                        stats = gr.Json({}, label='Mesh Stats')

            with gr.Column(scale=3 if MV_MODE else 2):
                with gr.Tabs(selected='tab_txt_gallery') as gallery:
                    with gr.Tab('Text to 3D Gallery', id='tab_txt_gallery', visible=True) as tab_gt:
                        generated_gallery = gr.Gallery(
                            label=t("ui.gallery_previous"),
                            value=get_generated_images_for_gallery(),
                            show_label=True,
                            elem_id="generated_images_gallery",
                            columns=3,
                            rows=3,
                            height="auto",
                            allow_preview=True,
                            show_share_button=False
                        )
                        refresh_gallery_btn = gr.Button("🔄 Refresh gallery", variant="secondary", size="sm")

        with gr.Tab("Batch"):
            gr.Markdown(t("ui.batch_heading"))
            with gr.Row():
                batch_files = gr.File(
                    file_count="multiple",
                    file_types=["image"],
                    label="Source images (PNG, JPG, WebP...)"
                )
            batch_btn = gr.Button(t("ui.batch_button"), variant="primary")
            batch_status = gr.Textbox(label="Progress", interactive=False, lines=4)
            batch_zip_output = gr.File(label=t("ui.batch_zip_label"))

            batch_btn.click(
                fn=_batch_generate,
                inputs=[batch_files, num_steps, cfg_scale, seed, octree_resolution, check_box_rembg, num_chunks, randomize_seed],
                outputs=[batch_status, batch_zip_output]
            )

        tab_ip.select(fn=lambda: gr.update(selected='tab_txt_gallery'), outputs=gallery)


        # Image Prompt button connections
        btn_img.click(
            shape_generation,
            inputs=[
                caption,
                image,
                mv_image_front,
                mv_image_back,
                mv_image_left,
                mv_image_right,
                num_steps,
                cfg_scale,
                seed,
                octree_resolution,
                check_box_rembg,
                num_chunks,
                randomize_seed,
            ],
            outputs=[file_out, html_gen_mesh, stats, seed]
        ).then(
            lambda: (gr.update(visible=False, value=False), gr.update(interactive=True), gr.update(interactive=True),
                     gr.update(interactive=False)),
            outputs=[export_texture, reduce_face, confirm_export, file_export],
        ).then(
            lambda: gr.update(selected='gen_mesh_panel'),
            outputs=[tabs_output],
        )


        # "Gen Textured Shape" button connection (Image Prompt)
        btn_img_all.click(
            generation_all,
            inputs=[
                caption,
                image,
                mv_image_front,
                mv_image_back,
                mv_image_left,
                mv_image_right,
                num_steps,
                cfg_scale,
                seed,
                octree_resolution,
                check_box_rembg,
                num_chunks,
                randomize_seed,
            ],
            outputs=[file_out, file_out2, html_gen_mesh, stats, seed]
        ).then(
            lambda: (gr.update(visible=True, value=True), gr.update(interactive=False), gr.update(interactive=True),
                     gr.update(interactive=False)),
            outputs=[export_texture, reduce_face, confirm_export, file_export],
        ).then(
            lambda: gr.update(selected='gen_mesh_panel'),
            outputs=[tabs_output],
        )

        # Text Prompt button connections
        if HAS_T2I:
            btn.click(
                shape_generation,
                inputs=[
                    caption_text,
                    image,
                    mv_image_front,
                    mv_image_back,
                    mv_image_left,
                    mv_image_right,
                    num_steps,
                    cfg_scale,
                    seed,
                    octree_resolution,
                    check_box_rembg,
                    num_chunks,
                    randomize_seed,
                ],
                outputs=[file_out, html_gen_mesh, stats, seed]
            ).then(
                lambda: (gr.update(visible=False, value=False), gr.update(interactive=True), gr.update(interactive=True),
                         gr.update(interactive=False)),
                outputs=[export_texture, reduce_face, confirm_export, file_export],
            ).then(
                lambda: gr.update(selected='gen_mesh_panel'),
                outputs=[tabs_output],
            ).then(
                refresh_generated_gallery,
                outputs=[generated_gallery],
            )

            btn_all.click(
                generation_all,
                inputs=[
                    caption_text,
                    image,
                    mv_image_front,
                    mv_image_back,
                    mv_image_left,
                    mv_image_right,
                    num_steps,
                    cfg_scale,
                    seed,
                    octree_resolution,
                    check_box_rembg,
                    num_chunks,
                    randomize_seed,
                ],
                outputs=[file_out, file_out2, html_gen_mesh, stats, seed]
            ).then(
                lambda: (gr.update(visible=True, value=True), gr.update(interactive=False), gr.update(interactive=True),
                         gr.update(interactive=False)),
                outputs=[export_texture, reduce_face, confirm_export, file_export],
            ).then(
                lambda: gr.update(selected='gen_mesh_panel'),
                outputs=[tabs_output],
            ).then(
                refresh_generated_gallery,
                outputs=[generated_gallery],
            )

            # OpenAI connections
            connect_btn.click(
                fn=connect_openai,
                inputs=[api_key_input],
                outputs=[connection_status, api_key_input]
            )

            disconnect_btn.click(
                fn=disconnect_openai,
                inputs=[],
                outputs=[connection_status, api_key_input]
            )

            test_btn.click(
                fn=test_openai_connection,
                inputs=[],
                outputs=[connection_status]
            )

            clear_btn.click(
                fn=clear_openai_history,
                inputs=[],
                outputs=[openai_history]
            )

            usage_btn.click(
                fn=get_usage_stats,
                inputs=[],
                outputs=[usage_display]
            )

        def _save_preset_handler(name, steps, cfg, seed, octree, rembg, chunks, rand_seed):
            params = {
                'steps': steps, 'cfg_scale': cfg, 'seed': seed,
                'octree_resolution': octree, 'check_box_rembg': rembg,
                'num_chunks': chunks, 'randomize_seed': rand_seed
            }
            msg = save_preset(name, params)
            new_choices = list_presets()
            return msg, gr.update(choices=new_choices, value=name)

        def _load_preset_handler(name):
            if not name:
                return [gr.update()] * 7 + [t("error.no_preset_selected")]
            p = load_preset(name)
            if p is None:
                return [gr.update()] * 7 + [f"Preset '{name}' not found"]
            return (
                gr.update(value=p.get('steps', 50)),
                gr.update(value=p.get('cfg_scale', 5.0)),
                gr.update(value=p.get('seed', 1234)),
                gr.update(value=p.get('octree_resolution', 256)),
                gr.update(value=p.get('check_box_rembg', False)),
                gr.update(value=p.get('num_chunks', 8000)),
                gr.update(value=p.get('randomize_seed', False)),
                t("status.preset_loaded", name=name),
            )

        def _delete_preset_handler(name):
            if not name:
                return t("error.no_preset_selected"), gr.update()
            msg = delete_preset(name)
            new_choices = list_presets()
            return msg, gr.update(choices=new_choices, value=None)

        btn_save_preset.click(
            fn=_save_preset_handler,
            inputs=[preset_name_input, num_steps, cfg_scale, seed, octree_resolution, check_box_rembg, num_chunks, randomize_seed],
            outputs=[preset_status, preset_dropdown]
        )

        btn_load_preset.click(
            fn=_load_preset_handler,
            inputs=[preset_dropdown],
            outputs=[num_steps, cfg_scale, seed, octree_resolution, check_box_rembg, num_chunks, randomize_seed, preset_status]
        )

        btn_delete_preset.click(
            fn=_delete_preset_handler,
            inputs=[preset_dropdown],
            outputs=[preset_status, preset_dropdown]
        )

        def on_gen_mode_change(value):
            if value == 'Turbo':
                return gr.update(value=5)
            elif value == 'Fast':
                return gr.update(value=10)
            else:
                return gr.update(value=30)

        gen_mode.change(on_gen_mode_change, inputs=[gen_mode], outputs=[num_steps])

        def on_decode_mode_change(value):
            if value == 'Low':
                return gr.update(value=196)
            elif value == 'Standard':
                return gr.update(value=256)
            else:
                return gr.update(value=384)

        decode_mode.change(on_decode_mode_change, inputs=[decode_mode], 
                           outputs=[octree_resolution])

        def on_export_click(file_out, file_out2, file_type, 
                            reduce_face, export_texture, target_face_num):
            if file_out is None:
                raise gr.Error('Please generate a mesh first.')
            
            # Validate file type, default to glb if unknown
            if file_type is None or file_type not in ['glb', 'obj', 'ply', 'stl']:
                logger.warning("Invalid file type: %s, defaulting to 'glb'", file_type)
                file_type = 'glb'

            logger.info(f'exporting {file_out}')
            logger.info(f'reduce face to {target_face_num}')
            logger.info(f'file type: {file_type}')

            if export_texture:
                # Ensure the textured mesh file exists
                if file_out2 is None or not os.path.exists(file_out2):
                    raise gr.Error(t("error.no_textured_file"))

                # Load textured mesh
                mesh = trimesh.load(file_out2)

                # Ensure the mesh is not empty before export
                if hasattr(mesh, "is_empty") and mesh.is_empty:
                    raise gr.Error(t("error.textured_mesh_empty"))
                if hasattr(mesh, "geometry") and hasattr(mesh, "__len__") and len(getattr(mesh, "geometry", {})) == 0:
                    raise gr.Error(t("error.textured_mesh_empty"))

                save_folder = gen_save_folder()
                try:
                    path = export_mesh(mesh, save_folder, textured=True, file_type=file_type)
                except ValueError as e:
                    logger.error("Textured mesh export failed: %s", e)
                    raise gr.Error(t("error.export_textured_failed")) from e

                # for preview (reuse same folder)
                try:
                    _ = export_mesh(mesh, save_folder, textured=True)
                except ValueError as e:
                    logger.error("Textured mesh preview export failed: %s", e)
                    raise gr.Error(t("error.export_textured_preview_failed")) from e

                model_viewer_html = build_model_viewer_html(save_folder,
                                                            height=HTML_HEIGHT,
                                                            width=HTML_WIDTH,
                                                            textured=True)
            else:
                # Load untextured mesh
                mesh = trimesh.load(file_out)

                # Ensure the mesh is not empty before export
                if hasattr(mesh, "is_empty") and mesh.is_empty:
                    raise gr.Error(t("error.mesh_empty"))
                if hasattr(mesh, "geometry") and hasattr(mesh, "__len__") and len(getattr(mesh, "geometry", {})) == 0:
                    raise gr.Error(t("error.mesh_empty"))

                mesh = floater_remove_worker(mesh)
                mesh = degenerate_face_remove_worker(mesh)
                if reduce_face:
                    mesh = face_reduce_worker(mesh, target_face_num)
                save_folder = gen_save_folder()
                try:
                    path = export_mesh(mesh, save_folder, textured=False, file_type=file_type)
                except ValueError as e:
                    logger.error("Mesh export failed: %s", e)
                    raise gr.Error(t("error.export_mesh_failed")) from e

                # for preview (reuse same folder)
                try:
                    _ = export_mesh(mesh, save_folder, textured=False)
                except ValueError as e:
                    logger.error("Mesh preview export failed: %s", e)
                    raise gr.Error(t("error.export_mesh_preview_failed")) from e
                model_viewer_html = build_model_viewer_html(save_folder, 
                                                            height=HTML_HEIGHT, 
                                                            width=HTML_WIDTH,
                                                            textured=False)
            logger.info(f'export to {path}')
            # Use absolute path directly for Gradio DownloadButton
            logger.debug(f'gradio download path: {path}')
            return model_viewer_html, gr.update(value=path, interactive=True)

        confirm_export.click(
            lambda: gr.update(selected='export_mesh_panel'),
            outputs=[tabs_output],
        ).then(
            on_export_click,
            inputs=[file_out, file_out2, file_type, reduce_face, export_texture, target_face_num],
            outputs=[html_export_mesh, file_export]
        )


        # MultiView button connections
        btn_mv.click(
                shape_generation,
                inputs=[
                    caption_mv,
                    image_mv,  # hidden image placeholder for MultiView
                    mv_image_front,
                    mv_image_back,
                    mv_image_left,
                    mv_image_right,
                    num_steps,
                    cfg_scale,
                    seed,
                    octree_resolution,
                    check_box_rembg,
                    num_chunks,
                    randomize_seed,
                ],
                outputs=[file_out, html_gen_mesh, stats, seed]
            ).then(
                lambda: (gr.update(visible=False, value=False), gr.update(interactive=True), gr.update(interactive=True),
                         gr.update(interactive=False)),
                outputs=[export_texture, reduce_face, confirm_export, file_export],
            ).then(
                lambda: gr.update(selected='gen_mesh_panel'),
                outputs=[tabs_output],
            )

        btn_mv_all.click(
            generation_all,
            inputs=[
                caption_mv,
                image_mv,  # hidden image placeholder for MultiView
                mv_image_front,
                mv_image_back,
                mv_image_left,
                mv_image_right,
                num_steps,
                cfg_scale,
                seed,
                octree_resolution,
                check_box_rembg,
                num_chunks,
                randomize_seed,
            ],
            outputs=[file_out, file_out2, html_gen_mesh, stats, seed]
        ).then(
            lambda: (gr.update(visible=True, value=True), gr.update(interactive=False), gr.update(interactive=True),
                     gr.update(interactive=False)),
            outputs=[export_texture, reduce_face, confirm_export, file_export],
        ).then(
            lambda: gr.update(selected='gen_mesh_panel'),
            outputs=[tabs_output],
        )


        # Wire the refresh-button for the generated-images gallery
        refresh_gallery_btn.click(
            fn=refresh_generated_gallery,
            inputs=[],
            outputs=[generated_gallery]
        )

        # Footer — author credit
        gr.HTML("""
        <div style="text-align:center; padding:15px 0 8px 0; margin-top:20px;
                    border-top:1px solid rgba(100,160,255,0.2); color:#8899aa; font-size:0.82em;">
            <strong style="color:#64b5f6;">OneClick3D</strong> &mdash; AI-Powered 3D Generation<br>
            <span style="color:#6a7a8a;">Created by <strong>Olivier Hoarau</strong></span>
        </div>
        """)

    return demo

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, default='tencent/Hunyuan3D-2.1')
    parser.add_argument("--subfolder", type=str, default='hunyuan3d-dit-v2-1')
    parser.add_argument("--texgen_model_path", type=str, default='tencent/Hunyuan3D-2.1')
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--host', type=str, default='0.0.0.0')
    parser.add_argument('--device', type=str, default='cuda')
    parser.add_argument('--mc_algo', type=str, default='mc')
    parser.add_argument('--cache-path', type=str, default='./save_dir')
    parser.add_argument('--enable_t23d', action='store_true')
    parser.add_argument('--profile', type=str, default="5")
    parser.add_argument('--disable_tex', action='store_true')
    parser.add_argument('--enable_flashvdm', action='store_true')
    parser.add_argument('--compile', action='store_true')
    parser.add_argument('--low_vram_mode', action='store_true')
    parser.add_argument('--lang', type=str, default='en',
                        help='UI language code (e.g. en). Defaults to en.')
    args = parser.parse_args()

    set_language(args.lang)

    SAVE_DIR = args.cache_path
    os.makedirs(SAVE_DIR, exist_ok=True)

    CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
    MV_MODE = 'mv' in args.model_path
    TURBO_MODE = 'turbo' in args.subfolder

    HTML_HEIGHT = 690 if MV_MODE else 650
    HTML_WIDTH = 500
    HTML_OUTPUT_PLACEHOLDER = f"""
    <div style='height: {650}px; width: 100%; border-radius: 8px; border-color: #e5e7eb; border-style: solid; border-width: 1px; display: flex; justify-content: center; align-items: center;'>
      <div style='text-align: center; font-size: 16px; color: #6b7280;'>
        <p style="color: #8d8d8d;">Welcome to OneClick3D!</p>
        <p style="color: #8d8d8d;">No mesh here.</p>
      </div>
    </div>
    """

    INPUT_MESH_HTML = """
    <div style='height: 490px; width: 100%; border-radius: 8px; 
    border-color: #e5e7eb; border-style: solid; border-width: 1px;'>
    </div>
    """
    example_is = get_example_img_list()
    example_ts = get_example_txt_list()

    SUPPORTED_FORMATS = ['glb', 'obj', 'ply', 'stl']

    HAS_TEXTUREGEN = False
    if not args.disable_tex:
        try:
            # Apply torchvision fix before importing basicsr/RealESRGAN
            print("Applying torchvision compatibility fix for texture generation...")
            try:
                from torchvision_fix import apply_fix
                fix_result = apply_fix()
                if not fix_result:
                    print("Warning: Torchvision fix may not have been applied successfully")
            except Exception as fix_error:
                print(f"Warning: Failed to apply torchvision fix: {fix_error}")
            
            # from hy3dgen.texgen import Hunyuan3DPaintPipeline
            # texgen_worker = Hunyuan3DPaintPipeline.from_pretrained(args.texgen_model_path)
            # if args.low_vram_mode:
            #     texgen_worker.enable_model_cpu_offload()

            from hy3dpaint.textureGenPipeline import Hunyuan3DPaintPipeline, Hunyuan3DPaintConfig
            conf = Hunyuan3DPaintConfig(max_num_view=6, resolution=512)
            # keep heavy diffusion part on CPU so mmgp can manage VRAM
            conf.device = "cpu"
            conf.realesrgan_ckpt_path = "hy3dpaint/ckpt/RealESRGAN_x4plus.pth"
            conf.multiview_cfg_path = "hy3dpaint/cfgs/hunyuan-paint-pbr.yaml"
            conf.custom_pipeline = "hy3dpaint/hunyuanpaintpbr/pipeline.py"
            tex_pipeline = Hunyuan3DPaintPipeline(conf)

            # Not help much, ignore for now.
            # if args.compile:
            #     texgen_worker.models['delight_model'].pipeline.unet.compile()
            #     texgen_worker.models['delight_model'].pipeline.vae.compile()
            #     texgen_worker.models['multiview_model'].pipeline.unet.compile()
            #     texgen_worker.models['multiview_model'].pipeline.vae.compile()
            
            HAS_TEXTUREGEN = True
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Error loading texture generator: {e}")
            print("Failed to load texture generator.")
            print('Please try to install requirements by following README.md')
            HAS_TEXTUREGEN = False

    HAS_T2I = False
    if args.enable_t23d:
        try:
            from text2image import HunyuanDiTPipeline
            from openai_integration import (update_openai_history, openai_integration)

            logger.info("Loading Text-to-Image pipeline (HunyuanDiT)...")
            t2i_worker = HunyuanDiTPipeline('Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled')
            HAS_T2I = True
            logger.info("Text-to-3D + AI Prompter enabled successfully.")
        except Exception as e:
            logger.error(f"Failed to load Text-to-3D pipeline: {e}")
            logger.error("AI Prompter will be disabled. Check VRAM or model availability.")
            HAS_T2I = False

    from hy3dshape import FaceReducer, FloaterRemover, DegenerateFaceRemover, MeshSimplifier, \
        Hunyuan3DDiTFlowMatchingPipeline
    from hy3dshape.pipelines import export_to_trimesh
    from hy3dshape.rembg import BackgroundRemover

    rmbg_worker = BackgroundRemover()
    i23d_worker = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        args.model_path,
        subfolder=args.subfolder,
        use_safetensors=False,
        device=args.device,
    )
    if args.enable_flashvdm:
        mc_algo = 'mc' if args.device in ['cpu', 'mps'] else args.mc_algo
        i23d_worker.enable_flashvdm(mc_algo=mc_algo)
    if args.compile:
        i23d_worker.compile()

    floater_remove_worker = FloaterRemover()
    degenerate_face_remove_worker = DegenerateFaceRemover()
    face_reduce_worker = FaceReducer()

    # Apply MMGP off-loading & 8-bit quantisation
    profile = int(args.profile)
    kwargs = {}
    replace_property_getter(i23d_worker, "_execution_device", lambda self : "cuda")
    pipe = offload.extract_models("i23d_worker", i23d_worker)
    if HAS_TEXTUREGEN:
        pipe.update(offload.extract_models( "tex_pipeline", tex_pipeline))
        tex_pipeline.models["multiview_model"].pipeline.vae.use_slicing = True
    if HAS_T2I:
        pipe.update(offload.extract_models( "t2i_worker", t2i_worker))
    if profile < 5:
        kwargs["pinnedMemory"] = "i23d_worker/model"
    if profile !=1 and profile !=3:
        kwargs["budgets"] = { "*" : 2200 }
    offload.default_verboseLevel = verboseLevel = 1
    offload.profile(pipe, profile_no = profile, verboseLevel = 1, **kwargs)

    # https://discuss.huggingface.co/t/how-to-serve-an-html-file/33921/2
    # create a FastAPI app
    app = FastAPI()
    
    # create a static directory to store the static files
    static_dir = Path(SAVE_DIR).absolute()
    static_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=static_dir, html=True), name="static")
    shutil.copytree('./assets/env_maps', os.path.join(static_dir, 'env_maps'), dirs_exist_ok=True)

    _favicon_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'branding', 'favicon_lg.png')
    if os.path.exists(_favicon_file):
        from fastapi.responses import FileResponse
        @app.get("/favicon.ico", include_in_schema=False)
        async def _favicon():
            return FileResponse(_favicon_file)

    if args.low_vram_mode:
        torch.cuda.empty_cache()
    demo = build_app()
    # Whitelist the gallery + save dirs for file serving. Belt-and-suspenders with the
    # module-level gr.set_static_paths(): mount_gradio_app() does not accept demo.launch()'s
    # allowed_paths implicitly, so pass it explicitly here. Without this, the Text-to-3D
    # Gallery thumbnails (absolute paths outside CWD) return HTTP 403 at /gradio_api/file=.
    app = gr.mount_gradio_app(
        app, demo, path="/",
        allowed_paths=[_GALLERY_FOLDER, str(Path(SAVE_DIR).absolute())],
    )
    uvicorn.run(app, host=args.host, port=args.port)
