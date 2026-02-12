# SpeechToText API

API de transcription audio vers texte utilisant Faster Whisper avec support du contexte métier.

---

## 📚 Documentation

- **[Guide d'Installation](INSTALLATION.md)** - Instructions détaillées pour le déploiement
- **[Exemples d'Utilisation](EXAMPLES.md)** - Cas d'usage pratiques et code d'exemple
- **[README](README.md)** - Vue d'ensemble et documentation API

---

## 📋 Description

Cette API REST permet de convertir des fichiers audio (formats `.wav` ou `.mp3`) en texte grâce au modèle Faster Whisper (medium ou large). Elle offre la possibilité de personnaliser la transcription via un prompt d'initialisation contenant le contexte métier, les acronymes et la terminologie spécifique.

## ✨ Fonctionnalités

- 🎤 **Transcription audio** : Conversion de fichiers `.wav` et `.mp3` en texte
- 📝 **Prompt personnalisé** : Contexte métier, acronymes et termes spécifiques pour améliorer la précision
- 🔒 **Authentification par token** : Sécurisation des endpoints via token d'authentification
- 📊 **Suivi en temps réel** : Indication de l'évolution de la transcription au client
- 🗑️ **Nettoyage automatique** : Suppression sécurisée des fichiers audio après traitement
- 🚀 **Modèle performant** : Utilisation de Faster Whisper (medium/large) pour une transcription de qualité

## 🔧 Configuration

### Prérequis

- Docker
- AlmaLinux 9
- Port 3020 disponible

### Variables d'environnement

L'API utilise un fichier de configuration pour stocker les paramètres sensibles :

```
API_TOKEN=votre_token_secret
PORT=3020
MODEL_SIZE=medium  # ou large
AUDIO_TEMP_DIR=/tmp/audio
```

## 🚀 Installation & Déploiement

### Démarrage Rapide

```bash
# 1. Configuration
cp .env.example .env
# Éditer .env et définir votre API_TOKEN

# 2. Lancer avec Docker (recommandé)
chmod +x start.sh
./start.sh docker

# OU avec Docker Compose directement
docker-compose up --build

# OU en développement local
./start.sh local
```

### Vérification

```bash
curl http://localhost:3020/health
```

**Pour plus de détails, consultez le [Guide d'Installation](INSTALLATION.md)**

## 🔐 Authentification

Toutes les requêtes API nécessitent un token d'authentification dans le header :

```
Authorization: Bearer YOUR_TOKEN
```

Le token est configuré dans le fichier de configuration de l'API.

## 📡 Endpoints API

### 1. Health Check

```http
GET /health
```

**Réponse :**
```json
{
  "status": "healthy",
  "model": "medium",
  "version": "1.0.0"
}
```

### 2. Transcription Audio

```http
POST /transcribe
Content-Type: multipart/form-data
Authorization: Bearer YOUR_TOKEN
```

**Paramètres :**

| Paramètre | Type | Requis | Description |
|-----------|------|--------|-------------|
| `audio_file` | File | Oui | Fichier audio (.wav ou .mp3) |
| `prompt` | String | Non | Prompt d'initialisation avec contexte métier |
| `context` | String | Non | Contexte métier spécifique |
| `acronyms` | Array | Non | Liste des acronymes et termes spécifiques |
| `language` | String | Non | Code langue (ex: 'fr', 'en') - auto-détection par défaut |

**Exemple de requête :**

```bash
curl -X POST http://localhost:3020/transcribe \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "audio_file=@meeting.wav" \
  -F "prompt=Transcription d'une réunion médicale" \
  -F "context=Secteur de la santé, discussion sur les pathologies cardiaques" \
  -F "acronyms=[\"ECG\", \"IRM\", \"AVC\", \"OMS\"]"
```

**Réponse (200 OK) :**

```json
{
  "status": "success",
  "transcription": "Texte complet de la transcription...",
  "language": "fr",
  "duration": 125.4,
  "processing_time": 12.8,
  "model": "medium",
  "confidence": 0.92
}
```

### 3. Transcription avec streaming (progression)

```http
POST /transcribe/stream
Content-Type: multipart/form-data
Authorization: Bearer YOUR_TOKEN
```

**Description :** Version avec Server-Sent Events (SSE) pour suivre la progression en temps réel.

**Réponse (Stream) :**

```
event: progress
data: {"status": "processing", "progress": 25}

event: progress
data: {"status": "processing", "progress": 50}

event: progress
data: {"status": "processing", "progress": 75}

event: complete
data: {"status": "success", "transcription": "Texte complet..."}
```

## 📝 Format des Acronymes

Pour optimiser la transcription des termes spécifiques, fournissez-les au format JSON :

```json
{
  "acronyms": ["IA", "API", "ML", "GPU"],
  "terms": {
    "kubernetes": "Kubernetes",
    "devops": "DevOps",
    "cicd": "CI/CD"
  } - Exemple Basique

```python
import requests

url = "http://localhost:3020/transcribe"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

files = {
    "audio_file": open("recording.wav", "rb"),
}

data = {
    "prompt": "Transcription technique d'une présentation",
    "context": "Présentation sur l'architecture microservices",
    "acronyms": '["API", "REST", "GraphQL", "gRPC"]'
}

response = requests.post(url, headers=headers, files=files, data=data)
result = response.json()

print(f"Transcription: {result['transcription']}")
```

### Test Rapide

```bash
# Utiliser le client de test
python3 test_api.py \
  --token YOUR_TOKEN \
  --file sample.wav \
  --prompt "Medical transcription" \
  --acronyms "ECG,MRI,CT"
```

**Pour plus d'exemples (médical, juridique, batch processing, etc.), consultez [EXAMPLES.md](EXAMPLES.md)**en(response => {
  console.log('Transcription:', response.data.transcription);
})
.catch(error => {
  console.error('Erreur:', error.response.data);
});
```

## 📊 Codes d'erreur

| Code | Description |
|------|-------------|
| 200 | Succès |
| 400 | Requête invalide (fichier manquant, format non supporté) |
| 401 | Token d'authentification invalide ou manquant |
| 413 | Fichier trop volumineux |
| 415 | Format de fichier non supporté |
| 500 | Erreur interne du serveur |
| 503 | Service temporairement indisponible |

## 🔒 Sécurité

- ✅ Authentification par token obligatoire
- ✅ Suppression automatique des fichiers audio après traitement
- ✅ Validation des formats de fichiers
- ✅ Limitation de la taille des fichiers uploadés
- ✅ Logs des accès et erreurs

## 🛠️ Technologies utilisées

- **Faster Whisper** : Modèle de transcription audio
- **Docker** : Conteneurisation
- **AlmaLinux 9** : Système d'exploitation
- **Python** : Langage principal (recommandé pour l'implémentation)

## 📄 Licence

[Indiquer la licence du projet]

## 👥 Contact & Support

Pour toute question ou problème, veuillez contacter l'équipe de développement.API** : Framework API moderne et performant
- **Faster Whisper** : Modèle de transcription audio optimisé
- **Docker** : Conteneurisation pour déploiement simple
- **AlmaLinux 9** : Système d'exploitation stable
- **Python 3.11+** : Langage principal
- **Uvicorn** : Serveur ASGI haute performance

## 📁 Structure du Projet

```
SpeachToText/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application FastAPI principale
│   ├── config.py            # Gestion de la configuration
│   ├── auth.py              # Authentification
│   ├── models.py            # Modèles Pydantic
│   └── transcription.py     # Service de transcription
├── config/
│   └── config.yaml.example  # Configuration exemple
├── tests/
│   ├── __init__.py
│   └── test_api.py          # Tests unitaires
├── Dockerfile               # Image Docker AlmaLinux 9
├── docker-compose.yml       # Orchestration Docker
├── requirements.txt         # Dépendances Python
├── .env.example            # Variables d'environnement
├── start.sh                # Script de démarrage
├── test_api.py             # Client de test
├── Makefile                # Commandes utilitaires
├── README.md               # Ce fichier
├── INSTALLATION.md         # Guide d'installation
└── EXAMPLES.md             # Exemples d'utilisation
```

## 🎯 Commandes Utiles

```bash
# Avec Makefile
make help              # Afficher l'aide
make setup             # Configuration initiale
make run               # Lancer localement
make run-docker        # Lancer avec Docker
make test              # Tester l'API
make clean             # Nettoyer les fichiers temporaires

# Avec scripts
./start.sh docker      # Lancer avec Docker
./start.sh local       # Lancer localement
python3 test_api.py    # Tester l'API
```

## 🧪 Tests

```bash
# Tests unitaires
pip install pytest pytest-cov
pytest tests/ -v

# Test avec le client
python3 test_api.py --token YOUR_TOKEN --file sample.wav
```

## 📄 Licence

[À définir - MIT, Apache 2.0, etc.]

## 👥 Contact & Support

Pour toute question ou problème :
- Consultez la [documentation](INSTALLATION.md)
- Vérifiez les [exemples](EXAMPLES.md)
- Ouvrez une issue sur le dépôt

## 🔄 Mises à Jour

### Version 1.0.0 (Initial Release)
- ✅ Transcription audio WAV/MP3
- ✅ Support Faster Whisper (medium/large)
- ✅ Authentification par token
- ✅ Prompt personnalisé avec contexte et acronymes
- ✅ Streaming avec progression temps réel
- ✅ Suppression automatique des fichiers
- ✅ Déploiement Docker sur AlmaLinux 9
- ✅ API REST complète avec FastAPI