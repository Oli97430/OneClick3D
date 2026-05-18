"""
Lightweight i18n helper.

Usage:
    from i18n import t, set_language
    set_language("en")          # done once at startup (e.g. from --lang arg)
    msg = t("export.empty_model")
    msg = t("export.invalid_type", file_type="foo")  # supports str.format kwargs

Adding a new language:
    1. Add a new top-level key in TRANSLATIONS (e.g. "fr": { ... }).
    2. Mirror all keys from the "en" dict. Missing keys fall back to English.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

_DEFAULT_LANG = "en"
_current_lang = _DEFAULT_LANG

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        # --- Errors ---
        "error.invalid_file_type": "Invalid file type: {file_type}, falling back to 'glb'",
        "error.no_textured_file": "No textured file found. Please regenerate a textured model before exporting.",
        "error.textured_mesh_empty": "The textured 3D model is empty. Please regenerate before exporting.",
        "error.mesh_empty": "The 3D model is empty. Please regenerate before exporting.",
        "error.export_textured_failed": "Could not export the textured model (empty scene). Please regenerate the texture before exporting.",
        "error.export_textured_preview_failed": "Could not export the textured model for preview. Please regenerate the texture before exporting.",
        "error.export_mesh_failed": "Could not export the 3D model (empty scene). Please regenerate the model before exporting.",
        "error.export_mesh_preview_failed": "Could not export the 3D model for preview. Please regenerate the model before exporting.",
        "error.no_preset_selected": "No preset selected",
        "error.no_model_generated": "No model was generated.",
        "error.no_file_provided": "No file provided",

        # --- Progress / status ---
        "progress.zip_creating": "Creating ZIP...",
        "progress.shape_generating": "Generating 3D shape (this may take several minutes)...",
        "progress.shape_ready": "3D shape ready",
        "progress.full_start": "Starting full generation...",
        "progress.textures_generating": "Generating PBR textures...",
        "progress.textured_ready": "Textured model ready!",
        "status.preset_loaded": "Preset '{name}' loaded",
        "status.batch_summary": "\n\n{ok}/{total} models generated successfully.",

        # --- UI labels / placeholders ---
        "ui.title_mini": "OneClick3D-mini: Intelligent 3D Generator",
        "ui.text_prompt_placeholder": "Describe your 3D object (e.g., a rustic wooden chair)",
        "ui.text_prompt_info": "HunyuanDiT will generate an image from this text, then the 3D model.",
        "ui.accordion_prompt_enhancer": "🎨 Prompt Enhancement",
        "ui.gallery_previous": "🖼️ Previously generated images",
        "ui.batch_heading": "### Batch generation\nDrop multiple images to generate several 3D models in sequence.",
        "ui.batch_button": "Generate all models",
        "ui.batch_zip_label": "Download results (ZIP)",

        # --- Gallery overlay (drawn onto images) ---
        "gallery.caption_title": "Generated 3D Model",
        "gallery.caption_resolution": "Resolution: {octree_resolution}",
        "gallery.caption_date": "Generated on: {date}",

        # --- Error stages (decorator labels) ---
        "stage.shape_generation": "shape generation",
        "stage.textured_generation": "textured generation",

        # --- Validators ---
        "validator.image_too_large": "Image too large (max {max_mb} MB).",
        "validator.image_invalid_format": "Invalid image format: {error}",
        "validator.image_not_an_image": "The input is not a valid image.",
        "validator.image_format_unsupported": "Format '{format}' is not supported. Use one of: {allowed}",
        "validator.image_too_small": "Image too small ({width}x{height}). Minimum: {min_dim}x{min_dim} pixels.",
        "validator.image_resized": "Image resized from {w1}x{h1} to {w2}x{h2}.",
        "validator.image_converted_to_rgb": "Image converted from mode '{mode}' to RGB.",
        "validator.image_conversion_failed": "Could not convert image (mode: {mode}).",
        "validator.prompt_missing": "No prompt provided.",
        "validator.prompt_too_short": "Prompt too short (minimum {min_len} characters).",
        "validator.prompt_truncated": "Prompt truncated to {max_len} characters.",
        "validator.steps_invalid": "Invalid step count. Use an integer between {min_v} and {max_v}.",
        "validator.guidance_scale_invalid": "Invalid guidance scale. Use a number between {min_v} and {max_v}.",
        "validator.seed_invalid": "Invalid seed. Use an integer between {min_v} and {max_v}.",
        "validator.resolution_invalid": "Invalid resolution. Accepted values: {allowed}",
        "validator.resolution_adjusted": "Resolution adjusted from {requested} to {closest}.",
        "validator.face_count_invalid": "Invalid face count. Use an integer between {min_v} and {max_v}.",
        "validator.export_format_invalid": "Format '{fmt}' is not supported. Available formats: {allowed}",

        # --- Error handler: technical → user-friendly translations ---
        "eh.cuda_oom": (
            "Not enough GPU memory. Try:\n"
            "  - Enabling Low-VRAM mode\n"
            "  - Reducing Octree Resolution\n"
            "  - Reducing the number of steps\n"
            "  - Closing other GPU-heavy applications"
        ),
        "eh.cuda_error": (
            "CUDA GPU error. Make sure:\n"
            "  - CUDA 12.9 is installed\n"
            "  - GPU drivers are up to date\n"
            "  - Your GPU is compatible (NVIDIA RTX/GTX)"
        ),
        "eh.cuda_driver_old": (
            "CUDA driver version is too old.\n"
            "  - Update your NVIDIA drivers\n"
            "  - Install CUDA Toolkit 12.9.1"
        ),
        "eh.oom_generic": (
            "Not enough memory (RAM or GPU).\n"
            "  - Close unused applications\n"
            "  - Enable Low-VRAM mode"
        ),
        "eh.no_such_file": (
            "File or directory not found.\n"
            "  - Verify the models have been downloaded\n"
            "  - Restart the application"
        ),
        "eh.permission_denied": (
            "Access denied to file.\n"
            "  - Check folder permissions\n"
            "  - Close files opened in other programs"
        ),
        "eh.connection": (
            "Network connection error.\n"
            "  - Check your internet connection\n"
            "  - Check proxy settings"
        ),
        "eh.model_generic": (
            "Failed to load the model.\n"
            "  - Verify the models have been downloaded\n"
            "  - Disk space may be insufficient"
        ),
        "eh.unknown_fallback": (
            "An error occurred: {error}\n"
            "  - Check the logs for details\n"
            "  - Try restarting the application"
        ),
        "eh.model_load_failed": (
            "Failed to load model '{model_name}'.\n"
            "  - Verify the models have been downloaded\n"
            "  - Check available disk space"
        ),
        "eh.generation_stage": (
            "Error during generation ({stage}).\n"
            "  Detail: {detail}\n"
            "  - Try different parameters\n"
            "  - Reduce resolution or steps"
        ),
        "eh.export_failed_format": (
            "Could not export the model as {format_type}.\n"
            "  - Check available disk space\n"
            "  - Try another format (GLB, OBJ, STL)"
        ),
        "eh.input_invalid": "Invalid input: {message}",
        "eh.format_file": "file",

        # --- prompt_ui ---
        "pui.history_empty": "No prompts in history",
        "pui.history_entry_original": "**Original:** {text}",
        "pui.history_entry_enhanced": "**Enhanced:** {text}",
        "pui.section_title": "## 🎨 Intelligent Prompt Generator",
        "pui.base_prompt_label": "Base prompt",
        "pui.base_prompt_placeholder": "Describe your tool/accessory (e.g., a wrench, a phone holder, an electronic enclosure)",
        "pui.auto_enhance_label": "Automatic enhancement",
        "pui.auto_enhance_info": "Enables automatic prompt enhancement",
        "pui.enhancement_options_heading": "### Enhancement options:",
        "pui.high_contrast_label": "High contrast",
        "pui.high_contrast_info": "Improves contrast and shadows",
        "pui.high_quality_label": "High quality",
        "pui.high_quality_info": "Adds high-quality details",
        "pui.professional_look_label": "Professional style",
        "pui.professional_look_info": "Professional and polished style",
        "pui.enhanced_lighting_label": "Optimized lighting",
        "pui.enhanced_lighting_info": "Improves scene lighting",
        "pui.improved_texture_label": "Improved texture",
        "pui.improved_texture_info": "Improves texture details",
        "pui.better_composition_label": "Better composition",
        "pui.better_composition_info": "Improves composition and framing",
        "pui.saturated_colors_label": "Saturated colors",
        "pui.saturated_colors_info": "Increases color saturation",
        "pui.depth_of_field_label": "Depth of field",
        "pui.depth_of_field_info": "Adds a depth-of-field effect",
        "pui.accordion_styles": "🎨 Styles and Appearances",
        "pui.style_category_label": "Style category",
        "pui.style_category_info": "Choose a style category",
        "pui.random_style_btn": "🎲 Random Style",
        "pui.style_choice_label": "Selected style",
        "pui.style_choice_info": "Select a specific style",
        "pui.add_style_btn": "➕ Add Style",
        "pui.available_styles_header": "**Available artistic styles:**",
        "pui.available_styles_label": "Styles available in this category",
        "pui.available_styles_dynamic_header": "**Available {category} styles:**",
        "pui.available_styles_more": "\n... and {count} more",
        "pui.enhance_btn": "🚀 Enhance prompt",
        "pui.copy_english_btn": "📋 Copy (English)",
        "pui.copy_french_btn": "📋 Copy (French)",
        "pui.save_btn": "💾 Save",
        "pui.reset_btn": "🔄 Reset",
        "pui.auto_copy_btn": "🎯 Copy to Text Prompt (English)",
        "pui.enhanced_french_label": "Optimized prompt (French)",
        "pui.enhanced_french_placeholder": "The enhanced French prompt will appear here...",
        "pui.enhanced_english_label": "Optimized prompt (English)",
        "pui.enhanced_english_placeholder": "The English-translated prompt will appear here...",
        "pui.suggestions_label": "💡 Enhancement suggestions",
        "pui.quality_score_label": "📊 Quality analysis",
        "pui.accordion_history": "📚 Prompt history",
        "pui.history_label": "Previous prompts",
        "pui.refresh_history_btn": "🔄 Refresh history",
        "pui.suggestion_openai_analysis": "🤖 **OpenAI Analysis:** {text}",
        "pui.suggestion_no_suggestion": "No suggestion",
        "pui.quality_openai_block": (
            "\n            **🤖 OpenAI Score:** {score}/10\n"
            "            **📊 Technical analysis:** {analysis}\n"
            "            **✨ Applied improvements:** Specialized technical optimization for tools and accessories\n            "
        ),
        "pui.quality_analysis_unavailable": "Analysis unavailable",
        "pui.suggestion_lighting_added": "💡 Lighting added automatically: 'professional studio lighting'",
        "pui.suggestion_style_added": "🎨 Style added automatically: 'photorealistic rendering'",
        "pui.suggestion_quality_added": "⭐ Quality added automatically: 'high resolution, sharp details'",
        "pui.suggestion_composition_added": "📐 Composition added automatically: 'centered composition'",
        "pui.suggestion_texture_added": "🔍 Texture added automatically: 'detailed texture'",
        "pui.suggestion_all_optimal": "✅ All optimal parameters are already present!",
        "pui.suggestion_enriched": "🚀 The prompt has been enriched with additional modifiers",
        "pui.status_ok": "✅",
        "pui.status_auto_added": "❌ (Added automatically)",
        "pui.quality_local_block": (
            "\n            **Quality score:** {score:.1%}\n"
            "            - Lighting: {lighting_status}\n"
            "            - Style: {style_status}\n"
            "            - Quality: {quality_status}\n"
            "            - Composition: {composition_status}\n"
            "            - Texture: {texture_status}\n            \n"
            "            **Applied improvements:**\n"
            "            {lighting_line}\n"
            "            {style_line}\n"
            "            {quality_line}\n"
            "            {composition_line}\n"
            "            {texture_line}\n            "
        ),
        "pui.improvement_lighting": "- Optimized lighting",
        "pui.improvement_style": "- Professional style",
        "pui.improvement_quality": "- High resolution",
        "pui.improvement_composition": "- Improved composition",
        "pui.improvement_texture": "- Detailed texture",
        "pui.options_summary": "Options: Contrast={contrast}, Quality={quality}, Style={style}, Lighting={lighting}",
        "pui.copy_feedback": "✅ Copied: {text}...",
        "pui.save_empty": "❌ No prompt to save",
        "pui.save_default_summary": "Prompt automatically enhanced",
        "pui.save_feedback": "✅ Saved: {text}...",
        "pui.quick_section_heading": "### ⚡ Quick Enhancement",
        "pui.quick_prompt_label": "Quick prompt",
        "pui.quick_prompt_placeholder": "Your prompt...",
        "pui.quick_enhance_btn": "🚀 Enhance",
        "pui.quick_result_french_label": "Result (French)",
        "pui.quick_result_english_label": "Result (English)",
        "pui.quick_copy_btn": "🎯 Copy (English)",
        "pui.template_section_heading": "### 📋 Predefined Templates",
        "pui.template_type_label": "Tool/accessory type",
        "pui.template_choice_hand_tool": "🔧 Hand Tool",
        "pui.template_choice_tech_accessory": "📱 Tech Accessory",
        "pui.template_choice_mechanical_part": "⚙️ Mechanical Part",
        "pui.template_choice_electronic_gadget": "🔌 Electronic Gadget",
        "pui.template_choice_pro_equipment": "🛠️ Pro Equipment",
        "pui.template_choice_mount_fixture": "📐 Mount/Fixture",
        "pui.template_preview_label": "Selected template",
        "pui.use_template_btn": "📝 Use this template",
        "pui.template_not_found": "Template not found",

        # --- openai_integration ---
        "oai.err_empty_key": "[X] Empty API key",
        "oai.connect_success": "[OK] Successfully connected to OpenAI!",
        "oai.connect_failed": "[X] Connection failed",
        "oai.connect_error": "[X] Connection error: {error}",
        "oai.err_not_connected": "[X] Not connected to OpenAI",
        "oai.err_no_response": "[X] No response from OpenAI",
        "oai.err_openai": "[X] OpenAI error: {error}",
        "oai.stats_not_connected": "Not connected",
        "oai.stats_unavailable": "Unable to retrieve stats",
        "oai.accordion_title": "🤖 OpenAI Integration",
        "oai.intro_markdown": (
            "\n        ### 🔑 Connecting to OpenAI\n\n"
            "        OpenAI considerably improves prompt quality with GPT-4.\n\n"
            "        **To get your API key:**\n"
            "        1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)\n"
            "        2. Create an OpenAI account (free credits available)\n"
            "        3. Generate an API key\n"
            "        4. Paste it below\n\n"
            "        **Model used:** GPT-4o-mini (fast and cost-effective)\n        "
        ),
        "oai.api_key_label": "🔑 OpenAI API key",
        "oai.api_key_info": "Your API key is stored locally and securely",
        "oai.btn_connect": "🔗 Connect",
        "oai.btn_disconnect": "🔌 Disconnect",
        "oai.status_label": "📊 Connection status",
        "oai.status_disconnected": "[X] Not connected",
        "oai.status_connected": "[OK] Connected to OpenAI",
        "oai.status_disconnected_done": "[X] Disconnected",
        "oai.btn_test": "🧪 Test connection",
        "oai.btn_clear_history": "🗑️ Clear history",
        "oai.btn_stats": "📈 Statistics",
        "oai.stats_label": "📊 Usage statistics",
        "oai.history_accordion": "📚 OpenAI history",
        "oai.history_empty": "No conversations yet",
        "oai.history_label": "OpenAI enhancement history",
        "oai.history_none": "No OpenAI conversation yet",
        "oai.history_header": "### 📚 OpenAI Enhancement History",
        "oai.history_entry_title": "#### 🔸 Conversation {index}",
        "oai.history_entry_time": "**⏰ Time:** {timestamp}",
        "oai.history_entry_original": "**📝 Original:** {text}",
        "oai.history_entry_enhanced": "**✨ Enhanced:** {text}",
        "oai.history_entry_english": "**🇺🇸 English:** {text}",
        "oai.history_entry_score": "**📊 Score:** {score}/10",
        "oai.history_entry_suggestions": "**💡 Suggestions:** {text}",
        "oai.history_cleared": "🗑️ OpenAI history cleared",
        "oai.test_active_ok": "[OK] Active connection - OpenAI responds correctly",
        "oai.test_active_no_response": "[!] Active connection but no response",
        "oai.test_error": "[X] Test error: {error}",
        "oai.api_key_configured": "[OK] Configured",
        "oai.api_key_not_configured": "[X] Not configured",
        "oai.stats_text": (
            "\n📊 OpenAI Statistics:\n"
            "- Model: {model}\n"
            "- Conversations: {conversations}\n"
            "- Status: {status}\n"
            "- API key: {api_key_status}\n"
        ),

        # ---- Preset manager (presets_manager.py) ----
        "pm.empty_name":    "Error: empty preset name",
        "pm.invalid_name":  "Error: invalid preset name",
        "pm.saved":         "Preset '{name}' saved",
        "pm.save_error":    "Save error: {error}",
        "pm.deleted":       "Preset '{name}' deleted",
        "pm.not_found":     "Preset '{name}' not found",
    },
}


def set_language(lang: str | None) -> str:
    """Set the active language. Falls back to default if lang is unknown."""
    global _current_lang
    if not lang:
        _current_lang = _DEFAULT_LANG
        return _current_lang
    lang = lang.lower().split("-")[0].split("_")[0]
    if lang in TRANSLATIONS:
        _current_lang = lang
    else:
        logger.warning("Unknown language %r, falling back to %r", lang, _DEFAULT_LANG)
        _current_lang = _DEFAULT_LANG
    return _current_lang


def get_language() -> str:
    return _current_lang


def t(key: str, **kwargs: Any) -> str:
    """Translate ``key`` into the active language, formatting with ``kwargs``."""
    table = TRANSLATIONS.get(_current_lang) or TRANSLATIONS[_DEFAULT_LANG]
    template = table.get(key)
    if template is None and _current_lang != _DEFAULT_LANG:
        template = TRANSLATIONS[_DEFAULT_LANG].get(key)
    if template is None:
        logger.warning("Missing translation for key %r", key)
        return key
    try:
        return template.format(**kwargs) if kwargs else template
    except (KeyError, IndexError) as exc:
        logger.warning("Format error for key %r: %s", key, exc)
        return template
