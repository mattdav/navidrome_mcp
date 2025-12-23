# 🎵 Navidrome MCP Server (Python)

Serveur MCP en Python pour contrôler ton instance Navidrome depuis Claude Desktop.

## 🚀 Installation

### 1. Setup du projet

```bash
# Crée le dossier et entre dedans
mkdir navidrome-mcp-python
cd navidrome-mcp-python

# Place les fichiers :
# - server.py
# - navidrome_client.py
# - requirements.txt
# - .env
```

### 2. Environnement virtuel Python

**Windows (PowerShell)** :
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD)** :
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux/macOS** :
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 4. Configuration

Crée un fichier `.env` à la racine :

```
NAVIDROME_URL=http://192.168.x.x:4533
NAVIDROME_USER=ton_username
NAVIDROME_PASSWORD=ton_password
```

**Remplace** :
- `192.168.x.x` par l'IP de ton Raspberry Pi
- `ton_username` par ton nom d'utilisateur Navidrome
- `ton_password` par ton mot de passe Navidrome

### 5. Test local

```bash
python server.py
```

Si tu vois `🎵 Navidrome MCP Server démarré`, c'est bon ! 
Appuie sur `Ctrl+C` pour arrêter.

### 6. Configuration Claude Desktop

**Édite le fichier de config** :
- Windows : `%APPDATA%\Claude\claude_desktop_config.json`
- macOS : `~/Library/Application Support/Claude/claude_desktop_config.json`
- Linux : `~/.config/Claude/claude_desktop_config.json`

**Ajoute cette configuration** :

```json
{
  "mcpServers": {
    "navidrome": {
      "command": "C:\\Users\\TonNom\\navidrome-mcp-python\\venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\TonNom\\navidrome-mcp-python\\server.py"],
      "env": {
        "NAVIDROME_URL": "http://192.168.x.x:4533",
        "NAVIDROME_USER": "ton_username",
        "NAVIDROME_PASSWORD": "ton_password"
      }
    }
  }
}
```

**⚠️ Points importants Windows** :
- Utilise des **double backslashes** `\\` dans les chemins
- Le chemin vers `python.exe` doit pointer vers celui du **venv**
- Pour obtenir le chemin complet : dans le dossier projet, tape `cd` dans CMD

**Pour macOS/Linux**, utilise :
```json
{
  "mcpServers": {
    "navidrome": {
      "command": "/chemin/absolu/navidrome-mcp-python/venv/bin/python",
      "args": ["/chemin/absolu/navidrome-mcp-python/server.py"],
      "env": {
        "NAVIDROME_URL": "http://192.168.x.x:4533",
        "NAVIDROME_USER": "ton_username",
        "NAVIDROME_PASSWORD": "ton_password"
      }
    }
  }
}
```

### 7. Redémarre Claude Desktop

Ferme **complètement** Claude Desktop et relance-le.

Tu devrais voir l'icône 🔌 avec "navidrome" dans la barre d'outils.

## 🎸 Test rapide

Dans Claude Desktop, essaie :
```
Liste mes playlists Navidrome
```

Si ça fonctionne, tu es prêt ! 🎉

## 🔧 Dépannage

### "NAVIDROME_USER et NAVIDROME_PASSWORD doivent être définis"
- Vérifie que le fichier `.env` existe et contient les bonnes valeurs
- Vérifie la section `env` dans `claude_desktop_config.json`

### "Module 'mcp' not found"
```bash
# Active le venv puis réinstalle
pip install -r requirements.txt
```

### "Erreur HTTP" ou "Connection refused"
- Vérifie que Navidrome tourne sur ton Raspberry Pi
- Teste l'URL dans ton navigateur : `http://192.168.x.x:4533`
- Vérifie que tu es sur le même réseau

### Le serveur n'apparaît pas dans Claude Desktop
- Vérifie les chemins absolus dans la config (utilise `cd` pour les obtenir)
- Sur Windows, vérifie les double backslashes `\\`
- Vérifie que le venv Python contient bien les packages

### Pour déboguer, lance Claude Desktop depuis le terminal
**Windows (PowerShell)** :
```powershell
& "C:\Users\TonNom\AppData\Local\Programs\claude\Claude.exe"
```

Les erreurs s'afficheront dans le terminal.

## 📦 Structure du projet

```
navidrome-mcp-python/
├── server.py              # Serveur MCP principal
├── navidrome_client.py    # Client API Navidrome
├── requirements.txt       # Dépendances Python
├── .env                   # Configuration (ne pas commiter !)
├── .env.example          # Exemple de configuration
└── venv/                 # Environnement virtuel Python
```

## 🎯 Prochaines étapes

Une fois que ça fonctionne :
1. ✅ Tu maîtrises les MCP en Python (ton langage préféré !)
2. ✅ Tu peux créer ton MCP Lichess sur la même base
3. ✅ Tu peux ajouter des fonctionnalités (stats, scrobbling, etc.)
4. ✅ Tu peux dockeriser pour déployer sur ton Raspberry Pi

## 🐳 Bonus : Déploiement Docker (optionnel)

Une fois stable, tu pourras créer un `Dockerfile` :

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py navidrome_client.py ./

ENV NAVIDROME_URL=""
ENV NAVIDROME_USER=""
ENV NAVIDROME_PASSWORD=""

CMD ["python", "server.py"]
```

Et l'ajouter à ton Portainer sur le Raspberry Pi ! 🚀
