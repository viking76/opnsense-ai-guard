---
description: "Task list for OPNsense AI Guard V1"
---

# Tasks: OPNsense AI Guard V1

**Input**: [plan.md](./plan.md), [SPEC.md](../../docs/SPEC.md), [BUILD.md](../../docs/BUILD.md)

**Prerequisites**: `plan.md` ; `research.md`, `data-model.md` et `contracts/` sont à produire pendant les phases 0 et 1.

**Tests**: inclus car la spec définit des critères d’acceptation.

**Organization**: tâches groupées par user story pour permettre une implémentation et un test indépendants.

## Format

- **[P]**: tâche parallélisable, sur des fichiers différents et sans dépendance.
- **[USx]**: user story associée.
- Les chemins sont proposés dans `plan.md` et seront à confirmer pendant la Phase 0.

## Phase 0: Research — Prérequis

### T001 Créer `specs/001-opnsense-ai-guard/research.md` et figer la version OPNsense/FreeBSD et le système de build.
**Phase**: 0 | **Module**: research | **Priority**: High | **Dependencies**: [] | **Estimate**: 0.5 days
**Status**: COMPLETED
### T002 [P] Comparer l’intégration Suricata via plugin compatible et via port personnalisé.
**Phase**: 0 | **Module**: research | **Priority**: Medium | **Dependencies**: [] | **Estimate**: 0.5 days
**Status**: COMPLETED
### T003 [P] Définir les algorithmes d’IA locale légère, les entrées et l’empreinte mémoire.
**Phase**: 0 | **Module**: ai | **Priority**: Medium | **Dependencies**: [] | **Estimate**: 0.5 days
**Status**: COMPLETED
### T004 [P] Confirmer le matériel de référence, les interfaces réseau et la stratégie de mise à jour.
**Phase**: 0 | **Module**: research | **Priority**: Medium | **Dependencies**: [] | **Estimate**: 0.5 days
**Status**: COMPLETED

## Phase 1: Design

### T005 Produire `architecture.md`, `data-model.md`, `quickstart.md` et `contracts/`, après T001 à T004.
**Phase**: 1 | **Module**: design | **Priority**: High | **Dependencies**: [T001, T002, T003, T004] | **Estimate**: 1 day
**Status**: COMPLETED

## Phase 2: Foundational — Master de build

**Purpose**: Mettre en place l’infrastructure de build unique avant les user stories.

- [ ] T006 Créer l’arborescence proposée `build/` et `tests/` selon `plan.md`.
  **Phase**: 2 | **Module**: build | **Priority**: High | **Dependencies**: [T005] | **Estimate**: 0.5 days
  **Status**: PENDING
- [ ] T007 Implémenter le master de build unique en Rust dans `build/src/` avec les commandes build, test, verify et clean.
  **Phase**: 2 | **Module**: build | **Priority**: High | **Dependencies**: [T006] | **Estimate**: 3 days
  **Status**: PENDING
- [ ] T008 Créer le manifeste de build avec versions, dépendances, options et cible x86_64.
  **Phase**: 2 | **Module**: build | **Priority**: High | **Dependencies**: [T006] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T009 Encapsuler les scripts OPNsense/FreeBSD existants dans `build/scripts/`.
  **Phase**: 2 | **Module**: build | **Priority**: Medium | **Dependencies**: [T006] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T010 Ajouter les journaux, codes d’erreur et l’arrêt propre en cas d’échec dans le master.
  **Phase**: 2 | **Module**: build | **Priority**: High | **Dependencies**: [T007, T008, T009] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T011 [P] Ajouter les tests de build reproductible dans `tests/build/`.
  **Phase**: 2 | **Module**: build | **Priority**: Medium | **Dependencies**: [T007, T008] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T012 [P] Mettre à jour `docs/BUILD.md` avec l’usage du master.
  **Phase**: 2 | **Module**: docs | **Priority**: Low | **Dependencies**: [T007] | **Estimate**: 0.5 days
  **Status**: PENDING

**Checkpoint**: la fondation de build est prête ; les user stories peuvent commencer.

## Phase 3: User Story 1 — Appliance firewall installable (P1)

