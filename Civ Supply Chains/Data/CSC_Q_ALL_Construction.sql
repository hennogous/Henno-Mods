-- Run after all three Quarter definitions. Each completed Quarter slows
-- construction of the other types in its own city. The city is the subject
-- of the modifier, so every source must share the same ID for a given target
-- and cap. A separate ID per source would charge the first penalty twice.
INSERT OR IGNORE INTO Types
        (   Type,                                     Kind   )
VALUES  (   'MODIFIER_CSC_CITY_QUARTER_PRODUCTION',   'KIND_MODIFIER'   );

INSERT OR IGNORE INTO DynamicModifiers
        (   ModifierType,                             CollectionType,            EffectType   )
VALUES  (   'MODIFIER_CSC_CITY_QUARTER_PRODUCTION',   'COLLECTION_OWNER_CITY',   'EFFECT_ADJUST_DISTRICT_PRODUCTION'   );

-- A 60 Production district at 100%, 67% and 50% speed takes the equivalent
-- of 60, ~90 and 120 Production before other bonuses. The first source gives
-- -16 and -17 points, the second only another -17. Revisit the caps before
-- adding a fourth Quarter. Purchases and the displayed base cost stay intact.
INSERT OR IGNORE INTO CSC_QuarterConstructionPenalties
        (   ModifierId,   DistrictType,   SubjectStackLimit,   Amount   )
SELECT  'MOD_CSC_CONSTRUCTION_' || DistrictType || '_' || Cap,
        DistrictType,
        Cap,
        Penalty
FROM Districts
CROSS JOIN (SELECT 1 AS Cap, -16 AS Penalty UNION ALL SELECT 2, -17)
WHERE DistrictType IN ('DISTRICT_CSC_BAKERS_QUARTER', 'DISTRICT_CSC_TAILORS_QUARTER', 'DISTRICT_CSC_APOTHECARIES_QUARTER');

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectStackLimit   )
SELECT  ModifierId, 'MODIFIER_CSC_CITY_QUARTER_PRODUCTION', SubjectStackLimit
FROM CSC_QuarterConstructionPenalties;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT  ModifierId, 'DistrictType', DistrictType FROM CSC_QuarterConstructionPenalties
UNION ALL
SELECT  ModifierId, 'Amount', Amount FROM CSC_QuarterConstructionPenalties;

INSERT OR IGNORE INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT  DISTINCT Source.DistrictType, Target.ModifierId
FROM CSC_QuarterConstructionPenalties AS Source
JOIN CSC_QuarterConstructionPenalties AS Target ON Target.DistrictType <> Source.DistrictType;

-- Reuse the Quarters overview paragraph on each participating district page.
-- The native layout skips this chapter for districts without a body.
INSERT OR IGNORE INTO CivilopediaPageLayoutChapters
        (   PageLayoutId,   ChapterId,           SortIndex   )
VALUES  (   'District',     'CSCCONSTRUCTION',   6   );

INSERT OR IGNORE INTO CivilopediaPageChapterHeaders
        (   SectionId,   PageId,   ChapterId,   Header   )
SELECT DISTINCT 'DISTRICTS', DistrictType, 'CSCCONSTRUCTION', 'LOC_CSC_QUARTER_CONSTRUCTION_TITLE'
FROM CSC_QuarterConstructionPenalties;

INSERT OR IGNORE INTO CivilopediaPageChapterParagraphs
        (   SectionId,   PageId,   ChapterId,   Paragraph,   SortIndex   )
SELECT DISTINCT 'DISTRICTS', DistrictType, 'CSCCONSTRUCTION',
        'LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONSTRUCTION_PARA_1', 1
FROM CSC_QuarterConstructionPenalties;
