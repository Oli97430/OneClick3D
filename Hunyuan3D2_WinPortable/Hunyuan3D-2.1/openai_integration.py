"""
OpenAI integration for OneClick3D.
Enhances the smart prompter with GPT-4.
"""

import logging
import os
import json
from json import JSONDecodeError
import gradio as gr
from typing import Optional, Dict, List, Tuple
import openai
from datetime import datetime

from i18n import t

logger = logging.getLogger(__name__)

class OpenAIIntegration:
    """OpenAI integration class."""

    def __init__(self):
        self.api_key = None
        self.client = None
        self.is_connected = False
        self.conversation_history = []
        self.model = "gpt-4o-mini"  # Fast and cost-effective model

    def setup_api_key(self, api_key: str) -> Tuple[bool, str]:
        """Configure the OpenAI API key."""
        try:
            if not api_key.strip():
                return False, t("oai.err_empty_key")

            # OpenAI client configuration
            self.client = openai.OpenAI(api_key=api_key)
            self.api_key = api_key

            # Connection test
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Connection test"}],
                max_tokens=10
            )

            if response.choices[0].message.content:
                self.is_connected = True
                self.save_api_key(api_key)
                return True, t("oai.connect_success")
            else:
                return False, t("oai.connect_failed")

        except Exception as e:
            return False, t("oai.connect_error", error=str(e))

    _CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "openai_config.json")

    def save_api_key(self, api_key: str):
        """Save the API key to a local config file.

        WARNING: The key is stored in plaintext. For production use, consider
        a proper secret store or the OPENAI_API_KEY environment variable.
        """
        try:
            config = {
                "openai_api_key": api_key,
                "connected_at": datetime.now().isoformat(),
                "is_connected": True,
                "model": self.model
            }

            with open(self._CONFIG_FILE, "w") as f:
                json.dump(config, f, indent=2)

            # Restrict file permissions (owner-only read/write)
            try:
                os.chmod(self._CONFIG_FILE, 0o600)
            except OSError:
                pass  # chmod may not be effective on Windows

        except OSError as e:
            logger.error(f"Error saving config: {e}")

    def load_saved_config(self) -> bool:
        """Load the saved configuration."""
        try:
            if os.path.exists(self._CONFIG_FILE):
                with open(self._CONFIG_FILE, "r") as f:
                    config = json.load(f)

                api_key = config.get("openai_api_key")
                if api_key:
                    success, message = self.setup_api_key(api_key)
                    return success
            return False

        except (OSError, JSONDecodeError) as e:
            logger.error(f"Error loading config: {e}")
            return False

    def enhance_prompt_with_openai(self, user_prompt: str, enhancement_options: Dict) -> Tuple[str, str, Dict]:
        """Enhance a user prompt with OpenAI."""
        try:
            if not self.is_connected:
                return user_prompt, t("oai.err_not_connected"), {}

            # Build the system prompt
            system_prompt = self._build_openai_system_prompt(enhancement_options)

            # Messages for OpenAI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Improve this prompt for 3D generation: '{user_prompt}'"}
            ]

            # Generation via OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )

            if response.choices[0].message.content:
                # Parse the response
                enhanced_prompt, english_prompt, analysis = self._parse_openai_response(response.choices[0].message.content)

                # Save the conversation
                self.conversation_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "original": user_prompt,
                    "enhanced": enhanced_prompt,
                    "english": english_prompt,
                    "analysis": analysis
                })
                if len(self.conversation_history) > 100:
                    self.conversation_history = self.conversation_history[-100:]

                return enhanced_prompt, english_prompt, analysis
            else:
                return user_prompt, t("oai.err_no_response"), {}

        except Exception as e:
            return user_prompt, t("oai.err_openai", error=str(e)), {}

    def _build_openai_system_prompt(self, options: Dict) -> str:
        """Build the OpenAI system prompt specialized for tools and accessories."""
        system_prompt = """You are an expert in 3D design of TOOLS and technical ACCESSORIES. Your role is to improve prompts for the generation of 3D models of utilitarian objects.

SPECIALIZATION: Creation of tools, accessories, technical parts, equipment, gadgets, functional objects.

CRITICAL RULES:
1. GENERATE ONLY THE REQUESTED OBJECT - No additional objects
2. If the user asks for a "phone holder" -> generate ONLY the holder, NOT the phone
3. If the user asks for a "phone case" -> generate ONLY the case, NOT the phone
4. If the user asks for a "key holder" -> generate ONLY the holder, NOT the keys
5. If the user asks for a "pencil holder" -> generate ONLY the holder, NOT the pencils
6. Focus on the main UTILITARIAN OBJECT requested

Enhancement rules:
1. Enhance the prompt by adding TECHNICAL and FUNCTIONAL details
2. Include specifications: materials, dimensions, ergonomics, durability
3. Translate into English with specialized technical vocabulary
4. Analyze feasibility and functionality (score 1-10)
5. Suggest specific technical improvements

TECHNICAL ELEMENTS TO INCLUDE:
- Materials: ABS plastic, metal, aluminum, carbon, silicone
- Finishes: anodized, epoxy paint, anti-slip coating
- Ergonomics: ergonomic grip, textured grip, balancing
- Durability: shock resistance, waterproofing, maintenance
- Dimensions: realistic proportions, optimized weight
- Functionality: mechanisms, fasteners, compatibility

PRECISION EXAMPLES:
- "phone holder" -> "portable phone holder, metallic structure, stable base, adjustable angle, no phone"
- "phone case" -> "protective phone case, silicone, back cover, no phone"
- "key holder" -> "key holder pouch, leather, zipper closure, no keys"
- "pencil holder" -> "pencil holder, ceramic, modern design, no pencils"
- "tablet holder" -> "tablet holder, aluminum, articulated, no tablet"

STRICT response format:
FRENCH_ENHANCED: [enhanced prompt with technical details]
ENGLISH_TRANSLATED: [optimized technical English translation]
QUALITY_SCORE: [score 1-10 based on technical feasibility]
ANALYSIS: [detailed technical analysis]
SUGGESTIONS: [technical improvement suggestions]

Enabled enhancement options:"""

        if options.get("high_contrast", False):
            system_prompt += "\n- High contrast"
        if options.get("high_quality", False):
            system_prompt += "\n- High quality"
        if options.get("professional_style", False):
            system_prompt += "\n- Professional style"
        if options.get("optimized_lighting", False):
            system_prompt += "\n- Optimized lighting"
        if options.get("enhanced_texture", False):
            system_prompt += "\n- Enhanced texture"
        if options.get("composition", False):
            system_prompt += "\n- Composition"
        if options.get("saturated_colors", False):
            system_prompt += "\n- Saturated colors"
        if options.get("depth_of_field", False):
            system_prompt += "\n- Depth of field"

        return system_prompt

    def _parse_openai_response(self, response: str) -> Tuple[str, str, Dict]:
        """Parse the OpenAI response."""
        try:
            lines = response.strip().split('\n')
            enhanced_prompt = ""  # Fallback
            english_prompt = ""   # Fallback
            analysis = {}

            current_section = None
            content = []

            for line in lines:
                line = line.strip()
                if line.startswith("FRENCH_ENHANCED:"):
                    enhanced_prompt = line.replace("FRENCH_ENHANCED:", "").strip()
                elif line.startswith("ENGLISH_TRANSLATED:"):
                    english_prompt = line.replace("ENGLISH_TRANSLATED:", "").strip()
                elif line.startswith("QUALITY_SCORE:"):
                    score_text = line.replace("QUALITY_SCORE:", "").strip()
                    try:
                        analysis["score"] = int(score_text.split("/")[0])
                    except (ValueError, IndexError):
                        analysis["score"] = 5
                elif line.startswith("ANALYSIS:"):
                    if current_section and content:
                        analysis[current_section] = " ".join(content)
                    current_section = "analysis"
                    content = [line.replace("ANALYSIS:", "").strip()]
                elif line.startswith("SUGGESTIONS:"):
                    if current_section and content:
                        analysis[current_section] = " ".join(content)
                    current_section = "suggestions"
                    content = [line.replace("SUGGESTIONS:", "").strip()]
                elif current_section and line:
                    content.append(line)

            if current_section and content:
                analysis[current_section] = " ".join(content)

            return enhanced_prompt, english_prompt, analysis

        except Exception as e:
            logger.error(f"OpenAI parsing error: {e}")
            return "", "", {}

    def generate_technical_prompt_with_openai(self, specifications: Dict) -> str:
        """Generate a technical prompt using OpenAI."""
        try:
            if not self.is_connected:
                return self._generate_basic_technical_prompt(specifications)

            prompt = f"""Generate a detailed technical prompt for the creation of a 3D part with these specifications:

Description: {specifications.get('description', '')}
Dimensions: {specifications.get('length', 0)}mm x {specifications.get('width', 0)}mm x {specifications.get('height', 0)}mm
Material: {specifications.get('material', 'Plastic')}
Finish: {specifications.get('surface_finish', 'Smooth')}
Style: {specifications.get('style', 'Modern')}
Screw: {specifications.get('screw_type', 'None')}
Tolerance: {specifications.get('tolerance', '+/-0.5mm')}

IMPORTANT: The prompt must be in English, technical, precise, and optimized for 3D generation.
Dimensions must be respected with precision.
Include keywords: "dimensional accuracy", "precise measurements", "technical drawing style"
Include all necessary technical details."""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.3
            )

            if response.choices[0].message.content:
                return response.choices[0].message.content.strip()
            else:
                return self._generate_basic_technical_prompt(specifications)

        except Exception as e:
            logger.error(f"OpenAI technical error: {e}")
            return self._generate_basic_technical_prompt(specifications)

    def _generate_basic_technical_prompt(self, specifications: Dict) -> str:
        """Generate a basic technical prompt without OpenAI."""
        # Fallback to the existing method
        try:
            from prompt_enhancer import generate_technical_prompt
            return generate_technical_prompt(
                specifications.get('description', ''),
                specifications.get('length', 50),
                specifications.get('width', 30),
                specifications.get('height', 20),
                specifications.get('screw_type', 'None'),
                specifications.get('screw_length', 20),
                specifications.get('material', 'Plastic'),
                specifications.get('surface_finish', 'Smooth'),
                specifications.get('tolerance', '+/-0.5mm'),
                specifications.get('style', 'Modern')
            )
        except ImportError:
            # Simple fallback if the module does not exist
            return f"{specifications.get('description', '')}, {specifications.get('material', 'Plastic')} material, technical design"

    def get_conversation_history(self) -> List[Dict]:
        """Return the conversation history."""
        return self.conversation_history

    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []

    def disconnect(self):
        """Disconnect from OpenAI."""
        self.is_connected = False
        self.api_key = None
        self.client = None

        # Remove the saved configuration
        if os.path.exists(self._CONFIG_FILE):
            try:
                os.remove(self._CONFIG_FILE)
            except OSError as e:
                logger.warning(f"Could not remove {self._CONFIG_FILE}: {e}")

    def get_usage_stats(self) -> Dict:
        """Return usage statistics."""
        if not self.is_connected:
            return {"error": t("oai.stats_not_connected")}

        try:
            # Retrieve usage statistics (if available)
            return {
                "model": self.model,
                "conversations": len(self.conversation_history),
                "status": "Connected"
            }
        except (AttributeError, TypeError) as e:
            logger.warning(f"Failed to build usage stats: {e}")
            return {"error": t("oai.stats_unavailable")}

