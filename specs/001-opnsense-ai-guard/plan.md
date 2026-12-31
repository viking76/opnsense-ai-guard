# Plan d’implémentation : OPNsense AI Guard V1

**Branche**: `vibe/socle-base-51756e` | **Date**: 2026-12-31 | **Spec**: [SPEC.md](../../docs/SPEC.md)

Méthodologie : Spec Kit, phase Plan. Les artefacts de recherche, de design et de tâches seront produits ensuite.

## Summary

Concevoir une ISO OPNsense/FreeBSD x86_64 combinant pare-feu, Suricata IDS/IPS et IA locale légère. Le plan privilégie une base OPNsense existante, un master de build unique de préférence en Rust et une IA locale sans action bloquante automatique.

## Technical Context

**Language/Version**: Rust 1.98.1 pour le master de build ; Python 3.13 pour le service IA ; OPNsense 26.7.11 avec FreeBSD 15.1 RELEASE-p8.

**Primary Dependencies**: OPNsense, Suricata 8.0.8, Rust, Python 3.13 et SQLite.

**Storage**: SQLite local `/var/db/opnsense-ai-guard.sqlite` pour les données dérivées ; journaux bruts conservés localement.

**Testing**: tests en VM/laboratoire puis sur appliance physique, avec vérifications de build reproductible.

**Target Platform**: OPNsense/FreeBSD x86_64, boot UEFI.

**Project Type**: ISO d’appliance firewall/IDS/IPS avec interface de build dédiée.

**Performance Goals**: IA locale légère avec une cible de 256 Mo de RAM maximum pour le module IA.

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
├── plan.md              # Plan Spec Kit
├── research.md          # Phase 0, document produit
├── architecture.md      # Phase 1, architecture globale
├── data-model.md        # Phase 1, document produit
├── quickstart.md        # Phase 1, document produit
├── contracts/           # Phase 1, contrats OPNsense/IA/build
└── tasks.md             # Tasks Spec Kit
```

### Source Code (repository root, proposition)

```text
build/
├── src/                 # Master de build en Rust
├── tests/               # Tests d’intégration Rust
└── scripts/             # Scripts de build encapsulés
ai/                      # Service IA local en Python 3.13
plugins/os-ai-guard/     # Plugin OPNsense UI et API
tests/                   # Suites de tests par domaine
├── build/
├── ids/
├── ai/
└── iso/
```

**Structure Decision**: master de build Rust unique, service IA Python 3.13 et plugin `os-ai-guard`. L’intégration Suricata native est confirmée dans `research.md`.

## Phases

### Phase 0 — Research (terminée)

- Confirmer la version d’OPNsense et le système de la machine de build.
- Choisir entre plugin Suricata compatible et port personnalisé.
- Définir les algorithmes d’IA locale légère et leur empreinte mémoire.
- Confirmer le matériel de référence et la stratégie de mise à jour.
- Produire `research.md`.

### Phase 1 — Design (terminée)

- Architecture globale produite dans `architecture.md`.
- Modèle des alertes, anomalies, incidents et validations produit dans `data-model.md`.
- Contrats OPNsense IDS, module IA et manifeste de build produits dans `contracts/`.
- Quickstart de design produit dans `quickstart.md`.

### Phase 2 — Tasks

- `tasks.md` est créé à partir de la spec et du plan.
- `speckit-analyzer` a été exécuté ; les résultats sont disponibles dans `analysis/`.

### Phase 3 — Implementation (logiciel terminé, validation appliance bloquée)

- Foundation T006 à T012 terminée.
- User Stories 1 à 3 implémentées (T013 à T033 et T035), avec tests d’appliance prêts.
- Le benchmark de ressources et le runner d’acceptation sont implémentés ; seuls T034 et T036 restent bloqués par l’exécution sur un hôte FreeBSD/OPNsense.

## Complexity Tracking

Aucune violation de constitution n’est identifiée à ce stade, la constitution n’étant pas encore formalisée.
