-- Register before tree integrations. National Market changes route eligibility in CSC_TradeRouteCore.
CREATE TEMP TABLE CSC_IndustryCards (
    Card TEXT PRIMARY KEY,
    Civic TEXT NOT NULL,
    Slot TEXT NOT NULL
);

INSERT INTO CSC_IndustryCards
        (   Card,                   Civic,                      Slot   )
VALUES  (   'GUILD_CHARTERS',         'CIVIC_STATE_WORKFORCE',      'SLOT_ECONOMIC'   ),
        (   'RURAL_CRAFTS',           'CIVIC_EARLY_EMPIRE',         'SLOT_ECONOMIC'   ),
        (   'JOURNEYMEN',             'CIVIC_GUILDS',               'SLOT_ECONOMIC'   ),
        (   'MARKET_RIGHTS',          'CIVIC_MEDIEVAL_FAIRES',      'SLOT_ECONOMIC'   ),
        (   'INDUSTRIAL_SCHOOLS',     'CIVIC_THE_ENLIGHTENMENT',    'SLOT_ECONOMIC'   ),
        (   'NATIONAL_MARKET',        'CIVIC_CIVIL_ENGINEERING',    'SLOT_ECONOMIC'   ),
        (   'MECHANICS_INSTITUTES',   'CIVIC_URBANIZATION',         'SLOT_ECONOMIC'   ),
        (   'GREAT_EXHIBITIONS',      'CIVIC_CULTURAL_HERITAGE',    'SLOT_ECONOMIC'   );

INSERT OR IGNORE INTO Types
        (   Type,   Kind   )
SELECT 'POLICY_CSC_' || Card, 'KIND_POLICY' FROM CSC_IndustryCards;

INSERT OR IGNORE INTO Policies
        (   PolicyType,   Name,   Description,   PrereqCivic,   GovernmentSlotType   )
SELECT 'POLICY_CSC_' || Card, 'LOC_POLICY_CSC_' || Card || '_NAME',
       'LOC_POLICY_CSC_' || Card || '_DESCRIPTION', Civic, Slot
FROM CSC_IndustryCards;

DROP TABLE CSC_IndustryCards;