# Global instance
openai_integration = OpenAIIntegration()

def create_openai_ui():
    """Create the OpenAI user interface."""

    with gr.Accordion(t("oai.accordion_title"), open=False) as openai_accordion:
        gr.Markdown(t("oai.intro_markdown"))

        with gr.Row():
            api_key_input = gr.Textbox(
                label=t("oai.api_key_label"),
                placeholder="sk-...",
                type="password",
                info=t("oai.api_key_info")
            )

            connect_btn = gr.Button(t("oai.btn_connect"), variant="primary")
            disconnect_btn = gr.Button(t("oai.btn_disconnect"), variant="secondary")

        connection_status = gr.Textbox(
            label=t("oai.status_label"),
            value=t("oai.status_disconnected"),
            interactive=False
        )

        with gr.Row():
            test_connection_btn = gr.Button(t("oai.btn_test"), variant="secondary")
            clear_history_btn = gr.Button(t("oai.btn_clear_history"), variant="secondary")
            usage_stats_btn = gr.Button(t("oai.btn_stats"), variant="secondary")

        # Statistics display
        usage_stats_display = gr.Textbox(
            label=t("oai.stats_label"),
            interactive=False,
            visible=False
        )

        # Conversation history
        with gr.Accordion(t("oai.history_accordion"), open=False):
            openai_history = gr.Markdown(
                value=t("oai.history_empty"),
                label=t("oai.history_label")
            )

    return (openai_accordion, api_key_input, connect_btn, disconnect_btn,
            connection_status, test_connection_btn, clear_history_btn,
            usage_stats_btn, usage_stats_display, openai_history)

