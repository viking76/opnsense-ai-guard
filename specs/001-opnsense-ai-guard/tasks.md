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

- [x] T001 Créer `specs/001-opnsense-ai-guard/research.md` et figer la version OPNsense/FreeBSD et le système de build.
- [x] T002 [P] Comparer l’intégration Suricata via plugin compatible et via port personnalisé.
- [x] T003 [P] Définir les algorithmes d’IA locale légère, les entrées et l’empreinte mémoire.
- [x] T004 [P] Confirmer le matériel de référence, les interfaces réseau et la stratégie de mise à jour.

## Phase 1: Design

- [x] T005 Produire `architecture.md`, `data-model.md`, `quickstart.md` et `contracts/`, après T001 à T004.

## Phase 2: Foundational — Master de build

**Purpose**: Mettre en place l’infrastructure de build unique avant les user stories.

- [ ] T006 Créer l’arborescence proposée `build/` et `tests/` selon `plan.md`.
- [ ] T007 Implémenter le master de build unique en Rust dans `build/src/` avec les commandes build, test, verify et clean.
- [ ] T008 Créer le manifeste de build avec versions, dépendances, options et cible x86_64.
- [ ] T009 Encapsuler les scripts OPNsense/FreeBSD existants dans `build/scripts/`.
- [ ] T010 Ajouter les journaux, codes d’erreur et l’arrêt propre en cas d’échec dans le master.
- [ ] T011 [P] Ajouter les tests de build reproductible dans `tests/build/`.
- [ ] T012 [P] Mettre à jour `docs/BUILD.md` avec l’usage du master.

**Checkpoint**: la fondation de build est prête ; les user stories peuvent commencer.

## Phase 3: User Story 1 — Appliance firewall installable (P1)

**Goal**: Livrer une ISO OPNsense x86_64 installable avec les fonctions pare-feu de base.

**Independent Test**: booter et installer l’ISO, puis valider routage, NAT, VLAN et filtrage.

### Tests for User Story 1

- [ ] T013 [P] [US1] Ajouter les tests de boot et d’installation ISO dans `tests/iso/`.
- [ ] T014 [P] [US1] Ajouter les tests routage, NAT, VLAN et filtrage dans `tests/iso/`.

### Implementation for User Story 1

- [ ] T015 [US1] Implémenter l’assemblage de l’ISO OPNsense x86_64 UEFI dans le master de build.
- [ ] T016 [US1] Configurer routage, NAT, VLAN et règles pare-feu via l’intégration OPNsense confirmée.
- [ ] T017 [US1] Implémenter l’installation et la configuration initiale avec administration web OPNsense.
- [ ] T018 [US1] Documenter la sauvegarde et la restauration dans `docs/`.

**Checkpoint**: User Story 1 est fonctionnelle et testable indépendamment.

## Phase 4: User Story 2 — Suricata IDS/IPS (P1)

**Goal**: Ajouter la détection et la prévention d’intrusion avec validation administrative des règles.

**Independent Test**: détecter une menace de test en mode IDS et bloquer selon une règle IPS validée.

### Tests for User Story 2

- [ ] T019 [P] [US2] Ajouter les tests de détection Suricata dans `tests/ids/`.
- [ ] T020 [P] [US2] Ajouter les tests de blocage IPS dans `tests/ids/`.

### Implementation for User Story 2

- [ ] T021 [US2] Intégrer Suricata selon le choix documenté dans `research.md`.
- [ ] T022 [US2] Configurer le mode IDS et la gestion des signatures.
- [ ] T023 [US2] Configurer le mode IPS avec règles de blocage validées par un administrateur.
- [ ] T024 [US2] Centraliser les alertes Suricata et les journaux du pare-feu pour consultation.

**Checkpoint**: User Stories 1 et 2 fonctionnent ensemble et restent testables indépendamment.

## Phase 5: User Story 3 — IA locale et assistant OPNsense (P2)

**Goal**: Ajouter la détection d’anomalies et l’aide à l’analyse des alertes, entièrement en local.

**Independent Test**: produire des analyses locales sans appel externe et sans blocage automatique.

### Tests for User Story 3

- [ ] T025 [P] [US3] Ajouter les tests d’absence d’appels externes dans `tests/ai/`.
- [ ] T026 [P] [US3] Ajouter les tests d’absence de blocage automatique par l’IA dans `tests/ai/`.
- [ ] T027 [P] [US3] Ajouter les tests des scores, corrélations et résumés dans `tests/ai/`.

### Implementation for User Story 3

- [ ] T028 [US3] Implémenter la détection d’anomalies statistiques à partir des journaux locaux.
- [ ] T029 [US3] Implémenter la corrélation des alertes et le regroupement en incidents.
- [ ] T030 [US3] Implémenter les résumés extractifs et recommandations de triage.
- [ ] T031 [US3] Intégrer les analyses IA dans l’interface d’administration OPNsense.
- [ ] T032 [US3] Implémenter la désactivation de l’IA et le fonctionnement dégradé sécurisé.

**Checkpoint**: User Story 3 est fonctionnelle sans compromettre le pare-feu ou Suricata.

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T033 [P] Compléter la documentation installation, build et utilisation dans `docs/`.
- [ ] T034 Mesurer la consommation de ressources sur le matériel de référence.
- [ ] T035 Réaliser la revue de sécurité : authentification, journalisation et absence de secrets dans l’ISO.
- [ ] T036 Exécuter tous les critères d’acceptation de `SPEC.md` et valider `quickstart.md`.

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
- Les tests [P] de chaque user story peuvent être parallélisés.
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

- Les tâches [P] ne doivent pas toucher aux mêmes fichiers.
- Les chemins proposés seront confirmés dans `research.md`.
- Commiter après chaque tâche ou groupe logique de tâches.
- S’arrêter à chaque checkpoint pour valider indépendamment la user story.
- `speckit-analyzer` pourra ensuite être utilisé pour le scoring, les dépendances et les tâches délégables.
