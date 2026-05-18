# -*- coding: utf-8 -*-
"""
Module d'amélioration automatique des prompts pour OneClick3D
Améliore automatiquement les prompts pour obtenir de meilleurs résultats 3D
"""

import re
import random
from typing import Any, List, Dict, Tuple, Optional
from dataclasses import dataclass

# Dictionnaire de traduction français -> anglais amélioré
TRANSLATION_DICT = {
    # Modificateurs de qualité avancés
    "haute résolution": "high resolution, 4K",
    "ultra haute résolution": "ultra high resolution, 8K",
    "8K": "8K, ultra high definition",
    "4K": "4K, high definition",
    "détails nets": "sharp details, crisp details",
    "détails fins": "fine details, intricate details",
    "texture fine": "fine texture, detailed texture",
    "texture haute définition": "high definition texture, detailed texture",
    "rendu professionnel": "professional rendering, studio quality",
    "qualité studio": "studio quality, professional grade",
    "qualité photographique": "photographic quality, professional photography",
    "détails parfaits": "perfect details, flawless details",
    "rendu net": "sharp rendering, crisp rendering",
    "qualité premium": "premium quality, high-end quality",
    "résolution maximale": "maximum resolution, highest resolution",
    
    # Éclairage professionnel
    "éclairage dramatique": "dramatic lighting, cinematic lighting",
    "contraste élevé": "high contrast, strong contrast",
    "ombres profondes": "deep shadows, rich shadows",
    "lumière directionnelle": "directional lighting, focused lighting",
    "jeu d'ombres": "play of shadows, shadow interplay",
    "éclairage cinématographique": "cinematic lighting, film lighting",
    "éclairage studio": "studio lighting, professional studio lighting",
    "lumière douce": "soft light, diffused lighting",
    "éclairage naturel": "natural lighting, daylight",
    "contre-jour": "backlighting, rim lighting",
    "éclairage portrait professionnel": "professional portrait lighting, studio portrait lighting",
    "éclairage trois points": "three-point lighting, professional lighting setup",
    "éclairage ambiant": "ambient lighting, environmental lighting",
    "éclairage focal": "spot lighting, focused lighting",
    "éclairage uniforme": "uniform lighting, even lighting",
    "éclairage crépusculaire": "golden hour lighting, warm lighting",
    "éclairage froid": "cool lighting, blue lighting",
    "éclairage chaud": "warm lighting, orange lighting",
    
    # Style et réalisme avancés
    "photoréaliste": "photorealistic, hyperrealistic",
    "texture réaliste": "realistic texture, lifelike texture",
    "rendu réaliste": "realistic rendering, photorealistic rendering",
    "style photoréaliste": "photorealistic style, hyperrealistic style",
    "rendu hyperréaliste": "hyperrealistic rendering, ultra-realistic",
    "style cinématographique": "cinematic style, film-like quality",
    "qualité hollywoodienne": "Hollywood quality, movie-grade quality",
    "rendu commercial": "professional rendering, commercial quality",
    "style commercial": "commercial style, advertising quality",
    "qualité publicitaire": "advertising quality, commercial grade",
    "rendu artistique": "artistic rendering, artistic quality",
    "style conceptuel": "conceptual style, concept art quality",
    "rendu technique": "technical rendering, technical illustration",
    
    # Composition professionnelle
    "composition centrée": "centered composition, balanced composition",
    "règle des tiers": "rule of thirds, professional composition",
    "cadrage parfait": "perfect framing, optimal framing",
    "perspective équilibrée": "balanced perspective, harmonious perspective",
    "mise en scène soignée": "careful staging, professional staging",
    "composition harmonieuse": "harmonious composition, balanced composition",
    "cadrage professionnel": "professional framing, expert composition",
    "perspective dynamique": "dynamic perspective, engaging composition",
    "composition artistique": "artistic composition, creative framing",
    "mise en scène parfaite": "perfect staging, ideal composition",
    "cadrage cinématographique": "cinematic framing, film composition",
    "perspective épique": "epic perspective, grand composition",
    "composition professionnelle": "professional composition",
    "composition équilibrée": "balanced composition",
    
    # Textures et matériaux avancés
    "texture détaillée": "detailed texture, intricate texture",
    "surface réaliste": "realistic surface, lifelike surface",
    "matériau visible": "visible material, distinct material",
    "détails de surface": "surface details, surface texture",
    "rendu matériau": "material rendering, material definition",
    "texture métallique": "metallic texture, metal surface",
    "texture rugueuse": "rough texture, coarse surface",
    "texture lisse": "smooth texture, polished surface",
    "texture organique": "organic texture, natural texture",
    "texture artificielle": "artificial texture, synthetic material",
    "rendu PBR": "PBR rendering, physically based rendering",
    "matériau physique": "physical material, realistic material",
    
    # Couleurs et palettes
    "couleurs saturées": "saturated colors, vibrant colors",
    "palette vibrante": "vibrant palette, rich color palette",
    "contraste coloré": "color contrast, chromatic contrast",
    "couleurs naturelles": "natural colors, realistic colors",
    "saturation optimale": "optimal saturation, perfect saturation",
    "gamme colorimétrique": "color range, color spectrum",
    "couleurs harmonieuses": "harmonious colors, balanced colors",
    "palette professionnelle": "professional palette, expert color choice",
    "couleurs cinématographiques": "cinematic colors, film color grading",
    "saturation élevée": "high saturation, intense colors",
    "couleurs pastel": "pastel colors, soft colors",
    "couleurs vives": "bright colors, vivid colors",
    "monochrome": "monochrome, single color",
    "couleurs complémentaires": "complementary colors, contrasting colors",
    
    # Mots courants et objets
    "un": "a",
    "une": "a", 
    "le": "the",
    "la": "the",
    "les": "the",
    "des": "some",
    "du": "some",
    "de": "of",
    "sur": "on",
    "dans": "in",
    "avec": "with",
    "pour": "for",
    "fond": "background",
    "arrière-plan": "background",
    "premier plan": "foreground",
    "plan moyen": "midground",
    
    # Couleurs de base
    "blanc": "white",
    "noir": "black",
    "rouge": "red",
    "vert": "green",
    "bleu": "blue",
    "jaune": "yellow",
    "orange": "orange",
    "violet": "purple",
    "rose": "pink",
    "gris": "gray",
    "marron": "brown",
    "beige": "beige",
    "turquoise": "turquoise",
    "cyan": "cyan",
    "magenta": "magenta",
    
    # Animaux
    "chat": "cat",
    "chien": "dog",
    "oiseau": "bird",
    "poisson": "fish",
    "cheval": "horse",
    "vache": "cow",
    "mouton": "sheep",
    "cochon": "pig",
    "lapin": "rabbit",
    "souris": "mouse",
    "lion": "lion",
    "tigre": "tiger",
    "éléphant": "elephant",
    "girafe": "giraffe",
    "ours": "bear",
    "loup": "wolf",
    "renard": "fox",
    "cerf": "deer",
    "écureuil": "squirrel",
    
    # Nature et végétaux
    "feuille": "leaf",
    "arbre": "tree",
    "fleur": "flower",
    "herbe": "grass",
    "bush": "bush",
    "branche": "branch",
    "tronc": "trunk",
    "racine": "root",
    "pétale": "petal",
    "tige": "stem",
    "graine": "seed",
    "fruit": "fruit",
    "légume": "vegetable",
    "forêt": "forest",
    "jardin": "garden",
    "parc": "park",
    "montagne": "mountain",
    "colline": "hill",
    "vallée": "valley",
    "rivière": "river",
    "lac": "lake",
    "océan": "ocean",
    "mer": "sea",
    "plage": "beach",
    "sable": "sand",
    "roche": "rock",
    "pierre": "stone",
    "nuage": "cloud",
    "ciel": "sky",
    "soleil": "sun",
    "lune": "moon",
    "étoile": "star",
    
    # Objets et véhicules
    "voiture": "car",
    "camion": "truck",
    "moto": "motorcycle",
    "vélo": "bicycle",
    "avion": "airplane",
    "bateau": "boat",
    "train": "train",
    "bus": "bus",
    "maison": "house",
    "bâtiment": "building",
    "immeuble": "building",
    "pont": "bridge",
    "route": "road",
    "rue": "street",
    "chemin": "path",
    "porte": "door",
    "fenêtre": "window",
    "toit": "roof",
    "mur": "wall",
    "sol": "floor",
    "plafond": "ceiling",
    "chaise": "chair",
    "table": "table",
    "lit": "bed",
    "armoire": "wardrobe",
    "téléphone": "phone",
    "ordinateur": "computer",
    "livre": "book",
    "crayon": "pencil",
    "stylo": "pen",
    "papier": "paper",
    "café": "coffee",
    "thé": "tea",
    "eau": "water",
    "nourriture": "food",
    "pain": "bread",
    "viande": "meat",
    "fromage": "cheese",
    "œuf": "egg",
    "lait": "milk",
    "jus": "juice",
    "bière": "beer",
    "vin": "wine",
    "plante": "plant",
    "meuble": "furniture",
    "outil": "tool",
    "objet": "object",
    "animal": "animal",
    "nature": "nature",
    "portrait": "portrait",
    "personne": "person",
    "visage": "face",
    "corps": "body",
    "main": "hand",
    "pied": "foot",
    "œil": "eye",
    "nez": "nose",
    "bouche": "mouth",
    "cheveux": "hair",
    "peau": "skin",
    "texture": "texture",
    "surface": "surface",
    "matériau": "material",
    "lisse": "smooth",
    "rugueux": "rough",
    "brillant": "shiny",
    "mat": "matte",
    "détails": "details",
    "finition": "finish",
    "style": "style",
    "moderne": "modern",
    "classique": "classic",
    "artistique": "artistic",
    "minimaliste": "minimalist",
    "stylisé": "stylized",
    "réaliste": "realistic",
    "cartoon": "cartoon",
    "anime": "anime"
}