def connect_openai(api_key: str) -> Tuple[str, str]:
    """Connect to OpenAI."""
    success, message = openai_integration.setup_api_key(api_key)
    status = t("oai.status_connected") if success else message
    return status, ""

def disconnect_openai() -> Tuple[str, str]:
    """Disconnect from OpenAI."""
    openai_integration.disconnect()
    return t("oai.status_disconnected_done"), ""

def test_openai_connection() -> str:
    """Test the OpenAI connection."""
    if openai_integration.is_connected:
        try:
            response = openai_integration.client.chat.completions.create(
                model=openai_integration.model,
                messages=[{"role": "user", "content": "Quick test"}],
                max_tokens=10
            )
            if response.choices[0].message.content:
                return t("oai.test_active_ok")
            else:
                return t("oai.test_active_no_response")
        except Exception as e:
            return t("oai.test_error", error=str(e))
    else:
        return t("oai.err_not_connected")

def get_usage_stats() -> str:
    """Retrieve usage statistics."""
    stats = openai_integration.get_usage_stats()

    if "error" in stats:
        return f"[X] {stats['error']}"

    api_key_status = t("oai.api_key_configured") if openai_integration.api_key else t("oai.api_key_not_configured")
    stats_text = t(
        "oai.stats_text",
        model=stats.get('model', 'N/A'),
        conversations=stats.get('conversations', 0),
        status=stats.get('status', 'N/A'),
        api_key_status=api_key_status,
    )
    return stats_text