**Goal**: Livrer une ISO OPNsense x86_64 installable avec les fonctions pare-feu de base.

**Independent Test**: booter et installer l’ISO, puis valider routage, NAT, VLAN et filtrage.

### Tests for User Story 1

- [ ] T013 [P] [US1] Ajouter les tests de boot et d’installation ISO dans `tests/iso/`.
  **Phase**: 3 | **Module**: iso | **Priority**: High | **Dependencies**: [T010, T011, T012] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T014 [P] [US1] Ajouter les tests routage, NAT, VLAN et filtrage dans `tests/iso/`.
  **Phase**: 3 | **Module**: iso | **Priority**: High | **Dependencies**: [T010, T011, T012] | **Estimate**: 1 day
  **Status**: PENDING

### Implementation for User Story 1

- [ ] T015 [US1] Implémenter l’assemblage de l’ISO OPNsense x86_64 UEFI dans le master de build.
  **Phase**: 3 | **Module**: iso | **Priority**: High | **Dependencies**: [T013, T014] | **Estimate**: 3 days
  **Status**: PENDING
- [ ] T016 [US1] Configurer routage, NAT, VLAN et règles pare-feu via l’intégration OPNsense confirmée.
  **Phase**: 3 | **Module**: firewall | **Priority**: High | **Dependencies**: [T015] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T017 [US1] Implémenter l’installation et la configuration initiale avec administration web OPNsense.
  **Phase**: 3 | **Module**: iso | **Priority**: High | **Dependencies**: [T016] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T018 [US1] Documenter la sauvegarde et la restauration dans `docs/`.
  **Phase**: 3 | **Module**: docs | **Priority**: Medium | **Dependencies**: [T017] | **Estimate**: 0.5 days
  **Status**: PENDING

**Checkpoint**: User Story 1 est fonctionnelle et testable indépendamment.

## Phase 4: User Story 2 — Suricata IDS/IPS (P1)

**Goal**: Ajouter la détection et la prévention d’intrusion avec validation administrative des règles.

**Independent Test**: détecter une menace de test en mode IDS et bloquer selon une règle IPS validée.

### Tests for User Story 2

- [ ] T019 [P] [US2] Ajouter les tests de détection Suricata dans `tests/ids/`.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T018] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T020 [P] [US2] Ajouter les tests de blocage IPS dans `tests/ids/`.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T018] | **Estimate**: 1 day
  **Status**: PENDING

### Implementation for User Story 2

- [ ] T021 [US2] Intégrer Suricata selon le choix documenté dans `research.md`.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T019, T020] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T022 [US2] Configurer le mode IDS et la gestion des signatures.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T021] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T023 [US2] Configurer le mode IPS avec règles de blocage validées par un administrateur.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T022] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T024 [US2] Centraliser les alertes Suricata et les journaux du pare-feu pour consultation.
  **Phase**: 4 | **Module**: ids | **Priority**: High | **Dependencies**: [T023] | **Estimate**: 1 day
  **Status**: PENDING

**Checkpoint**: User Stories 1 et 2 fonctionnent ensemble et restent testables indépendamment.

## Phase 5: User Story 3 — IA locale et assistant OPNsense (P2)

**Goal**: Ajouter la détection d’anomalies et l’aide à l’analyse des alertes, entièrement en local.

**Independent Test**: produire des analyses locales sans appel externe et sans blocage automatique.

### Tests for User Story 3

- [ ] T025 [P] [US3] Ajouter les tests d’absence d’appels externes dans `tests/ai/`.
  **Phase**: 5 | **Module**: ai | **Priority**: High | **Dependencies**: [T024] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T026 [P] [US3] Ajouter les tests d’absence de blocage automatique par l’IA dans `tests/ai/`.
  **Phase**: 5 | **Module**: ai | **Priority**: High | **Dependencies**: [T024] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T027 [P] [US3] Ajouter les tests des scores, corrélations et résumés dans `tests/ai/`.
  **Phase**: 5 | **Module**: ai | **Priority**: Medium | **Dependencies**: [T024] | **Estimate**: 1 day
  **Status**: PENDING

### Implementation for User Story 3

