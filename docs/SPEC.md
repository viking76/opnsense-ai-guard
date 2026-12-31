# Spécification — OPNsense AI Guard V1

**Statut :** socle documentaire initial, à valider.

## 1. Objectif

Fournir une image ISO installable dérivée d’OPNsense pour appliance physique x86_64, combinant pare-feu, IDS/IPS Suricata et assistant IA local léger.

## 2. Périmètre

### Inclus dans la V1

- ISO OPNsense personnalisée et installable ;
- fonctions pare-feu OPNsense : routage, NAT, VLAN et règles ;
- Suricata en modes IDS et IPS ;
- module d’IA locale intégré à l’administration OPNsense ;
- journalisation et consultation des alertes et analyses ;
- documentation d’installation, de configuration et de build.

### Exclu de la V1

- haute disponibilité en cluster ;
- IA cloud ou envoi de données vers un service externe ;
- réponse ou blocage automatisé par l’IA ;
- entraînement de modèles personnalisés ;
- fonctions VPN ou captive portal avancées.

## 3. Cible matérielle et usage

- Architecture : x86_64, boot UEFI.
- Configuration de référence : 2 interfaces réseau minimum, 8 Go de RAM et 64 Go de stockage SSD.
- Administration principale : interface web OPNsense.
- Validation fonctionnelle en laboratoire ou VM, puis test sur appliance physique.

## 4. Exigences fonctionnelles

| ID | Exigence |
|---|---|
| F-01 | L’ISO doit démarrer, s’installer et configurer une appliance fonctionnelle. |
| F-02 | Le pare-feu OPNsense doit permettre routage, NAT, VLAN et filtrage par règles. |
| F-03 | Suricata doit pouvoir détecter les menaces selon des signatures configurées. |
| F-04 | Le mode IPS doit pouvoir bloquer selon des règles de signatures validées par un administrateur. |
| F-05 | Les alertes Suricata et les journaux du pare-feu doivent être centralisés et consultables. |
| F-06 | L’IA doit fonctionner localement, sans dépendre d’un service cloud. |
| F-07 | L’IA doit produire des scores d’anomalie, des corrélations et des résumés d’alertes. |
| F-08 | Les analyses IA doivent être accessibles depuis l’interface OPNsense. |
| F-09 | L’IA doit pouvoir être désactivée sans empêcher le fonctionnement du pare-feu et de Suricata. |
| F-10 | La sauvegarde et la restauration de la configuration doivent être documentées. |

## 5. Spécification de l’IA locale

### Entrées

- alertes Suricata ;
- journaux du pare-feu ;
- métadonnées de connexions et flux réseau disponibles.

### Traitements V1

- détection d’anomalies statistiques ;
- corrélation des alertes par hôte, temps et signature ;
- regroupement des alertes en incidents ;
- résumés extractifs et recommandations de triage.

Un LLM lourd n’est pas obligatoire dans la V1.

### Sorties

- score d’anomalie ;
- explication lisible du résultat ;
- incidents corrélés ;
- résumé opérationnel ;
- recommandation d’investigation.

### Restrictions

- aucune donnée réseau envoyée à un service IA externe ;
- aucune action bloquante décidée par l’IA ;
- toute recommandation reste soumise à validation humaine.

## 6. Exigences de sécurité

- configuration pare-feu restrictive par défaut ;
- authentification administrative via OPNsense ;
- aucun secret intégré à l’ISO ;
- journalisation des actions administratives ;
- règles IPS validées par l’administrateur ;
- fonctionnement dégradé sécurisé si le module IA est indisponible.

## 7. Exigences non fonctionnelles

- build reproductible avec versions figées ;
- documentation claire et tests reproductibles ;
- consommation des ressources mesurée et documentée ;
- compatibilité avec le mécanisme de mise à jour choisi ;
- aucun impact bloquant sur le pare-feu en cas d’échec du module IA.

## 8. Critères d’acceptation

La V1 sera considérée comme validée si :

1. l’ISO s’installe et démarre sur la cible x86_64 ;
2. les tests routage, NAT, VLAN et filtrage passent ;
3. Suricata détecte des menaces de test et bloque selon des règles IPS validées ;
4. l’IA produit des analyses sans connexion à un service externe ;
5. les alertes et analyses sont visibles dans OPNsense ;
6. aucune action bloquante n’est déclenchée automatiquement par l’IA ;
7. l’installation et le build sont documentés.

## 9. Scripts de build

Le build de l’ISO est organisé selon les contraintes détaillées dans [BUILD.md](BUILD.md). Ce périmètre concerne uniquement les scripts de construction de l’ISO, pas le fonctionnement du système une fois installé.

## 10. Décisions à confirmer avant implémentation

- version stable d’OPNsense à figer pour le build ;
- intégration Suricata via plugin compatible ou port personnalisé ;
- algorithmes IA précis et empreinte mémoire ;
- matériel de référence définitif ;
- système de la machine de build ;
- stratégie de mise à jour de l’ISO personnalisée.
