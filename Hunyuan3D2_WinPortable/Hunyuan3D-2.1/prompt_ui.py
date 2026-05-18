# -*- coding: utf-8 -*-
"""
User-interface components for prompt enhancement.
"""

import logging
import gradio as gr
import json
import os
from datetime import datetime
from prompt_enhancer import prompt_enhancer, EnhancementOptions
from i18n import t

logger = logging.getLogger(__name__)

# File used to store the history
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompt_history.json")

def load_prompt_history():
    """Load the prompt history from disk."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            logger.warning("Failed to load prompt history: %s", e)
            return []
    return []

def save_prompt_to_history(original_prompt, enhanced_prompt, options_used):
    """Save a prompt to the history file."""
    history = load_prompt_history()

    # Build the history entry
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "original": original_prompt,
        "enhanced": enhanced_prompt,
        "options": options_used
    }

    # Insert at the beginning (most recent first)
    history.insert(0, entry)

    # Keep only the 20 most recent prompts
    history = history[:20]

    # Persist to disk
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except (OSError, json.JSONDecodeError) as e:
        logger.warning("Failed to save prompt history: %s", e)

    return history

def format_history_display(history):
    """Format the history for display."""
    if not history:
        return t("pui.history_empty")

    formatted = []
    for i, entry in enumerate(history[:10], 1):  # Display the 10 most recent entries
        formatted.append(f"**{i}.** [{entry['timestamp']}]")
        original_text = f"{entry['original'][:100]}{'...' if len(entry['original']) > 100 else ''}"
        enhanced_text = f"{entry['enhanced'][:100]}{'...' if len(entry['enhanced']) > 100 else ''}"
        formatted.append(t("pui.history_entry_original", text=original_text))
        formatted.append(t("pui.history_entry_enhanced", text=enhanced_text))
        formatted.append("---")

    return "\n".join(formatted)


def create_prompt_enhancer_ui():
    """Create the UI for the prompt enhancer."""

    with gr.Column(visible=True) as prompt_enhancer_section:
        gr.Markdown(t("pui.section_title"))

        with gr.Row():
            with gr.Column(scale=2):
                # Input area for the original prompt
                original_prompt = gr.Textbox(
                    label=t("pui.base_prompt_label"),
                    placeholder=t("pui.base_prompt_placeholder"),
                    lines=2,
                    max_lines=3
                )

                # Enhancement options
                with gr.Row():
                    auto_enhance = gr.Checkbox(
                        label=t("pui.auto_enhance_label"),
                        value=True,
                        info=t("pui.auto_enhance_info")
                    )

                gr.Markdown(t("pui.enhancement_options_heading"))
                with gr.Row():
                    with gr.Column():
                        high_contrast = gr.Checkbox(
                            label=t("pui.high_contrast_label"),
                            value=False,
                            info=t("pui.high_contrast_info")
                        )
                        high_quality = gr.Checkbox(
                            label=t("pui.high_quality_label"),
                            value=True,
                            info=t("pui.high_quality_info")
                        )
                        professional_look = gr.Checkbox(
                            label=t("pui.professional_look_label"),
                            value=True,
                            info=t("pui.professional_look_info")
                        )
                        enhanced_lighting = gr.Checkbox(
                            label=t("pui.enhanced_lighting_label"),
                            value=True,
                            info=t("pui.enhanced_lighting_info")
                        )

                    with gr.Column():
                        improved_texture = gr.Checkbox(
                            label=t("pui.improved_texture_label"),
                            value=True,
                            info=t("pui.improved_texture_info")
                        )
                        better_composition = gr.Checkbox(
                            label=t("pui.better_composition_label"),
                            value=True,
                            info=t("pui.better_composition_info")
                        )
                        saturated_colors = gr.Checkbox(
                            label=t("pui.saturated_colors_label"),
                            value=False,
                            info=t("pui.saturated_colors_info")
                        )
                        depth_of_field = gr.Checkbox(
                            label=t("pui.depth_of_field_label"),
                            value=False,
                            info=t("pui.depth_of_field_info")
                        )

                # Styles section
                with gr.Accordion(t("pui.accordion_styles"), open=False):
                    with gr.Row():
                        style_category = gr.Dropdown(
                            label=t("pui.style_category_label"),
                            choices=prompt_enhancer.get_all_style_categories(),
                            value="artistic_styles",
                            info=t("pui.style_category_info")
                        )
                        random_style_btn = gr.Button(t("pui.random_style_btn"), variant="secondary")

                    with gr.Row():
                        style_choice = gr.Dropdown(
                            label=t("pui.style_choice_label"),
                            choices=prompt_enhancer.get_styles_by_category("artistic_styles"),
                            value=None,
                            info=t("pui.style_choice_info"),
                            allow_custom_value=True
                        )
                        add_style_btn = gr.Button(t("pui.add_style_btn"), variant="secondary")

                    # Display of available styles
                    available_styles = gr.Markdown(
                        value=t("pui.available_styles_header") + "\n" +
                              "\n".join([f"- {style}" for style in prompt_enhancer.get_styles_by_category("artistic_styles")[:10]]),
                        label=t("pui.available_styles_label")
                    )

                # Action buttons
                with gr.Row():
                    enhance_btn = gr.Button(t("pui.enhance_btn"), variant="primary")
                    copy_english_btn = gr.Button(t("pui.copy_english_btn"), variant="secondary")
                    copy_french_btn = gr.Button(t("pui.copy_french_btn"), variant="secondary")
                    save_btn = gr.Button(t("pui.save_btn"), variant="secondary")
                    reset_btn = gr.Button(t("pui.reset_btn"), variant="secondary")

                # Button to copy automatically into Text Prompt
                with gr.Row():
                    auto_copy_btn = gr.Button(t("pui.auto_copy_btn"), variant="primary", size="lg")

            with gr.Column(scale=2):
                # Display area for the enhanced French prompt
                enhanced_prompt = gr.Textbox(
                    label=t("pui.enhanced_french_label"),
                    lines=3,
                    max_lines=5,
                    interactive=False,
                    placeholder=t("pui.enhanced_french_placeholder")
                )

                # Display area for the English-translated prompt
                enhanced_prompt_english = gr.Textbox(
                    label=t("pui.enhanced_english_label"),
                    lines=3,
                    max_lines=5,
                    interactive=False,
                    placeholder=t("pui.enhanced_english_placeholder")
                )

                # Suggestions display
                suggestions = gr.Markdown(
                    value="",
                    label=t("pui.suggestions_label")
                )

                # Quality score
                quality_score = gr.Markdown(
                    value="",
                    label=t("pui.quality_score_label")
                )

                # Prompt history
                with gr.Accordion(t("pui.accordion_history"), open=False):
                    prompt_history = gr.Markdown(
                        value=format_history_display(load_prompt_history()),
                        label=t("pui.history_label")
                    )
                    refresh_history_btn = gr.Button(t("pui.refresh_history_btn"), variant="secondary", size="sm")

    # Callback functions for styles
    def update_style_choices(category):
        """Update the style choices based on the selected category."""
        styles = prompt_enhancer.get_styles_by_category(category)
        header = t("pui.available_styles_dynamic_header", category=category.replace('_', ' '))
        display_text = header + "\n" + \
                      "\n".join([f"- {style}" for style in styles[:15]]) + \
                      (t("pui.available_styles_more", count=len(styles) - 15) if len(styles) > 15 else "")

        return gr.update(choices=styles), display_text

    def get_random_style():
        """Return a random style suggestion."""
        random_styles = prompt_enhancer.get_random_style_suggestion(5)
        return random.choice(random_styles) if random_styles else ""

    def add_style_to_prompt(original_prompt, selected_style):
        """Append a style to the original prompt."""
        if not selected_style or not original_prompt:
            return original_prompt

        # Append the style to the prompt
        enhanced_prompt = f"{original_prompt.strip()}, {selected_style}"
        return enhanced_prompt

    # Import random for the get_random_style helper
    import random

    # Callback functions
    def enhance_prompt_callback(prompt, auto_enhance, high_contrast, high_quality,
                              professional_look, enhanced_lighting, improved_texture,
                              better_composition, saturated_colors, depth_of_field):
        """Callback used to enhance the prompt."""
        if not prompt.strip():
            return "", "", "", ""

        # Build enhancement options
        options = EnhancementOptions(
            high_contrast=high_contrast,
            high_quality=high_quality,
            professional_look=professional_look,
            enhanced_lighting=enhanced_lighting,
            improved_texture=improved_texture,
            better_composition=better_composition,
            saturated_colors=saturated_colors,
            depth_of_field=depth_of_field
        )

        # Check whether OpenAI is available and connected
        try:
            from openai_integration import openai_integration
            if openai_integration.is_connected:
                # Use OpenAI for the enhancement
                enhancement_options = {
                    "high_contrast": high_contrast,
                    "high_quality": high_quality,
                    "professional_style": professional_look,
                    "optimized_lighting": enhanced_lighting,
                    "enhanced_texture": improved_texture,
                    "composition": better_composition,
                    "saturated_colors": saturated_colors,
                    "depth_of_field": depth_of_field
                }

                enhanced_french, enhanced_english, analysis = openai_integration.enhance_prompt_with_openai(prompt, enhancement_options)

                # If OpenAI failed, fall back to the local system
                if enhanced_english.startswith("X"):
                    enhanced_french, enhanced_english = prompt_enhancer.enhance_and_translate(prompt, options)
                    analysis = prompt_enhancer.analyze_prompt_quality(prompt)
            else:
                # OpenAI not connected, use the local system
                enhanced_french, enhanced_english = prompt_enhancer.enhance_and_translate(prompt, options)
                analysis = prompt_enhancer.analyze_prompt_quality(prompt)
        except Exception as e:
            # Import error or other failure: fall back to the local system
            logger.warning("OpenAI integration unavailable, falling back to local enhancer: %s", e)
            enhanced_french, enhanced_english = prompt_enhancer.enhance_and_translate(prompt, options)
            analysis = prompt_enhancer.analyze_prompt_quality(prompt)

        # Generate suggestions
        suggestions_list = []
        quality_text = ""

        # Check whether we have an OpenAI or local analysis
        if isinstance(analysis, dict) and 'suggestions' in analysis:
            # OpenAI analysis
            suggestions_list.append(t("pui.suggestion_openai_analysis", text=analysis.get('suggestions', t("pui.suggestion_no_suggestion"))))
            score = analysis.get('score', 'N/A')
            quality_text = t(
                "pui.quality_openai_block",
                score=score,
                analysis=analysis.get('analysis', t("pui.quality_analysis_unavailable")),
            )
        else:
            # Local analysis (legacy system)
            # Specific messages for the automatic improvements
            if not analysis.get('has_lighting', True) and options.enhanced_lighting:
                suggestions_list.append(t("pui.suggestion_lighting_added"))

            if not analysis.get('has_style', True) and options.professional_look:
                suggestions_list.append(t("pui.suggestion_style_added"))

            if not analysis.get('has_quality', True) and options.high_quality:
                suggestions_list.append(t("pui.suggestion_quality_added"))

            if not analysis.get('has_composition', True) and options.better_composition:
                suggestions_list.append(t("pui.suggestion_composition_added"))

            if not analysis.get('has_texture', True) and options.improved_texture:
                suggestions_list.append(t("pui.suggestion_texture_added"))

            # General suggestions when everything is already present
            if not suggestions_list:
                suggestions_list.append(t("pui.suggestion_all_optimal"))
                suggestions_list.append(t("pui.suggestion_enriched"))

            # Build the analysis text with visual indicators
            ok = t("pui.status_ok")
            auto = t("pui.status_auto_added")
            lighting_status = ok if analysis.get('has_lighting', True) else auto
            style_status = ok if analysis.get('has_style', True) else auto
            quality_status = ok if analysis.get('has_quality', True) else auto
            composition_status = ok if analysis.get('has_composition', True) else auto
            texture_status = ok if analysis.get('has_texture', True) else auto

            lighting_line = t("pui.improvement_lighting") if not analysis.get('has_lighting', True) and options.enhanced_lighting else ''
            style_line = t("pui.improvement_style") if not analysis.get('has_style', True) and options.professional_look else ''
            quality_line = t("pui.improvement_quality") if not analysis.get('has_quality', True) and options.high_quality else ''
            composition_line = t("pui.improvement_composition") if not analysis.get('has_composition', True) and options.better_composition else ''
            texture_line = t("pui.improvement_texture") if not analysis.get('has_texture', True) and options.improved_texture else ''

            quality_text = t(
                "pui.quality_local_block",
                score=analysis.get('length_score', 0),
                lighting_status=lighting_status,
                style_status=style_status,
                quality_status=quality_status,
                composition_status=composition_status,
                texture_status=texture_status,
                lighting_line=lighting_line,
                style_line=style_line,
                quality_line=quality_line,
                composition_line=composition_line,
                texture_line=texture_line,
            )

        suggestions_text = "\n".join(suggestions_list)

        # Generate the negative prompt
        negative_prompt = prompt_enhancer.generate_negative_prompt(options)

        # Automatically save to the history
        ok_mark = t("pui.status_ok")
        ko_mark = "X"
        options_summary = t(
            "pui.options_summary",
            contrast=ok_mark if high_contrast else ko_mark,
            quality=ok_mark if high_quality else ko_mark,
            style=ok_mark if professional_look else ko_mark,
            lighting=ok_mark if enhanced_lighting else ko_mark,
        )
        save_prompt_to_history(prompt, enhanced_english, options_summary)

        return enhanced_french, enhanced_english, suggestions_text, quality_text

    def copy_to_clipboard(text):
        """Copy the text to the clipboard (feedback only)."""
        return t("pui.copy_feedback", text=text[:50])

    def save_prompt(prompt, enhanced):
        """Save the prompt to the history."""
        if not prompt.strip() or not enhanced.strip():
            return t("pui.save_empty")

        # Build a summary of the options used
        options_summary = t("pui.save_default_summary")

        # Save to the history
        history = save_prompt_to_history(prompt, enhanced, options_summary)

        return t("pui.save_feedback", text=enhanced[:50])

    def refresh_history():
        """Refresh the history display."""
        return format_history_display(load_prompt_history())

    def reset_form():
        """Reset the form fields."""
        # original_prompt, enhanced_prompt, enhanced_prompt_english, suggestions, quality_score,
        # high_contrast, high_quality, professional_look, enhanced_lighting,
        # improved_texture, better_composition, saturated_colors, depth_of_field
        return "", "", "", "", "", False, True, True, True, True, True, False, False

    def auto_copy_to_text_prompt(english_prompt):
        """Automatically copy the English prompt into the Text Prompt field."""
        return english_prompt

    # Callback connections
    enhance_btn.click(
        fn=enhance_prompt_callback,
        inputs=[
            original_prompt, auto_enhance, high_contrast, high_quality,
            professional_look, enhanced_lighting, improved_texture,
            better_composition, saturated_colors, depth_of_field
        ],
        outputs=[enhanced_prompt, enhanced_prompt_english, suggestions, quality_score]
    )

    # Automatic enhancement when typing in the base prompt
    original_prompt.change(
        fn=enhance_prompt_callback,
        inputs=[
            original_prompt, auto_enhance, high_contrast, high_quality,
            professional_look, enhanced_lighting, improved_texture,
            better_composition, saturated_colors, depth_of_field
        ],
        outputs=[enhanced_prompt, enhanced_prompt_english, suggestions, quality_score]
    )

    # Update the history after an enhancement
    enhance_btn.click(
        fn=refresh_history,
        inputs=[],
        outputs=[prompt_history]
    )

    # Also update the history while typing in the field
    original_prompt.change(
        fn=refresh_history,
        inputs=[],
        outputs=[prompt_history]
    )

    # Connections for styles
    style_category.change(
        fn=update_style_choices,
        inputs=[style_category],
        outputs=[style_choice, available_styles]
    )

    random_style_btn.click(
        fn=get_random_style,
        inputs=[],
        outputs=[style_choice]
    )

    add_style_btn.click(
        fn=add_style_to_prompt,
        inputs=[original_prompt, style_choice],
        outputs=[original_prompt]
    )

    copy_english_btn.click(
        fn=copy_to_clipboard,
        inputs=[enhanced_prompt_english],
        outputs=[gr.Textbox(visible=False)]
    )

    copy_french_btn.click(
        fn=copy_to_clipboard,
        inputs=[enhanced_prompt],
        outputs=[gr.Textbox(visible=False)]
    )

    save_btn.click(
        fn=save_prompt,
        inputs=[original_prompt, enhanced_prompt_english],
        outputs=[gr.Textbox(visible=False)]
    )

    refresh_history_btn.click(
        fn=refresh_history,
        inputs=[],
        outputs=[prompt_history]
    )

    reset_btn.click(
        fn=reset_form,
        inputs=[],
        outputs=[
            original_prompt, enhanced_prompt, enhanced_prompt_english, suggestions, quality_score,
            high_contrast, high_quality, professional_look, enhanced_lighting,
            improved_texture, better_composition, saturated_colors, depth_of_field
        ]
    )

    # Auto-enhancement disabled to avoid constant refreshes
    # Only manual enhancement via the button is active

    # Return components for external wiring
    return prompt_enhancer_section, auto_copy_btn, enhanced_prompt_english


def create_quick_enhance_ui():
    """Create a quick prompt-enhancement UI."""

    with gr.Column() as quick_enhance:
        gr.Markdown(t("pui.quick_section_heading"))

        with gr.Row():
            quick_prompt = gr.Textbox(
                label=t("pui.quick_prompt_label"),
                placeholder=t("pui.quick_prompt_placeholder"),
                lines=1
            )
            quick_enhance_btn = gr.Button(t("pui.quick_enhance_btn"), variant="primary")

        quick_result_french = gr.Textbox(
            label=t("pui.quick_result_french_label"),
            lines=2,
            interactive=False
        )

        quick_result_english = gr.Textbox(
            label=t("pui.quick_result_english_label"),
            lines=2,
            interactive=False
        )

        quick_copy_btn = gr.Button(t("pui.quick_copy_btn"), variant="primary")

        def quick_enhance_callback(prompt):
            if not prompt.strip():
                return "", ""

            options = EnhancementOptions(
                high_contrast=True,
                high_quality=True,
                professional_look=True,
                enhanced_lighting=True,
                improved_texture=True,
                better_composition=True
            )

            enhanced_french, enhanced_english = prompt_enhancer.enhance_and_translate(prompt, options)
            return enhanced_french, enhanced_english

        quick_enhance_btn.click(
            fn=quick_enhance_callback,
            inputs=[quick_prompt],
            outputs=[quick_result_french, quick_result_english]
        )

    return quick_enhance, quick_copy_btn, quick_result_english


def create_template_selector():
    """Create a template selector."""

    with gr.Column() as template_selector:
        gr.Markdown(t("pui.template_section_heading"))

        template_type = gr.Radio(
            choices=[
                (t("pui.template_choice_hand_tool"), "outil_manuel"),
                (t("pui.template_choice_tech_accessory"), "accessoire_tech"),
                (t("pui.template_choice_mechanical_part"), "piece_mecanique"),
                (t("pui.template_choice_electronic_gadget"), "gadget_electronique"),
                (t("pui.template_choice_pro_equipment"), "equipement_pro"),
                (t("pui.template_choice_mount_fixture"), "support_fixation")
            ],
            label=t("pui.template_type_label"),
            value="outil_manuel"
        )

        template_preview = gr.Textbox(
            label=t("pui.template_preview_label"),
            lines=3,
            interactive=False
        )

        use_template_btn = gr.Button(t("pui.use_template_btn"), variant="primary")

        def update_template_preview(template_type):
            templates = prompt_enhancer.templates
            if template_type in templates:
                return templates[template_type]['enhanced']
            return t("pui.template_not_found")

        def use_template(template_type):
            templates = prompt_enhancer.templates
            if template_type in templates:
                return templates[template_type]['enhanced']
            return ""

        template_type.change(
            fn=update_template_preview,
            inputs=[template_type],
            outputs=[template_preview]
        )

        use_template_btn.click(
            fn=use_template,
            inputs=[template_type],
            outputs=[gr.Textbox(visible=False)]  # Will be wired to the main prompt
        )

    return template_selector