@dataclass
class EnhancementOptions:
    """Options d'amélioration des prompts"""
    high_contrast: bool = True
    high_quality: bool = True
    professional_look: bool = True
    enhanced_lighting: bool = True
    improved_texture: bool = True
    better_composition: bool = True
    saturated_colors: bool = False
    depth_of_field: bool = False


class PromptEnhancer:
    """Classe principale pour l'amélioration des prompts"""
    
    def __init__(self):
        self.style_modifiers = self._load_style_modifiers()
        self.negative_prompts = self._load_negative_prompts()
        self.templates = self._load_templates()
        self.quality_indicators = self._load_quality_indicators()
    
    def _load_style_modifiers(self) -> Dict[str, List[str]]:
        """Charge les modificateurs stylistiques avec une grande variété de styles"""
        return {
            'realistic': [
                "photoréaliste", "haute résolution", "détails nets",
                "texture réaliste", "éclairage naturel", "rendu professionnel"
            ],
            'contrast': [
                "éclairage dramatique", "contraste élevé", "ombres profondes",
                "lumière directionnelle", "jeu d'ombres", "éclairage cinématographique"
            ],
            'quality': [
                "8K", "ultra haute résolution", "détails fins",
                "texture haute définition", "rendu professionnel", "qualité studio"
            ],
            'composition': [
                "composition centrée", "règle des tiers", "cadrage parfait",
                "perspective équilibrée", "mise en scène soignée", "composition harmonieuse"
            ],
            'lighting': [
                "éclairage studio", "lumière douce", "éclairage naturel",
                "contre-jour", "éclairage dramatique", "lumière directionnelle"
            ],
            'texture': [
                "texture détaillée", "surface réaliste", "matériau visible",
                "texture haute définition", "détails de surface", "rendu matériau"
            ],
            'colors': [
                "couleurs saturées", "palette vibrante", "contraste coloré",
                "couleurs naturelles", "saturation optimale", "gamme colorimétrique"
            ],
            # Styles artistiques
            'artistic_styles': [
                "style impressionniste", "style cubiste", "style surréaliste",
                "style expressionniste", "style minimaliste", "style baroque",
                "style rococo", "style art nouveau", "style art déco",
                "style Bauhaus", "style constructiviste", "style futuriste",
                "style cyberpunk", "style steampunk", "style dieselpunk",
                "style biopunk", "style solarpunk", "style atompunk"
            ],
            # Styles techniques et industriels
            'technical_styles': [
                "style industriel", "design industriel", "esthétique industrielle",
                "style mécanique", "design mécanique", "style robotique",
                "design robotique", "style cybernétique", "design cybernétique",
                "style aéronautique", "design aéronautique", "style maritime",
                "design maritime", "style automobile", "design automobile",
                "style militaire", "design militaire", "style médical",
                "design médical", "style laboratoire", "design laboratoire"
            ],
            # Styles de finitions
            'finish_styles': [
                "finition anodisée", "finition chromée", "finition nickelée",
                "finition dorée", "finition argentée", "finition cuivrée",
                "finition brune", "finition noire", "finition blanche",
                "finition mate", "finition brillante", "finition satinée",
                "finition texturée", "finition gravée", "finition laser",
                "finition sérigraphiée", "finition tamponnée", "finition séchée"
            ],
            # Styles de matériaux
            'material_styles': [
                "aspect métal brut", "aspect métal usiné", "aspect métal poli",
                "aspect plastique ABS", "aspect plastique PC", "aspect plastique PP",
                "aspect caoutchouc", "aspect silicone", "aspect carbone",
                "aspect fibre de verre", "aspect céramique", "aspect porcelaine",
                "aspect verre", "aspect cristal", "aspect bois massif",
                "aspect contreplaqué", "aspect MDF", "aspect OSB"
            ],
            # Styles d'éclairage avancés
            'advanced_lighting': [
                "éclairage Rembrandt", "éclairage butterfly", "éclairage loop",
                "éclairage split", "éclairage rim", "éclairage hair",
                "éclairage kicker", "éclairage background", "éclairage practical",
                "éclairage motivated", "éclairage unmotivated", "éclairage hard",
                "éclairage soft", "éclairage diffused", "éclairage specular",
                "éclairage ambient", "éclairage directional", "éclairage point"
            ],
            # Styles de rendu
            'rendering_styles': [
                "rendu wireframe", "rendu flat", "rendu gouraud",
                "rendu phong", "rendu blinn", "rendu cook-torrance",
                "rendu PBR", "rendu NPR", "rendu cel-shading",
                "rendu toon", "rendu cartoon", "rendu anime",
                "rendu manga", "rendu comic", "rendu sketch",
                "rendu watercolor", "rendu oil painting", "rendu pencil"
            ],
            # Styles d'environnement
            'environment_styles': [
                "environnement studio", "environnement atelier", "environnement laboratoire",
                "environnement industriel", "environnement domestique", "environnement bureau",
                "environnement extérieur", "environnement urbain", "environnement rural",
                "environnement futuriste", "environnement rétro", "environnement vintage",
                "environnement moderne", "environnement classique", "environnement minimaliste"
            ],
            # Styles de couleur et atmosphère
            'color_atmosphere': [
                "atmosphère chaude", "atmosphère froide", "atmosphère neutre",
                "palette monochrome", "palette bichrome", "palette trichrome",
                "palette pastel", "palette vives", "palette sombres",
                "palette claires", "palette saturées", "palette désaturées",
                "tonalité bleue", "tonalité rouge", "tonalité verte",
                "tonalité jaune", "tonalité orange", "tonalité violette"
            ],
            # Styles de perspective et caméra
            'perspective_styles': [
                "vue de face", "vue de profil", "vue de dos", "vue de dessus",
                "vue de dessous", "vue isométrique", "vue axonométrique",
                "vue perspective", "vue orthographique", "vue cavalière",
                "angle plongée", "angle contre-plongée", "angle latéral",
                "angle frontal", "angle diagonal", "angle dynamique"
            ]
        }
    
    def _load_negative_prompts(self) -> Dict[str, List[str]]:
        """Charge les prompts négatifs"""
        return {
            'default': [
                "flou", "pixelisé", "artéfacts", "déformation",
                "qualité basse", "rendu amateur", "bruit numérique"
            ],
            'high_quality': [
                "compression", "résolution basse", "détails manquants",
                "texture floue", "rendu bas de gamme", "qualité dégradée"
            ]
        }
    
    def _load_templates(self) -> Dict[str, Dict[str, str]]:
        """Charge les templates de prompts spécialisés pour outils et accessoires"""
        return {
            'outil_manuel': {
                'base': "{outil} {matiere}, poignée ergonomique",
                'enhanced': "{outil} {matiere}, poignée ergonomique anti-dérapante, finition anodisée, résistance aux chocs, équilibrage parfait, design industriel, haute précision, étanchéité IP54"
            },
            'accessoire_tech': {
                'base': "{accessoire} {fonction}, {connectivite}",
                'enhanced': "{accessoire} {fonction}, {connectivite}, coque aluminium anodisée, interface utilisateur intuitive, LED d'état, résistance aux chocs MIL-STD, design modulaire, maintenance simplifiée"
            },
            'piece_mecanique': {
                'base': "{piece} {dimensions}, {fixation}",
                'enhanced': "{piece} {dimensions}, {fixation}, matériau acier inoxydable, traitement de surface chromé, tolérances micrométriques, résistance à la corrosion, design optimisé, compatibilité standard"
            },
            'gadget_electronique': {
                'base': "{gadget} {technologie}, {alimentation}",
                'enhanced': "{gadget} {technologie}, {alimentation}, boîtier plastique ABS renforcé, écran haute résolution, connectivité sans fil, autonomie optimisée, design ergonomique, certification CE"
            },
            'equipement_pro': {
                'base': "{equipement} {secteur}, {portabilite}",
                'enhanced': "{equipement} {secteur}, {portabilite}, construction robuste, matériaux de qualité aéronautique, certification professionnelle, maintenance préventive, documentation technique complète, garantie étendue"
            },
            'support_fixation': {
                'base': "{support} {charge}, {montage}",
                'enhanced': "{support} {charge}, {montage}, structure aluminium extrudé, système de fixation rapide, réglage micrométrique, résistance aux vibrations, installation sans outil, compatibilité universelle"
            }
        }
    
    def _load_quality_indicators(self) -> List[str]:
        """Charge les indicateurs de qualité"""
        return [
            "haute résolution", "8K", "ultra haute définition",
            "détails nets", "texture fine", "rendu professionnel",
            "qualité studio", "détails fins", "texture haute définition"
        ]
    
    def analyze_prompt_quality(self, prompt: str) -> Dict[str, Any]:
        """Analyse la qualité du prompt et identifie les améliorations possibles"""
        analysis = {
            'has_lighting': self._has_lighting_info(prompt),
            'has_style': self._has_style_info(prompt),
            'has_quality': self._has_quality_indicators(prompt),
            'has_composition': self._has_composition_info(prompt),
            'has_texture': self._has_texture_info(prompt),
            'length_score': self._calculate_length_score(prompt),
            'suggestions': []
        }
        
        # Génération des suggestions
        if not analysis['has_lighting']:
            analysis['suggestions'].append("Ajouter des informations d'éclairage")
        
        if not analysis['has_style']:
            analysis['suggestions'].append("Préciser le style visuel")
        
        if not analysis['has_quality']:
            analysis['suggestions'].append("Ajouter des indicateurs de qualité")
        
        if not analysis['has_composition']:
            analysis['suggestions'].append("Améliorer la composition")
        
        if not analysis['has_texture']:
            analysis['suggestions'].append("Détailler les textures")
        
        if analysis['length_score'] < 0.3:
            analysis['suggestions'].append("Enrichir la description")
        
        return analysis
    
    def _has_lighting_info(self, prompt: str) -> bool:
        """Vérifie si le prompt contient des informations d'éclairage"""
        lighting_keywords = [
            "éclairage", "lumière", "contre-jour", "studio", "naturel",
            "dramatique", "doux", "directionnel", "ombres"
        ]
        return any(keyword in prompt.lower() for keyword in lighting_keywords)
    
    def _has_style_info(self, prompt: str) -> bool:
        """Vérifie si le prompt contient des informations de style"""
        style_keywords = [
            "réalis", "cartoon", "anime", "minimaliste", "artistique",
            "photoréaliste", "stylisé", "moderne", "classique"
        ]
        return any(keyword in prompt.lower() for keyword in style_keywords)
    
    def _has_quality_indicators(self, prompt: str) -> bool:
        """Vérifie si le prompt contient des indicateurs de qualité"""
        return any(indicator in prompt.lower() for indicator in self.quality_indicators)
    
    def _has_composition_info(self, prompt: str) -> bool:
        """Vérifie si le prompt contient des informations de composition"""
        composition_keywords = [
            "centré", "composition", "cadrage", "perspective",
            "mise en scène", "équilibré", "harmonieux"
        ]
        return any(keyword in prompt.lower() for keyword in composition_keywords)
    
    def _has_texture_info(self, prompt: str) -> bool:
        """Vérifie si le prompt contient des informations de texture"""
        texture_keywords = [
            "texture", "surface", "matériau", "lisse", "rugueux",
            "brillant", "mat", "détails", "finition"
        ]
        return any(keyword in prompt.lower() for keyword in texture_keywords)
    
    def _calculate_length_score(self, prompt: str) -> float:
        """Calcule un score basé sur la longueur du prompt"""
        words = len(prompt.split())
        if words < 5:
            return 0.1
        elif words < 10:
            return 0.3
        elif words < 20:
            return 0.6
        elif words < 30:
            return 0.8
        else:
            return 1.0
    
    def _correct_prompt_for_single_object(self, prompt: str) -> str:
        """Corrige le prompt pour éviter la génération d'objets supplémentaires"""
        prompt_lower = prompt.lower()
        
        # Dictionnaire de corrections pour éviter les objets supplémentaires
        corrections = {
            # Supports et accessoires
            "support de téléphone": "support pour téléphone portable, structure métallique, sans téléphone",
            "support pour téléphone": "support pour téléphone portable, structure métallique, sans téléphone",
            "coque de téléphone": "coque protectrice pour téléphone, silicone, sans téléphone",
            "coque pour téléphone": "coque protectrice pour téléphone, silicone, sans téléphone",
            "étui pour clés": "étui porte-clés, cuir, fermeture éclair, sans clés",
            "étui de clés": "étui porte-clés, cuir, fermeture éclair, sans clés",
            "porte-crayons": "porte-crayons, céramique, design moderne, sans crayons",
            "porte-crayon": "porte-crayons, céramique, design moderne, sans crayons",
            "support pour tablette": "support pour tablette, aluminium, articulé, sans tablette",
            "support de tablette": "support pour tablette, aluminium, articulé, sans tablette",
            "support pour ordinateur": "support pour ordinateur portable, métal, ajustable, sans ordinateur",
            "support d'ordinateur": "support pour ordinateur portable, métal, ajustable, sans ordinateur",
            
            # Conteneurs et boîtes
            "boîte pour bijoux": "boîte à bijoux, bois, compartiments, sans bijoux",
            "boîte de bijoux": "boîte à bijoux, bois, compartiments, sans bijoux",
            "coffret pour outils": "coffret à outils, plastique, compartiments, sans outils",
            "coffret d'outils": "coffret à outils, plastique, compartiments, sans outils",
            
            # Vêtements et accessoires
            "pochette pour téléphone": "pochette de téléphone, cuir, fermeture, sans téléphone",
            "pochette de téléphone": "pochette de téléphone, cuir, fermeture, sans téléphone",
            "bandoulière pour appareil photo": "bandoulière d'appareil photo, cuir, réglable, sans appareil photo",
            "bandoulière d'appareil photo": "bandoulière d'appareil photo, cuir, réglable, sans appareil photo",
        }
        
        # Vérifier et appliquer les corrections
        for pattern, replacement in corrections.items():
            if pattern in prompt_lower:
                # Remplacer le pattern par la version corrigée
                corrected_prompt = prompt.replace(pattern, replacement)
                return corrected_prompt
        
        # Si pas de correction spécifique, ajouter des précisions génériques
        if any(word in prompt_lower for word in ["support", "coque", "étui", "porte-", "boîte", "coffret"]):
            # Ajouter une précision pour éviter les objets supplémentaires
            if "sans" not in prompt_lower and "seulement" not in prompt_lower:
                prompt += ", objet seul, sans accessoires"
        
        return prompt
    
    def enhance_prompt(self, prompt: str, options: EnhancementOptions) -> str:
        """Améliore automatiquement le prompt selon les options sélectionnées"""
        # Correction préalable pour éviter les objets supplémentaires
        corrected_prompt = self._correct_prompt_for_single_object(prompt)
        enhanced_parts = [corrected_prompt.strip()]
        
        # Analyse du prompt original pour détecter ce qui manque
        analysis = self.analyze_prompt_quality(corrected_prompt)
        
        # Ajout automatique des paramètres manquants
        if not analysis['has_lighting'] and options.enhanced_lighting:
            enhanced_parts.extend(self._get_random_modifiers('lighting', 1))
        
        if not analysis['has_style'] and options.professional_look:
            enhanced_parts.extend(self._get_random_modifiers('realistic', 1))
        
        if not analysis['has_quality'] and options.high_quality:
            enhanced_parts.extend(self._get_random_modifiers('quality', 1))
        
        if not analysis['has_composition'] and options.better_composition:
            enhanced_parts.extend(self._get_random_modifiers('composition', 1))
        
        if not analysis['has_texture'] and options.improved_texture:
            enhanced_parts.extend(self._get_random_modifiers('texture', 1))
        
        # Ajout des modificateurs selon les options (en plus des paramètres manquants)
        if options.high_contrast:
            enhanced_parts.extend(self._get_random_modifiers('contrast', 1))
        
        if options.high_quality and analysis['has_quality']:  # Ajout seulement si pas déjà ajouté
            enhanced_parts.extend(self._get_random_modifiers('quality', 1))
        
        if options.professional_look and analysis['has_style']:  # Ajout seulement si pas déjà ajouté
            enhanced_parts.extend(self._get_random_modifiers('realistic', 1))
        
        if options.saturated_colors:
            enhanced_parts.extend(self._get_random_modifiers('colors', 1))
        
        # Assemblage du prompt final
        enhanced_prompt = ", ".join(enhanced_parts)
        
        # Nettoyage et optimisation
        enhanced_prompt = self._clean_prompt(enhanced_prompt)
        
        return enhanced_prompt
    
    def _get_random_modifiers(self, category: str, count: int) -> List[str]:
        """Récupère des modificateurs aléatoires d'une catégorie"""
        if category not in self.style_modifiers:
            return []
        
        modifiers = self.style_modifiers[category].copy()
        random.shuffle(modifiers)
        return modifiers[:count]
    
    def get_random_style_suggestion(self, count: int = 3) -> List[str]:
        """Return random style suggestions across all categories."""
        # Collect styles from every category
        all_styles = []
        for category, styles in self.style_modifiers.items():
            all_styles.extend(styles)
        
        # Retourner un échantillon aléatoire
        if len(all_styles) <= count:
            return all_styles.copy()
        
        return random.sample(all_styles, count)
    
    def get_styles_by_category(self, category: str) -> List[str]:
        """Récupère tous les styles d'une catégorie spécifique"""
        return self.style_modifiers.get(category, [])
    
    def get_all_style_categories(self) -> List[str]:
        """Récupère toutes les catégories de styles disponibles"""
        return list(self.style_modifiers.keys())
    
    def _clean_prompt(self, prompt: str) -> str:
        """Nettoie et optimise le prompt"""
        # Supprime les doublons
        parts = [part.strip() for part in prompt.split(',')]
        unique_parts = []
        seen = set()
        
        for part in parts:
            if part.lower() not in seen:
                unique_parts.append(part)
                seen.add(part.lower())
        
        # Rejoint les parties
        cleaned = ", ".join(unique_parts)
        
        # Capitalise la première lettre
        if cleaned:
            cleaned = cleaned[0].upper() + cleaned[1:]
        
        return cleaned
    
    def generate_negative_prompt(self, options: EnhancementOptions) -> str:
        """Génère un prompt négatif basé sur les options"""
        negative_parts = []
        
        # Prompts négatifs de base
        negative_parts.extend(self.negative_prompts['default'])
        
        # Prompts négatifs pour haute qualité
        if options.high_quality:
            negative_parts.extend(self.negative_prompts['high_quality'])
        
        return ", ".join(negative_parts)
    
    def suggest_improvements(self, prompt: str) -> List[str]:
        """Suggère des améliorations spécifiques pour un prompt"""
        analysis = self.analyze_prompt_quality(prompt)
        suggestions = []
        
        if not analysis['has_lighting']:
            suggestions.append("💡 Ajoutez : 'éclairage studio professionnel'")
        
        if not analysis['has_style']:
            suggestions.append("🎨 Ajoutez : 'style photoréaliste'")
        
        if not analysis['has_quality']:
            suggestions.append("⭐ Ajoutez : 'haute résolution, détails nets'")
        
        if not analysis['has_composition']:
            suggestions.append("📐 Ajoutez : 'composition centrée'")
        
        if not analysis['has_texture']:
            suggestions.append("🔍 Ajoutez : 'texture détaillée'")
        
        if analysis['length_score'] < 0.5:
            suggestions.append("📝 Enrichissez la description avec plus de détails")
        
        return suggestions
    
    def get_template_suggestions(self, prompt: str) -> List[Dict[str, str]]:
        """Suggest templates matching the prompt content."""
        suggestions = []
        prompt_lower = prompt.lower()

        # Map keywords to existing template keys
        keyword_map = {
            'outil_manuel': ['outil', 'clé', 'tournevis', 'marteau', 'pince'],
            'accessoire_tech': ['accessoire', 'téléphone', 'support', 'coque', 'tablette'],
            'piece_mecanique': ['pièce', 'vis', 'écrou', 'boulon', 'axe', 'engrenage'],
            'gadget_electronique': ['gadget', 'électronique', 'capteur', 'led', 'circuit'],
            'equipement_pro': ['équipement', 'professionnel', 'machine', 'appareil'],
            'support_fixation': ['support', 'fixation', 'montage', 'rail', 'bride'],
        }

        for template_key, keywords in keyword_map.items():
            if any(kw in prompt_lower for kw in keywords):
                if template_key in self.templates:
                    suggestions.append({
                        'type': template_key,
                        'template': self.templates[template_key]['enhanced'],
                        'description': f'Template: {template_key.replace("_", " ")}'
                    })

        return suggestions
    
    def translate_to_english(self, french_prompt: str) -> str:
        """Traduit un prompt français en anglais avec un système intelligent"""
        # Nettoyer le prompt d'entrée
        clean_prompt = french_prompt.lower().strip()
        
        # Diviser en mots et phrases
        words = clean_prompt.split()
        translated_words = []
        
        # Traduire mot par mot avec contexte
        i = 0
        while i < len(words):
            word = words[i]
            translated = word  # Par défaut, garder le mot tel quel
            
            # Chercher des correspondances dans le dictionnaire
            for french_term, english_term in TRANSLATION_DICT.items():
                # Vérifier si le terme français correspond (mot complet ou phrase)
                if word == french_term.lower():
                    translated = english_term.lower()
                    break
                elif ' ' in french_term and i + len(french_term.split()) <= len(words):
                    # Vérifier les phrases multi-mots
                    phrase = ' '.join(words[i:i+len(french_term.split())])
                    if phrase == french_term.lower():
                        translated = english_term.lower()
                        i += len(french_term.split()) - 1  # Sauter les mots déjà traités
                        break
            
            translated_words.append(translated)
            i += 1
        
        # Rejoindre les mots traduits
        english_prompt = ' '.join(translated_words)
        
        # Appliquer des règles de grammaire anglaise
        english_prompt = self._apply_english_grammar_rules(english_prompt)
        
        # Nettoyer et formater
        english_prompt = self._clean_prompt(english_prompt)
        return english_prompt
    
    def _apply_english_grammar_rules(self, prompt: str) -> str:
        """Applique des règles de grammaire anglaise pour améliorer la traduction"""
        # Remplacer les articles français par des articles anglais appropriés
        prompt = re.sub(r'\ba\s+([aeiou])', r'an \1', prompt)  # a -> an devant voyelle
        
        # Note: plural-stripping was removed — "the cats" is valid English
        
        # Améliorer les connecteurs
        prompt = prompt.replace(' et ', ', ')
        prompt = prompt.replace(' avec ', ' with ')
        prompt = prompt.replace(' dans ', ' in ')
        prompt = prompt.replace(' sur ', ' on ')
        prompt = prompt.replace(' pour ', ' for ')
        
        # Capitaliser la première lettre
        if prompt:
            prompt = prompt[0].upper() + prompt[1:]
        
        return prompt
    
    def enhance_and_translate(self, prompt: str, options: EnhancementOptions) -> Tuple[str, str]:
        """Améliore le prompt et le traduit en anglais"""
        # Amélioration du prompt français
        enhanced_french = self.enhance_prompt(prompt, options)
        
        # Traduction en anglais
        enhanced_english = self.translate_to_english(enhanced_french)
        
        return enhanced_french, enhanced_english


# Instance globale pour utilisation dans l'application
prompt_enhancer = PromptEnhancer()