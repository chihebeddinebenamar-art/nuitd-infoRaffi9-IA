# Guide d'utilisation - Rafiq-AI

## Comment ajouter votre base de connaissances

Rafiq-AI permet aux entreprises d'ajouter facilement leur propre base de connaissances pour personnaliser les réponses du chatbot. Voici deux méthodes simples :

### Méthode 1 : Upload via l'interface web (Recommandé)

1. **Accédez à l'interface web** de Rafiq-AI (généralement à l'adresse `http://localhost:8005`)

2. **Uploadez votre fichier** :
   - Utilisez le formulaire d'upload disponible sur l'interface
   - Sélectionnez votre fichier PDF ou texte
   - Le fichier sera automatiquement sauvegardé dans `app/data/knowledge/`

3. **Posez votre question** :
   - Le système utilisera automatiquement le contenu de votre fichier uploadé pour répondre à vos questions
   - Le fichier reste disponible pour les conversations suivantes

**Formats supportés** : PDF, fichiers texte (.txt)

---

### Méthode 2 : Configuration manuelle (Pour les administrateurs)

1. **Placez votre fichier PDF** dans le dossier `app/data/nuite/` (ou créez un nouveau dossier selon vos besoins)

2. **Configurez le chemin dans le fichier `.env`** :
   ```env
   URL_DATA=./app/data/nuite/votre_fichier.pdf
   ```

3. **Redémarrez l'application** pour que les changements prennent effet

---

### Structure des dossiers

```
app/
├── data/
│   ├── knowledge/          # Fichiers uploadés via l'interface (générés automatiquement)
│   └── nuite/              # Fichiers de base de connaissances par défaut
│       └── database.pdf
```

---

### Notes importantes

- **Format recommandé** : PDF avec texte extractible (évitez les PDF scannés sans OCR)
- **Taille des fichiers** : Les fichiers volumineux peuvent prendre plus de temps à traiter
- **Sécurité** : Les fichiers uploadés sont stockés localement dans `app/data/knowledge/`
- **Multi-fichiers** : Vous pouvez uploader plusieurs fichiers, chacun sera utilisé dans la conversation où il a été uploadé

---

### Exemple d'utilisation

1. Une entreprise veut ajouter son manuel d'utilisation produit
2. Elle uploade le fichier `manuel_produit.pdf` via l'interface
3. Elle pose la question : "Quelles sont les fonctionnalités principales du produit ?"
4. Rafiq-AI répond en se basant uniquement sur le contenu du manuel uploadé

---

### Support

Pour toute question ou problème, consultez les logs dans le fichier `log.log` ou contactez l'équipe de développement.

"# nuitd-infoRaffi9-IA"  
"# nuitd-infoRaffi9-IA" 
