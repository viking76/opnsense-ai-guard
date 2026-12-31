# Plan d’implémentation : OPNsense AI Guard V1

**Branche**: `vibe/socle-base-51756e` | **Date**: 2026-12-30 | **Spec**: [SPEC.md](../../docs/SPEC.md)

Méthodologie : Spec Kit, phase Plan. Les artefacts de recherche, de design et de tâches seront produits ensuite.

## Summary

Concevoir une ISO OPNsense/FreeBSD x86_64 combinant pare-feu, Suricata IDS/IPS et IA locale légère. Le plan privilégie une base OPNsense existante, un master de build unique de préférence en Rust et une IA locale sans action bloquante automatique.

## Technical Context

**Language/Version**: Rust pour le master de build et les nouveaux utilitaires, version à figer ; OPNsense/FreeBSD, version à figer.

**Primary Dependencies**: OPNsense, Suricata, Rust et algorithms d’IA locale légère.

**Storage**: journaux Suricata et pare-feu stockés localement ; base de données ou format de stockage à confirmer pendant la recherche.

**Testing**: tests en VM/laboratoire puis sur appliance physique, avec vérifications de build reproductible.

**Target Platform**: OPNsense/FreeBSD x86_64, boot UEFI.

**Project Type**: ISO d’appliance firewall/IDS/IPS avec interface de build dédiée.

**Performance Goals**: IA locale légère compatible avec la configuration de référence ; seuils précis à définir pendant la recherche.

**Constraints**: IA 100 % locale, validation humaine, absence de blocage automatisé par l’IA, build reproductible et fonctionnement dégradé sécurisé.

**Scale/Scope**: V1 pour une appliance unique, avec 2 interfaces réseau minimum dans la configuration de référence.

## Constitution Check

Aucune constitution Spec Kit n’est encore formalisée. Les gates suivants sont issus de la spec et doivent être validés avant la Phase 0 :

- IA locale sans envoi de données vers un service externe ;
- aucune action bloquante automatique par l’IA ;
- règles IPS validées par un administrateur ;
- build reproductible avec versions figées ;
- Rust privilégié pour les nouveaux scripts de build ;
- fonctionnement du pare-feu préservé si l’IA est indisponible.

## Project Structure

### Documentation (cette fonctionnalité)

```text
specs/001-opnsense-ai-guard/
├── plan.md              # Plan Spec Kit, document actuel
├── research.md          # Phase 0, document produit
├── data-model.md        # Phase 1 si nécessaire
├── quickstart.md        # Phase 1
├── contracts/           # Phase 1 si nécessaire
└── tasks.md             # Phase 2, produit par /speckit-tasks
```

### Source Code (repository root, proposition)

```text
build/
├── src/                 # Master de build en Rust
└── scripts/             # Scripts de build encapsulés
tests/
├── build/
├── ids/
├── ai/
└── iso/
```

**Structure Decision**: proposer un master de build Rust unique et des tests séparés par domaine. L’emplacement exact de l’intégration OPNsense/Suricata sera confirmé pendant la Phase 0.

## Phases

### Phase 0 — Research

- Confirmer la version d’OPNsense et le système de la machine de build.
- Choisir entre plugin Suricata compatible et port personnalisé.
- Définir les algorithmes d’IA locale légère et leur empreinte mémoire.
- Confirmer le matériel de référence et la stratégie de mise à jour.
- Produire `research.md`.

### Phase 1 — Design

- Définir l’architecture globale et le modèle des alertes, anomalies et incidents.
- Définir les contracts d’intégration avec OPNsense.
- Définir le manifeste de build et la stratégie de tests.
- Produire `data-model.md`, `quickstart.md` et `contracts/` si nécessaires.

### Phase 2 — Tasks

- Générer `tasks.md` avec `/speckit-tasks`.
- Utiliser ensuite `speckit-analyzer` pour le scoring, le graphe de dépendances et l’évaluation des tâches délégables.

### Phase 3 — Implementation

- Commencer uniquement après validation du plan et des tâches.
- Aucun code n’est implémenté dans cette PR.

## Complexity Tracking

Aucune violation de constitution n’est identifiée à ce stade, la constitution n’étant pas encore formalisée.