- [ ] T028 [US3] Implémenter la détection d’anomalies statistiques à partir des journaux locaux.
  **Phase**: 5 | **Module**: ai | **Priority**: High | **Dependencies**: [T025, T026, T027] | **Estimate**: 3 days
  **Status**: PENDING
- [ ] T029 [US3] Implémenter la corrélation des alertes et le regroupement en incidents.
  **Phase**: 5 | **Module**: ai | **Priority**: High | **Dependencies**: [T028] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T030 [US3] Implémenter les résumés extractifs et recommandations de triage.
  **Phase**: 5 | **Module**: ai | **Priority**: Medium | **Dependencies**: [T029] | **Estimate**: 2 days
  **Status**: PENDING
- [ ] T031 [US3] Intégrer les analyses IA dans l’interface d’administration OPNsense.
  **Phase**: 5 | **Module**: plugin | **Priority**: High | **Dependencies**: [T030] | **Estimate**: 3 days
  **Status**: PENDING
- [ ] T032 [US3] Implémenter la désactivation de l’IA et le fonctionnement dégradé sécurisé.
  **Phase**: 5 | **Module**: ai | **Priority**: High | **Dependencies**: [T031] | **Estimate**: 1 day
  **Status**: PENDING

**Checkpoint**: User Story 3 est fonctionnelle sans compromettre le pare-feu ou Suricata.

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T033 [P] Compléter la documentation installation, build et utilisation dans `docs/`.
  **Phase**: 6 | **Module**: docs | **Priority**: Low | **Dependencies**: [T032] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T034 Mesurer la consommation de ressources sur le matériel de référence.
  **Phase**: 6 | **Module**: ai | **Priority**: Medium | **Dependencies**: [T032] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T035 Réaliser la revue de sécurité : authentification, journalisation et absence de secrets dans l’ISO.
  **Phase**: 6 | **Module**: security | **Priority**: High | **Dependencies**: [T032] | **Estimate**: 1 day
  **Status**: PENDING
- [ ] T036 Exécuter tous les critères d’acceptation de `SPEC.md` et valider `quickstart.md`.
  **Phase**: 6 | **Module**: validation | **Priority**: High | **Dependencies**: [T033, T034, T035] | **Estimate**: 2 days
  **Status**: PENDING

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 0**: aucune dépendance ; elle lève les incertitudes techniques.
- **Phase 1**: dépend de la Phase 0 et produit les artefacts de design.
- **Phase 2**: dépend de la Phase 1 et bloque les user stories.
- **User Story 1**: dépend de la Phase 2.
- **User Story 2**: dépend de la Phase 2 ; la centralisation des journaux dépend de User Story 1.
- **User Story 3**: dépend de User Story 2 pour les alertes Suricata ; certains tests et algorithmes peuvent avancer en parallèle.
- **Phase 6**: dépend de toutes les user stories.

### Within Each User Story

- Les tests sont écrits en premier et doivent échouer avant l’implémentation.
- L’implémentation de base précède l’intégration.
- Chaque user story est validée à son checkpoint avant de passer à la suivante.

### Parallel Opportunities

- T002, T003 et T004 peuvent être parallélisées.
- T011 et T012 peuvent être parallélisées.
- Les tests parallélisables de chaque user story peuvent être exécutés en parallèle.
- Les user stories peuvent être parallélisées après leurs dépendances respectives.

## Implementation Strategy

### MVP First

1. Compléter les Phases 0, 1 et 2.
2. Implémenter et valider User Story 1.
3. Ajouter et valider User Story 2.
4. Ajouter et valider User Story 3 comme incrément.
5. Terminer avec la Phase 6.

### Parallel Team Strategy

Après la Phase 2, plusieurs développeurs peuvent travailler sur les user stories indépendantes, sous réserve des dépendances ci-dessus.

## Notes

- Les tâches parallélisables ne doivent pas toucher aux mêmes fichiers.
- Les chemins proposés seront confirmés dans `research.md`.
- Commiter après chaque tâche ou groupe logique de tâches.
- S’arrêter à chaque checkpoint pour valider indépendamment la user story.
- `speckit-analyzer` pourra ensuite être utilisé pour le scoring, les dépendances et les tâches délégables.
