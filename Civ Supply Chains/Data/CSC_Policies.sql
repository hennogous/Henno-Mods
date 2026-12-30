-- Economic policies for the receiving Quarters. Load after all material,
-- customer and local Mill rules, before the adjacency modifier compiler.
CREATE TEMP TABLE CSC_QuarterCards (
    PolicyType TEXT PRIMARY KEY,
    DistrictType TEXT NOT NULL UNIQUE,
    PrereqCivic TEXT NOT NULL
);

-- Medieval Faires links Cloth Halls to trade and leaves Guilds for Journeymen.
INSERT INTO CSC_QuarterCards
        (   PolicyType,                     DistrictType,                          PrereqCivic   )
VALUES  (   'POLICY_CSC_ASSIZE_OF_BREAD',   'DISTRICT_CSC_BAKERS_QUARTER',         'CIVIC_FEUDALISM'   ),
        (   'POLICY_CSC_CLOTH_HALLS',       'DISTRICT_CSC_TAILORS_QUARTER',        'CIVIC_MEDIEVAL_FAIRES'   ),
        (   'POLICY_CSC_PHARMACOPOEIAS',    'DISTRICT_CSC_APOTHECARIES_QUARTER',   'CIVIC_THE_ENLIGHTENMENT'   );

INSERT OR IGNORE INTO Types
        (   Type,   Kind   )
SELECT C.PolicyType, 'KIND_POLICY'
FROM CSC_QuarterCards AS C JOIN Districts USING (DistrictType);

INSERT OR IGNORE INTO Policies
        (   PolicyType,   Name,   Description,   PrereqCivic,   GovernmentSlotType   )
SELECT C.PolicyType, 'LOC_' || C.PolicyType || '_NAME', 'LOC_' || C.PolicyType || '_DESCRIPTION',
       C.PrereqCivic, 'SLOT_ECONOMIC'
FROM CSC_QuarterCards AS C JOIN Districts USING (DistrictType);

-- Each source counts at most six neighbors or river edges, or the tile
-- itself for the Wind Mill. Keep the original rule's eligibility and count.
-- Returns on neighboring districts belong to their own policies.
INSERT OR IGNORE INTO CSC_QuarterAdjacencyCards
        (   RuleId,   PolicyType   )
SELECT R.ID, C.PolicyType
FROM CSC_QuarterCards AS C
JOIN Policies AS P ON P.PolicyType = C.PolicyType
JOIN CSC_AdjacencyRules AS R ON R.DistrictType = C.DistrictType
LEFT JOIN CSC_AdjacencyUnitSteps AS M ON M.ID = R.ID
WHERE R.ProvideType = 'SelfBonus'
    AND (M.ID IS NOT NULL OR (R.ModifierOwner = 'DistrictModifiers'
        AND (R.AdjacencyType = 'FROM_RIVER_CROSSING'
            OR (R.AdjacencyType IN ('FROM_RINGS_TYPETAG_RESOURCE', 'FROM_RINGS_TYPETAG_DISTRICT')
                AND R.MinRings = 1 AND COALESCE(R.MaxRings, R.Rings) = 1))));

DROP TABLE CSC_QuarterCards;

-- Industry-wide cards. Register before tree integrations. Effects are built
-- separately after other mods have registered their units and industries.
CREATE TEMP TABLE CSC_IndustryCards (
    Card TEXT PRIMARY KEY,
    Civic TEXT NOT NULL,
    Slot TEXT NOT NULL
);

INSERT INTO CSC_IndustryCards
        (   Card,                   Civic,                      Slot   )
VALUES  (   'RURAL_CRAFTS',         'CIVIC_EARLY_EMPIRE',       'SLOT_ECONOMIC'   ),
        (   'MARKET_RIGHTS',        'CIVIC_MEDIEVAL_FAIRES',    'SLOT_ECONOMIC'   ),
        (   'JOURNEYMEN',           'CIVIC_GUILDS',             'SLOT_ECONOMIC'   ),
        (   'ARMY_COMMISSARIAT',    'CIVIC_MERCANTILISM',       'SLOT_MILITARY'   ),
        (   'EXPORT_BOUNTIES',      'CIVIC_COLONIALISM',        'SLOT_ECONOMIC'   ),
        (   'GREAT_EXHIBITIONS',    'CIVIC_CULTURAL_HERITAGE',  'SLOT_ECONOMIC'   );

INSERT OR IGNORE INTO Types
        (   Type,   Kind   )
SELECT 'POLICY_CSC_' || Card, 'KIND_POLICY' FROM CSC_IndustryCards;

INSERT OR IGNORE INTO Policies
        (   PolicyType,   Name,   Description,   PrereqCivic,   GovernmentSlotType   )
SELECT 'POLICY_CSC_' || Card, 'LOC_POLICY_CSC_' || Card || '_NAME',
       'LOC_POLICY_CSC_' || Card || '_DESCRIPTION', Civic, Slot
FROM CSC_IndustryCards;

DROP TABLE CSC_IndustryCards;
