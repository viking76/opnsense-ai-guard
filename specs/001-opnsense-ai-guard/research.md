# Research — OPNsense AI Guard V1

**Date**: 2026-12-31

**Phase**: 0

**Spec**: [SPEC.md](../../docs/SPEC.md)

## Summary

La base retenue est OPNsense 26.7.11 avec FreeBSD 15.1 RELEASE-p8. Le build officiel utilise FreeBSD 15.1 RELEASE amd64 avec `chroot`. Suricata est intégré nativement à OPNsense et ne nécessite ni plugin ni port personnalisé. L’IA V1 reste légère, locale et sans LLM.

## 1. Versions et reproductibilité

Les tags 27.1.a et 27.1.b sont des préversions ALPHA/BETA ; la base stable retenue est 26.7.11.

| Repository | Tag | Commit |
|---|---|---|
| `opnsense/core` | 26.7.11 | `92892df20aa292957c5609b75c0d7c2bfd29ada6` |
| `opnsense/src` | 26.7.11 | `650e2eeef1259d7f464e71df1cf5bbf10e31f71a` |
| `opnsense/ports` | 26.7.11 | `81b93c1a319a322ac1db3d314ad15bd5f0633f52` |
| `opnsense/tools` | 26.7.11 | `2fee0462869fbee0bf9159f4e4119e21cb2ddf2d` |
| `opnsense/plugins` | 26.7.11 | `79dbe8caaa0445850861a360923566638a10ec7f` |

Le tag `opnsense/src` 26.7.11 indique FreeBSD `15.1` avec `RELEASE-p8`.

## 2. Machine de build

La documentation du tag `opnsense/tools` 26.7.11 demande :

- FreeBSD 15.1 RELEASE amd64 ;
- au moins 50 Go de disque ;
- au moins 16 Go de RAM ;
- les tâches de build avec les droits root.

La machine de build est donc distincte de l’appliance cible. Le build utilisera les dépôts OPNsense figés aux commits ci-dessus et un horodatage fixe pour la reproductibilité.

## 3. Intégration Suricata

Suricata est déjà intégré nativement dans le cœur OPNsense 26.7.11 :

- modèle IDS avec modes `pcap` pour l’IDS et `netmap`/`divert` pour l’IPS ;
- scripts et API locaux pour les alertes, notamment `query_alerts` et `get_alert_logs` ;
- port Suricata 8.0.8 dans `opnsense/ports` 26.7.11.

**Décision**: utiliser l’intégration native OPNsense IDS/Suricata. Aucun plugin Suricata ou port personnalisé n’est nécessaire pour la V1.

## 4. IA locale légère

### Entrées

- alertes Suricata EVE JSON via les fichiers locaux et les API OPNsense IDS ;
- journaux du pare-feu via syslog ;
- aucune donnée externe.

### Algorithmes V1

- corrélation des alertes par adresses, signature et fenêtre temporelle ;
- détection d’anomalies par EWMA/z-score sur les taux de connexions et d’alertes ;
- règles simples de ports ou destinations rares ;
- résumés extractifs et recommandations de triage.

Aucun LLM et aucun entraînement de modèle ne sont requis.

### Mémoire

État borné avec TTL et limite du nombre d’entités suivies. Cible initiale : **256 Mo de RAM maximum pour le module IA**, à mesurer sur l’appliance de référence.

Le langage du service IA sera confirmé en Phase 1 selon l’intégration OPNsense et cette contrainte mémoire.

## 5. Matériel et mises à jour

- Appliance de référence : x86_64 UEFI, 2 interfaces réseau, 8 Go de RAM, 64 Go de SSD.
- V1 des mises à jour : mises à jour OPNsense standard pour la base et reconstruction de l’ISO personnalisée pour les composants spécifiques.
- Aucun serveur de mise à jour personnalisé dans la V1.

## 6. Points pour la Phase 1

- cible exacte d’image OPNsense et options UEFI ;
- langage et architecture du service IA ;
- modèle des alertes, anomalies et incidents ;
- contrats d’intégration avec l’API OPNsense IDS ;
- version Rust du master de build.

## Sources

- [OPNsense core 26.7.11](https://github.com/opnsense/core/tree/26.7.11)
- [OPNsense tools — build](https://github.com/opnsense/tools/blob/26.7.11/README.md)
- [OPNsense development workflow](https://docs.opnsense.org/development/workflow.html)
- [OPNsense IDS API](https://docs.opnsense.org/development/api/core/ids.html)
- [Modèle OPNsense IDS 26.7.11](https://github.com/opnsense/core/blob/26.7.11/src/opnsense/mvc/app/models/OPNsense/Ids/IDS.xml)
- [Port Suricata 26.7.11](https://github.com/opnsense/ports/blob/26.7.11/security/suricata/Makefile)
