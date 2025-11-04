# 🤖 Analyseur de Factures IA

Application web Django avec interface chatbot moderne qui utilise l'IA Gemini de Google pour extraire automatiquement les données des images de factures et générer des PDFs professionnels.

## ✨ Fonctionnalités

- **Interface chatbot moderne** pour upload d'images
- **Extraction IA** via Google Gemini 2.0 Flash
- **Génération PDF automatique** de factures professionnelles
- **Support multi-formats** : captures d'écran, photos, notes manuscrites

## 🚀 Installation Rapide

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Configurer l'API Gemini
```bash
# Copier le fichier d'exemple
cp .env.example .env

# Obtenir une clé API gratuite sur : https://aistudio.google.com/app/apikey
# Puis modifier .env avec votre clé :
GEMINI_API_KEY=votre_cle_api_ici
```

### 3. Initialiser la base de données
```bash
python manage.py migrate
```

### 4. Démarrer le serveur
```bash
python manage.py runserver
```

**🎉 C'est prêt !** Ouvrez http://127.0.0.1:8000

## 📱 Utilisation

1. **Téléchargez** une image de facture, reçu ou note
2. **Cliquez** sur "Analyser l'image"  
3. **Visualisez** les données extraites par l'IA
4. **Générez** et téléchargez votre PDF professionnel

## 🔧 Technologies

- **Backend** : Django 4.2.7 + Django REST Framework
- **IA** : Google Gemini 2.0 Flash
- **PDF** : ReportLab
- **Frontend** : Bootstrap 5 + JavaScript moderne

## 📁 Structure

```
bill_analyzer/
├── analyzer/           # Application principale
├── media/             # Images uploadées + PDFs générés  
├── requirements.txt   # Dépendances Python
└── manage.py         # Point d'entrée Django
```

## 🛠️ Dépannage

**Erreur API Gemini** → Vérifiez votre clé dans `.env`  
**Problème d'upload** → Formats supportés : JPEG, PNG, GIF  
**Erreur PDF** → Redémarrez le serveur

## 📄 API REST

- `POST /api/extract/` - Extraire données d'une image
- `POST /api/generate-pdf/<id>/` - Générer PDF  
- `GET /api/download-pdf/<id>/` - Télécharger PDF

---

**💡 Projet éducatif** utilisant l'IA pour automatiser le traitement de documents