# ❓ OneClick3D - FAQ (Foire Aux Questions)

## 📋 Table des Matières

1. [Questions Générales](#questions-générales)
2. [Installation et Configuration](#installation-et-configuration)
3. [Utilisation et Fonctionnalités](#utilisation-et-fonctionnalités)
4. [Problèmes Techniques](#problèmes-techniques)
5. [Optimisation et Performances](#optimisation-et-performances)
6. [Export et Formats](#export-et-formats)
7. [Support et Communauté](#support-et-communauté)

---

## 🤔 Questions Générales

### **Q: Qu'est-ce que OneClick3D ?**
**R:** OneClick3D est une application d'intelligence artificielle française qui génère des modèles 3D haute qualité à partir d'images ou de descriptions textuelles. L'application fonctionne 100% hors ligne et est entièrement gratuite.

### **Q: Quelles sont les principales fonctionnalités ?**
**R:** 
- 🖼️ **Image vers 3D** : Conversion d'images en modèles 3D
- 📝 **Texte vers 3D** : Génération à partir de descriptions
- 🔧 **Créateur de Pièces Techniques** : Outil spécialisé pour pièces industrielles
- 🎨 **Amélioration des Prompts** : Optimisation automatique des descriptions
- 📚 **Galerie et Historique** : Sauvegarde des créations
- 📦 **Export Multi-Formats** : STL, GLB, OBJ

### **Q: L'application est-elle vraiment gratuite ?**
**R:** Oui, OneClick3D est 100% gratuit et open source. Aucun abonnement, aucune limitation de temps, aucune fonctionnalité payante.

### **Q: Fonctionne-t-elle hors ligne ?**
**R:** Oui, une fois les modèles téléchargés lors du premier lancement, l'application fonctionne entièrement hors ligne. Aucune connexion internet requise pour la génération.

### **Q: Quelles sont les différences entre les versions 2.0 et 2.1 ?**
**R:** 
- **Version 2.0** : Fonctionnalités complètes, interface standard
- **Version 2.1** : Version optimisée, performances améliorées, interface simplifiée
- **Version Mini** : Version légère pour configurations limitées

---

## 🚀 Installation et Configuration

### **Q: Quels sont les prérequis système ?**
**R:**
- **OS** : Windows 10/11 (64-bit)
- **RAM** : 8GB minimum (16GB recommandé)
- **GPU** : NVIDIA avec CUDA (recommandé)
- **Espace disque** : 10GB libres
- **Processeur** : Intel/AMD moderne

### **Q: Comment installer OneClick3D ?**
**R:**
1. Télécharger et extraire l'archive
2. Double-clic sur "OneClick3D Launcher.exe"
3. Sélectionner la version souhaitée
4. Attendre le téléchargement des modèles (première fois)
5. L'interface web s'ouvre automatiquement

### **Q: Le premier lancement prend du temps, est-ce normal ?**
**R:** Oui, c'est normal. Le premier lancement :
- Télécharge les modèles IA (plusieurs GB)
- Compile les composants CUDA
- Configure l'environnement
- Peut prendre 10-30 minutes selon la connexion

### **Q: Puis-je utiliser l'application sans GPU NVIDIA ?**
**R:** Oui, mais avec des limitations :
- **Avec GPU NVIDIA** : Performance optimale, génération rapide
- **Sans GPU** : Mode CPU uniquement, génération très lente
- **GPU AMD/Intel** : Support limité, performances réduites

### **Q: Comment vérifier si CUDA est installé ?**
**R:**
```bash
# Ouvrir un terminal et exécuter :
nvidia-smi
# Si CUDA est installé, vous verrez les informations GPU
```

---

## 🎨 Utilisation et Fonctionnalités

### **Q: Comment générer un modèle 3D à partir d'une image ?**
**R:**
1. Aller dans l'onglet "Image Prompt"
2. Glisser-déposer votre image ou cliquer pour sélectionner
3. Cliquer "🚀 Gen Shape" pour un modèle blanc
4. Cliquer "🎨 Gen Textured Shape" pour un modèle avec textures
5. Télécharger le fichier STL/GLB généré

### **Q: Quels types d'images fonctionnent le mieux ?**
**R:**
**✅ Recommandé :**
- Objets sur fond blanc/transparent
- Éclairage uniforme
- Contraste élevé
- Résolution 512x512 à 1024x1024
- Objet centré et bien cadré

**❌ À éviter :**
- Arrière-plans complexes
- Éclairage variable
- Objets multiples
- Images floues ou pixelisées

### **Q: Comment utiliser le générateur de texte vers 3D ?**
**R:**
1. Aller dans l'onglet "Text Prompt"
2. Saisir votre description en français
3. Optionnel : Utiliser l'amélioration des prompts
4. Cliquer "🚀 Gen Shape"
5. Télécharger le résultat

### **Q: Qu'est-ce que l'amélioration des prompts ?**
**R:** L'amélioration des prompts est un outil qui :
- Analyse la qualité de votre description
- Ajoute automatiquement des modificateurs techniques
- Traduit en anglais pour optimiser la génération
- Suggère des améliorations
- Sauvegarde l'historique

### **Q: Comment utiliser le Créateur de Pièces Techniques ?**
**R:**
1. Ouvrir l'accordéon "🔧 Créateur de Pièces Techniques"
2. Remplir les dimensions (longueur, largeur, hauteur)
3. Sélectionner le type de vis si nécessaire
4. Choisir le matériau et la finition
5. Cliquer "🔧 Générer Prompt Technique"
6. Cliquer "📋 Copier dans Text Prompt"
7. Générer le modèle 3D

### **Q: Que signifie le score de qualité des prompts ?**
**R:** Le score (1-10) évalue :
- **Éclairage** : Présence de modificateurs d'éclairage
- **Style** : Indicateurs de rendu professionnel
- **Qualité** : Modificateurs de résolution/détail
- **Composition** : Éléments de cadrage
- **Texture** : Détails de surface

---

## 🔧 Problèmes Techniques

### **Q: J'ai l'erreur "CUDA version mismatch", que faire ?**
**R:**
1. Vérifier la version CUDA installée : `nvidia-smi`
2. Désinstaller CUDA 13.0 si présent
3. Installer CUDA Toolkit 12.9.1
4. Installer Visual Studio Build Tools 2022
5. Redémarrer l'ordinateur
6. Relancer OneClick3D

### **Q: L'application affiche "CUDA out of memory", comment résoudre ?**
**R:**
1. Activer le mode `--low_vram_mode`
2. Réduire l'octree resolution à 128
3. Fermer d'autres applications gourmandes
4. Redémarrer l'application
5. Si le problème persiste, réduire les steps à 30

### **Q: Le modèle 3D ne s'affiche pas dans l'interface, pourquoi ?**
**R:**
1. Vérifier que l'export GLB s'est bien effectué
2. Actualiser la page web (F5)
3. Vérifier les permissions de fichier
4. Essayer de télécharger le fichier STL directement
5. Vérifier l'espace disque disponible

### **Q: L'installation échoue avec "Accès refusé", que faire ?**
**R:**
1. Fermer tous les processus Python : `taskkill /f /im python.exe`
2. Vider le cache pip : `pip cache purge`
3. Supprimer les installations corrompues manuellement
4. Relancer l'installation
5. Si nécessaire, exécuter en tant qu'administrateur

### **Q: L'application se ferme inopinément, comment diagnostiquer ?**
**R:**
1. Vérifier les logs dans la console
2. Vérifier l'espace disque disponible
3. Vérifier la mémoire RAM disponible
4. Tester avec le mode `--low_vram_mode`
5. Vérifier la température du GPU

### **Q: Les textures ne s'appliquent pas correctement, pourquoi ?**
**R:**
1. Vérifier que l'image source a un bon contraste
2. Essayer avec une image de meilleure qualité
3. Augmenter les steps à 75
4. Vérifier que le modèle de base est de bonne qualité
5. Essayer avec une image différente

---

## ⚡ Optimisation et Performances

### **Q: Comment accélérer la génération ?**
**R:**
1. **Réduire les steps** : 30 au lieu de 50
2. **Réduire l'octree resolution** : 128 au lieu de 256
3. **Utiliser un GPU plus puissant**
4. **Fermer d'autres applications**
5. **Utiliser le mode Low VRAM si nécessaire**

### **Q: Quels paramètres pour la meilleure qualité ?**
**R:**
- **Steps** : 75-100
- **Guidance Scale** : 8.0
- **Octree Resolution** : 512
- **Seed** : Fixe pour reproductibilité
- **Image source** : Haute résolution, bon contraste

### **Q: Comment optimiser l'utilisation mémoire ?**
**R:**
1. Activer le mode `--low_vram_mode`
2. Réduire l'octree resolution
3. Fermer d'autres applications
4. Redémarrer l'application régulièrement
5. Utiliser un GPU avec plus de VRAM

### **Q: Pourquoi la génération est-elle plus lente qu'avant ?**
**R:**
1. Vérifier la température du GPU (throttling)
2. Vérifier l'espace disque disponible
3. Vérifier la fragmentation du disque
4. Redémarrer l'ordinateur
5. Vérifier les mises à jour Windows

---

## 📦 Export et Formats

### **Q: Quel format choisir pour l'impression 3D ?**
**R:** **STL** est le format recommandé pour l'impression 3D :
- Standard universel
- Compatible avec tous les slicers
- Léger et optimisé
- Pas de couleurs (économie de filament)

### **Q: Quel format pour la visualisation web ?**
**R:** **GLB** est idéal pour le web :
- Textures incluses
- Interactif
- Compatible navigateurs modernes
- Optimisé pour le streaming

### **Q: Quel format pour les logiciels 3D professionnels ?**
**R:** **OBJ** est le plus compatible :
- Standard industriel
- Modifiable dans Blender, Maya, etc.
- Fichiers séparés (mesh + textures)
- Support des matériaux

### **Q: Pourquoi l'export prend-il du temps ?**
**R:** L'export dépend de :
- **Complexité du modèle** : Plus de faces = plus de temps
- **Résolution** : Plus haute résolution = plus de temps
- **Format** : GLB avec textures = plus de temps
- **Performance du disque** : SSD plus rapide que HDD

### **Q: Comment réduire la taille des fichiers exportés ?**
**R:**
1. **Réduire l'octree resolution** : 128 au lieu de 512
2. **Utiliser le format STL** : Plus léger que GLB
3. **Réduire les faces** : Post-traitement dans un slicer
4. **Compresser les textures** : Si format GLB

---

## 🎯 Conseils d'Utilisation

### **Q: Comment écrire de bons prompts ?**
**R:**
1. **Soyez spécifique** : "voiture rouge sportive" vs "voiture"
2. **Ajoutez des détails** : matériau, éclairage, style
3. **Utilisez l'amélioration** automatique des prompts
4. **Testez différents seeds** pour varier les résultats
5. **Évitez les contradictions** dans la description

### **Q: Comment optimiser mes images ?**
**R:**
1. **Fond uniforme** : blanc ou transparent
2. **Éclairage égal** : éviter les ombres dures
3. **Résolution optimale** : 512x512 à 1024x1024
4. **Objet centré** : composition équilibrée
5. **Contraste élevé** : détails bien visibles

### **Q: Comment gérer mes créations ?**
**R:**
1. **Utiliser la galerie** : Sauvegarde automatique
2. **Nommer clairement** : Descriptions précises
3. **Sauvegarder les paramètres** : Pour reproduire
4. **Organiser les exports** : Dossiers par projet
5. **Documenter les résultats** : Notes sur les paramètres efficaces

---

## 🆘 Support et Communauté

### **Q: Où trouver de l'aide ?**
**R:**
1. **Documentation** : Guides inclus dans l'application
2. **FAQ** : Ce document
3. **Logs d'erreur** : Console de l'application
4. **Communauté** : Forums et discussions
5. **Issues** : Signaler les bugs

### **Q: Comment signaler un bug ?**
**R:**
1. **Reproduire le problème** : Étapes précises
2. **Collecter les logs** : Messages d'erreur
3. **Décrire l'environnement** : OS, GPU, RAM
4. **Fournir les fichiers** : Images, prompts utilisés
5. **Créer un issue** : Description détaillée

### **Q: Comment proposer une nouvelle fonctionnalité ?**
**R:**
1. **Décrire la fonctionnalité** : Objectif et usage
2. **Expliquer l'intérêt** : Pourquoi c'est utile
3. **Proposer l'implémentation** : Comment l'intégrer
4. **Créer une feature request** : Description complète
5. **Participer à la discussion** : Échanger avec la communauté

### **Q: L'application sera-t-elle mise à jour ?**
**R:** Oui, OneClick3D est un projet actif :
- **Corrections de bugs** : Régulières
- **Nouvelles fonctionnalités** : Selon les demandes
- **Optimisations** : Amélioration des performances
- **Compatibilité** : Support des nouveaux GPU
- **Documentation** : Mise à jour continue

### **Q: Puis-je contribuer au projet ?**
**R:** Oui, plusieurs façons de contribuer :
- **Code** : Pull requests bienvenus
- **Documentation** : Amélioration des guides
- **Tests** : Signalement de bugs
- **Idées** : Nouvelles fonctionnalités
- **Partage** : Créations et exemples

---

## 📞 Contact et Ressources

### **Ressources Utiles**
- **Guide d'Utilisation** : `GUIDE_UTILISATION.md`
- **Manuel Rapide** : `MANUEL_RAPIDE.md`
- **Guide Technique** : `GUIDE_TECHNIQUE.md`
- **Exemples Pratiques** : `EXEMPLES_PRATIQUES.md`

### **Support Technique**
- **Logs** : Console de l'application
- **Diagnostic** : `nvidia-smi`, `tasklist`
- **Réparation** : Scripts de nettoyage inclus
- **Communauté** : Forums et discussions

---

**❓ Cette FAQ couvre les questions les plus fréquentes. Pour plus d'aide, consultez les guides détaillés ou contactez la communauté !**
