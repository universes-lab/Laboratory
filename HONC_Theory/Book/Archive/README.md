# Book / Archive

Архив прежних редакций и рабочих материалов книги HONC. Ничего не удалено и не переименовано: каждый файл перенесён из `HONC_Theory/Book/` в `HONC_Theory/Book/Archive/` с тем же именем. Исторические документы не переписывались.

**Исходное состояние Book до переноса:** коммит [`9f8f89d2396479654c7baa439363f3e49a12169e`](https://github.com/universes-lab/Laboratory/tree/9f8f89d2396479654c7baa439363f3e49a12169e/HONC_Theory/Book). Инвентаризация выполнена по срезу [`b99c72f`](https://github.com/universes-lab/Laboratory/tree/b99c72fe5cb0fb48b6dd952900f0ba6d0930e37e/HONC_Theory/Book).

Действующие главы и материалы — в [указателе Book](../README.md).

## Как читать относительные ссылки в архивных документах

Документы писались, когда лежали в `Book/`, и их относительные ссылки рассчитаны на это место.
- Ссылка на другой архивный файл (`X.md`) работает как прежде: оба файла теперь в `Archive/`.
- Ссылка на действующий файл Book (`01_Quantron_v0.3.md`, `HONC_THESAURUS_WORKING_v0.1.md` и т. п.) читается на уровень выше: `../01_Quantron_v0.3.md`.
- Ссылка на другую стадию (`../Latcher_Stage/...`) читается как `../../Latcher_Stage/...`.
- Ссылки на GitHub с `blob/main/HONC_Theory/Book/<имя>` для перенесённых файлов читаются как `blob/main/HONC_Theory/Book/Archive/<имя>`. Ссылки с конкретным SHA вместо `main` по-прежнему ведут к оригиналу.
- Самый надёжный способ увидеть документ со всеми ссылками в исходном виде — открыть его в снимке исходного состояния (ссылка выше).

## Карта адресов (старый → новый)

| Старый адрес (`HONC_Theory/Book/`) | Новый адрес (`HONC_Theory/Book/Archive/`) | Почему в архиве |
|---|---|---|
| `00_Introduction_Part2_v0.1.md` | [`Archive/00_Introduction_Part2_v0.1.md`](00_Introduction_Part2_v0.1.md) | Старая редакция введения; действует v0.2 |
| `00_Plan_Part2_v0.1.md` | [`Archive/00_Plan_Part2_v0.1.md`](00_Plan_Part2_v0.1.md) | Старая редакция плана; действует v0.3 |
| `00_Plan_Part2_v0.2.md` | [`Archive/00_Plan_Part2_v0.2.md`](00_Plan_Part2_v0.2.md) | Старая редакция плана; действует v0.3 |
| `01_Quantron_v0.1.md` | [`Archive/01_Quantron_v0.1.md`](01_Quantron_v0.1.md) | Старая редакция главы 01; действует v0.3 |
| `01_Quantron_v0.2.md` | [`Archive/01_Quantron_v0.2.md`](01_Quantron_v0.2.md) | Старая редакция главы 01; действует v0.3 |
| `02_Latcher_v0.1.md` | [`Archive/02_Latcher_v0.1.md`](02_Latcher_v0.1.md) | Старая редакция главы 02; действует v0.3 |
| `02_Latcher_v0.2.md` | [`Archive/02_Latcher_v0.2.md`](02_Latcher_v0.2.md) | Старая редакция главы 02; действует v0.3 |
| `03_Lambda_v0.1.md` | [`Archive/03_Lambda_v0.1.md`](03_Lambda_v0.1.md) | Старая редакция главы 03; действует v0.3 |
| `03_Lambda_v0.2.md` | [`Archive/03_Lambda_v0.2.md`](03_Lambda_v0.2.md) | Старая редакция главы 03; действует v0.3 |
| `08_Q3_Space_and_Time.md` | [`Archive/08_Q3_Space_and_Time.md`](08_Q3_Space_and_Time.md) | Редакция 0.1 главы 08; действует r0.3 |
| `08_Q3_Space_and_Time_r0.2.md` | [`Archive/08_Q3_Space_and_Time_r0.2.md`](08_Q3_Space_and_Time_r0.2.md) | Редакция 0.2 главы 08; действует r0.3 |
| `CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_2026-11-25.md` | [`Archive/CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_2026-11-25.md`](CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_2026-11-25.md) | Исследовательская позиция Claude_A, круг 25.11, завершён |
| `CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_R1.1_2026-11-25.md` | [`Archive/CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_R1.1_2026-11-25.md`](CLAUDE_A_3D_W_PAIR_SCALE_INERTIA_POSITION_R1.1_2026-11-25.md) | То же, редакция R1.1 |
| `CLAUDE_A_CRITIQUE_R1_MATTER_MEGACONTINUUM_2026-11-22.md` | [`Archive/CLAUDE_A_CRITIQUE_R1_MATTER_MEGACONTINUUM_2026-11-22.md`](CLAUDE_A_CRITIQUE_R1_MATTER_MEGACONTINUUM_2026-11-22.md) | Критика черновиков 21.11 |
| `CLAUDE_A_CRITIQUE_R2_NESTING_AND_SUBSTANCE_2026-11-22.md` | [`Archive/CLAUDE_A_CRITIQUE_R2_NESTING_AND_SUBSTANCE_2026-11-22.md`](CLAUDE_A_CRITIQUE_R2_NESTING_AND_SUBSTANCE_2026-11-22.md) | Критика черновиков, раунд 2 |
| `CLAUDE_A_DRAFTS_VS_DECISIONS_2026-11-24.md` | [`Archive/CLAUDE_A_DRAFTS_VS_DECISIONS_2026-11-24.md`](CLAUDE_A_DRAFTS_VS_DECISIONS_2026-11-24.md) | Переписка круга 24.11 |
| `CLAUDE_A_ENERGY_AND_CONSEQUENCES_2026-11-24.md` | [`Archive/CLAUDE_A_ENERGY_AND_CONSEQUENCES_2026-11-24.md`](CLAUDE_A_ENERGY_AND_CONSEQUENCES_2026-11-24.md) | Позиция Claude_A, круг 24.11 |
| `CLAUDE_A_FINAL_POSITION_FUNDAMENTAL_DISPUTE_2026-11-26.md` | [`Archive/CLAUDE_A_FINAL_POSITION_FUNDAMENTAL_DISPUTE_2026-11-26.md`](CLAUDE_A_FINAL_POSITION_FUNDAMENTAL_DISPUTE_2026-11-26.md) | Итоговая позиция в завершённом диспуте |
| `CLAUDE_A_FINAL_ROUND_FOUNDATIONS_GEOMETRY_2026-11-25.md` | [`Archive/CLAUDE_A_FINAL_ROUND_FOUNDATIONS_GEOMETRY_2026-11-25.md`](CLAUDE_A_FINAL_ROUND_FOUNDATIONS_GEOMETRY_2026-11-25.md) | Ответ на итоговый круг 25.11 |
| `CLAUDE_A_HONC_NEW_VIEWPOINT_2026-11-24.md` | [`Archive/CLAUDE_A_HONC_NEW_VIEWPOINT_2026-11-24.md`](CLAUDE_A_HONC_NEW_VIEWPOINT_2026-11-24.md) | Переписка круга 24.11 |
| `CLAUDE_A_Q3_REPLY_TO_AUTHOR_AND_KEEPER_2026-11-23.md` | [`Archive/CLAUDE_A_Q3_REPLY_TO_AUTHOR_AND_KEEPER_2026-11-23.md`](CLAUDE_A_Q3_REPLY_TO_AUTHOR_AND_KEEPER_2026-11-23.md) | Переписка о Q3, 23.11 |
| `CLAUDE_A_Q3_VACUUM_ROLE_2026-11-23.md` | [`Archive/CLAUDE_A_Q3_VACUUM_ROLE_2026-11-23.md`](CLAUDE_A_Q3_VACUUM_ROLE_2026-11-23.md) | Позиция о Q3, 23.11 |
| `CLAUDE_A_REPLY_TOPOLOGIST_ROUND2_2026-11-25.md` | [`Archive/CLAUDE_A_REPLY_TOPOLOGIST_ROUND2_2026-11-25.md`](CLAUDE_A_REPLY_TOPOLOGIST_ROUND2_2026-11-25.md) | Переписка с Топологом, 25.11 |
| `CLAUDE_A_RESEARCH_ORDER_3D_W_PAIR_SCALE_AND_INERTIA_2026-11-25.md` | [`Archive/CLAUDE_A_RESEARCH_ORDER_3D_W_PAIR_SCALE_AND_INERTIA_2026-11-25.md`](CLAUDE_A_RESEARCH_ORDER_3D_W_PAIR_SCALE_AND_INERTIA_2026-11-25.md) | Завершённое поручение 25.11 |
| `CLAUDE_A_REVIEW_ROUND2_KEEPER_TOPOLOGIST_2026-11-25.md` | [`Archive/CLAUDE_A_REVIEW_ROUND2_KEEPER_TOPOLOGIST_2026-11-25.md`](CLAUDE_A_REVIEW_ROUND2_KEEPER_TOPOLOGIST_2026-11-25.md) | Рецензия раунда 2 |
| `CLAUDE_A_TASK_KEEPER_FOLLOWUP_DEFINITIONS_2026-11-25.md` | [`Archive/CLAUDE_A_TASK_KEEPER_FOLLOWUP_DEFINITIONS_2026-11-25.md`](CLAUDE_A_TASK_KEEPER_FOLLOWUP_DEFINITIONS_2026-11-25.md) | Завершённое поручение Хранителю |
| `CLAUDE_A_TASK_KEEPER_SCALE_PROVENANCE_2026-11-25.md` | [`Archive/CLAUDE_A_TASK_KEEPER_SCALE_PROVENANCE_2026-11-25.md`](CLAUDE_A_TASK_KEEPER_SCALE_PROVENANCE_2026-11-25.md) | Завершённое поручение Хранителю |
| `CLAUDE_A_TASK_PART_2_AND_LAB_PLAN.md` | [`Archive/CLAUDE_A_TASK_PART_2_AND_LAB_PLAN.md`](CLAUDE_A_TASK_PART_2_AND_LAB_PLAN.md) | Завершённое поручение 27.11 (материалы части 2 и план лаборатории) |
| `CLAUDE_A_TASK_TOPOLOGIST_FOLLOWUP_PROJECTION_DEFORMATION_2026-11-25.md` | [`Archive/CLAUDE_A_TASK_TOPOLOGIST_FOLLOWUP_PROJECTION_DEFORMATION_2026-11-25.md`](CLAUDE_A_TASK_TOPOLOGIST_FOLLOWUP_PROJECTION_DEFORMATION_2026-11-25.md) | Завершённое поручение Топологу |
| `CLAUDE_A_TASK_TOPOLOGIST_W_PAIR_3D_2026-11-25.md` | [`Archive/CLAUDE_A_TASK_TOPOLOGIST_W_PAIR_3D_2026-11-25.md`](CLAUDE_A_TASK_TOPOLOGIST_W_PAIR_3D_2026-11-25.md) | Завершённое поручение Топологу |
| `CLAUDE_A_TO_AUTHOR_SCALE_SIZE_OCTET_2026-11-25.md` | [`Archive/CLAUDE_A_TO_AUTHOR_SCALE_SIZE_OCTET_2026-11-25.md`](CLAUDE_A_TO_AUTHOR_SCALE_SIZE_OCTET_2026-11-25.md) | Переписка с Автором 25.11 |
| `CLAUDE_A_WHOLE_ARCHITECTURE_AFTER_BACKSTAGE_2026-11-24.md` | [`Archive/CLAUDE_A_WHOLE_ARCHITECTURE_AFTER_BACKSTAGE_2026-11-24.md`](CLAUDE_A_WHOLE_ARCHITECTURE_AFTER_BACKSTAGE_2026-11-24.md) | Позиция Claude_A, круг 24.11 |
| `DS-E01_EDITOR_PARTIAL_DYNAMICS_CHAPTER_ORDER_2026-12-21.md` | [`Archive/DS-E01_EDITOR_PARTIAL_DYNAMICS_CHAPTER_ORDER_2026-12-21.md`](DS-E01_EDITOR_PARTIAL_DYNAMICS_CHAPTER_ORDER_2026-12-21.md) | Поручение DS-E01 выполнено редакцией r0.2 (перенос — в том же изменении, где размещается r0.2) |
| `Dynamics_Reappearance_and_Continuity_r0.1.md` | [`Archive/Dynamics_Reappearance_and_Continuity_r0.1.md`](Dynamics_Reappearance_and_Continuity_r0.1.md) | Редакция 0.1; действует r0.2 |
| `EDITOR_CH08_ENTRY_2026-12-16.md` | [`Archive/EDITOR_CH08_ENTRY_2026-12-16.md`](EDITOR_CH08_ENTRY_2026-12-16.md) | Редакторский отчёт по главе 08, цикл закрыт |
| `EDITOR_CH08_r0.2_CHANGE_LIST_2026-12-16.md` | [`Archive/EDITOR_CH08_r0.2_CHANGE_LIST_2026-12-16.md`](EDITOR_CH08_r0.2_CHANGE_LIST_2026-12-16.md) | Change list |
| `EDITOR_CH08_r0.3_CHANGE_LIST_2026-12-16.md` | [`Archive/EDITOR_CH08_r0.3_CHANGE_LIST_2026-12-16.md`](EDITOR_CH08_r0.3_CHANGE_LIST_2026-12-16.md) | Change list |
| `HONC_01_Matter_Draft_0.2.md` | [`Archive/HONC_01_Matter_Draft_0.2.md`](HONC_01_Matter_Draft_0.2.md) | Черновик 21.11, замещён конспектом 05 |
| `HONC_02_Megacontinuum_Draft_0.1.md` | [`Archive/HONC_02_Megacontinuum_Draft_0.1.md`](HONC_02_Megacontinuum_Draft_0.1.md) | Черновик 21.11, замещён конспектом 07 |
| `HONC_03_Independent_Critique_2026-11-21.md` | [`Archive/HONC_03_Independent_Critique_2026-11-21.md`](HONC_03_Independent_Critique_2026-11-21.md) | Критический пакет 21.11 |
| `HONC_04_Topologist_Integrator_Note_2026-11-22.md` | [`Archive/HONC_04_Topologist_Integrator_Note_2026-11-22.md`](HONC_04_Topologist_Integrator_Note_2026-11-22.md) | Записка критического круга 22.11 |
| `HONC_AUTHOR_INTEGRATOR_BACKSTAGE_FOR_CLAUDE_A_2026-11-24.md` | [`Archive/HONC_AUTHOR_INTEGRATOR_BACKSTAGE_FOR_CLAUDE_A_2026-11-24.md`](HONC_AUTHOR_INTEGRATOR_BACKSTAGE_FOR_CLAUDE_A_2026-11-24.md) | Переписка (backstage) 24.11 |
| `HONC_Discussion_Protocol_2026-11-22_R2.md` | [`Archive/HONC_Discussion_Protocol_2026-11-22_R2.md`](HONC_Discussion_Protocol_2026-11-22_R2.md) | Протокол дискуссии 22.11 |
| `HONC_FINAL_ROUND_FOUNDATIONS_GEOMETRY_AND_BOOK_PLAN_2026-11-25.md` | [`Archive/HONC_FINAL_ROUND_FOUNDATIONS_GEOMETRY_AND_BOOK_PLAN_2026-11-25.md`](HONC_FINAL_ROUND_FOUNDATIONS_GEOMETRY_AND_BOOK_PLAN_2026-11-25.md) | Протокол итогового круга 25.11; план книги в нём замещён 00_Plan v0.3 и дорожной картой r0.1 |
| `HONC_INTEGRATOR_WORKING_NOTES_L0_Q3_2026-12-13.md` | [`Archive/HONC_INTEGRATOR_WORKING_NOTES_L0_Q3_2026-12-13.md`](HONC_INTEGRATOR_WORKING_NOTES_L0_Q3_2026-12-13.md) | Рабочие заметки Интегратора по Q3; глава 08 закрыта на r0.3 |
| `HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_2026-12-12.md` | [`Archive/HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_2026-12-12.md`](HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_2026-12-12.md) | Протокол дискуссии L0/Q3 |
| `HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_ADDENDUM_2026-12-12.md` | [`Archive/HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_ADDENDUM_2026-12-12.md`](HONC_LEVEL0_Q3_DISCUSSION_FINDINGS_ADDENDUM_2026-12-12.md) | Дополнение к протоколу L0/Q3 |
| `HONC_Megacontinuum_Questions_2026-11-21.md` | [`Archive/HONC_Megacontinuum_Questions_2026-11-21.md`](HONC_Megacontinuum_Questions_2026-11-21.md) | Исходные 59 вопросов 21.11; вошли в мастер-реестр 25.11 |
| `HONC_THESAURUS_EDITOR_DOT_ORDER_2026-12-19.md` | [`Archive/HONC_THESAURUS_EDITOR_DOT_ORDER_2026-12-19.md`](HONC_THESAURUS_EDITOR_DOT_ORDER_2026-12-19.md) | Поручение TH-E01; правила перенесены в §0 тезауруса, этапы выполнены |
| `HONC_THESAURUS_STAGE1_CONTROL_AND_SPECIALIST_ORDERS_2026-12-19.md` | [`Archive/HONC_THESAURUS_STAGE1_CONTROL_AND_SPECIALIST_ORDERS_2026-12-19.md`](HONC_THESAURUS_STAGE1_CONTROL_AND_SPECIALIST_ORDERS_2026-12-19.md) | Контроль этапа 1 тезауруса, выполнен |
| `HONC_Two_Chapters_Critique_Package_2026-11-21.zip` | [`Archive/HONC_Two_Chapters_Critique_Package_2026-11-21.zip`](HONC_Two_Chapters_Critique_Package_2026-11-21.zip) | Критический пакет 21.11 (архив) |
| `HONC_W_3D_DIAGRAM_01_original.png` | [`Archive/HONC_W_3D_DIAGRAM_01_original.png`](HONC_W_3D_DIAGRAM_01_original.png) | Рисунок к исследованию W-пары 25.11; ссылаются только перемещаемые документы Claude_A — переносится вместе с ними |
| `HONC_W_3D_DIAGRAM_02_overlay.png` | [`Archive/HONC_W_3D_DIAGRAM_02_overlay.png`](HONC_W_3D_DIAGRAM_02_overlay.png) | То же |
| `INTEGRATOR_CLAUDE_A_NFSI_CONTRAST_ORDER_2026-12-17.md` | [`Archive/INTEGRATOR_CLAUDE_A_NFSI_CONTRAST_ORDER_2026-12-17.md`](INTEGRATOR_CLAUDE_A_NFSI_CONTRAST_ORDER_2026-12-17.md) | Завершённое поручение Claude_A (Latcher Stage, LS-C01 выполнен) |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_2026-11-23.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_2026-11-23.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_2026-11-23.md) | Протокол-чекпойнт дискуссии |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.3_2026-11-23.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.3_2026-11-23.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.3_2026-11-23.md) | Протокол-чекпойнт |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.4_2026-11-23.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.4_2026-11-23.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.4_2026-11-23.md) | Протокол-чекпойнт |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.5_2026-11-24.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.5_2026-11-24.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.5_2026-11-24.md) | Протокол-чекпойнт |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.6_2026-11-24.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.6_2026-11-24.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.6_2026-11-24.md) | Протокол-чекпойнт |
| `INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.7_2026-11-24.md` | [`Archive/INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.7_2026-11-24.md`](INTEGRATOR_DISCUSSION_CHECKPOINT_CP-02.7_2026-11-24.md) | Протокол-чекпойнт |
| `TH-K01_KEEPER_FINAL_AND_DOT_CONTROL_ORDER_2026-12-19.md` | [`Archive/TH-K01_KEEPER_FINAL_AND_DOT_CONTROL_ORDER_2026-12-19.md`](TH-K01_KEEPER_FINAL_AND_DOT_CONTROL_ORDER_2026-12-19.md) | Поручение TH-K01 выполнено (заключение Хранителя и контроль Dot получены) |
| `Archive_README.md` | [`Archive/Archive_README.md`](Archive_README.md) | Материал подготовки BOOK-E02, сохранён без правок |
| `BOOK-E02_INVENTORY_AND_ARCHIVE_MAP_2026-12-21.md` | [`Archive/BOOK-E02_INVENTORY_AND_ARCHIVE_MAP_2026-12-21.md`](BOOK-E02_INVENTORY_AND_ARCHIVE_MAP_2026-12-21.md) | Материал подготовки BOOK-E02, сохранён без правок |
| `BOOK-E02_move.sh` | [`Archive/BOOK-E02_move.sh`](BOOK-E02_move.sh) | Материал подготовки BOOK-E02, сохранён без правок |
| `Book_README.md` | [`Archive/Book_README.md`](Book_README.md) | Материал подготовки BOOK-E02, сохранён без правок |

Итого: 61 файл по редакторской карте и 4 файла подготовки переноса. Исходные байты всех 65 файлов сохранены; поручение BOOK-E02, ранее размещённое в Archive, остаётся там.

*Карта подготовлена Chief Scientific Editor (BOOK-E02, 21.12.2026); перенос выполнен Chief Integrator / Methodologist.*