def update_openai_history() -> str:
    """Update the history display."""
    history = openai_integration.get_conversation_history()

    if not history:
        return t("oai.history_none")

    markdown_content = t("oai.history_header") + "\n\n"

    for i, entry in enumerate(reversed(history[-10:]), 1):  # Last 10 entries
        timestamp = entry.get('timestamp', '')
        original = entry.get('original', '')
        enhanced = entry.get('enhanced', '')
        english = entry.get('english', '')
        analysis = entry.get('analysis', {})

        markdown_content += t("oai.history_entry_title", index=i) + "\n"
        markdown_content += t("oai.history_entry_time", timestamp=timestamp) + "\n\n"
        markdown_content += t("oai.history_entry_original", text=original) + "\n\n"
        markdown_content += t("oai.history_entry_enhanced", text=enhanced) + "\n\n"
        markdown_content += t("oai.history_entry_english", text=english) + "\n\n"

        if analysis:
            score = analysis.get('score', 'N/A')
            markdown_content += t("oai.history_entry_score", score=score) + "\n\n"

            if 'suggestions' in analysis:
                markdown_content += t("oai.history_entry_suggestions", text=analysis['suggestions']) + "\n\n"

        markdown_content += "---\n\n"

    return markdown_content

def clear_openai_history() -> str:
    """Clear the OpenAI history."""
    openai_integration.clear_history()
    return t("oai.history_cleared")

# Automatic initialization
def init_openai():
    """Initialize OpenAI at startup."""
    return openai_integration.load_saved_config()
