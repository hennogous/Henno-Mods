-- CSC_Q_APOTHECARIES
-- Author: Henno
-- Core implementation; Gold and M&C deltas remain in their companion files.
--
-- Read top to bottom:
-- 1. Types                       2. Resource and district classes
-- 3. Stage 1 material hosts      4. Quarter placement and adjacency
-- 5. Stage 2-4 economy/Services  6. Native bindings, effects and requirements
-- 7. UI and art
--
-- Section 5 owns ordinary economic terms. CSC_Q_ALL_TransactionProcessor.sql
-- compiles them at load order 2500, after core/Gold/mode/venue inputs. This file declares
-- that policy and its native consumers; SQL does no recurring per-turn work.
-- Population and route Lua publish the live amount properties.

--========================================================================================================================--
/*	1. TYPES */
--========================================================================================================================--

----------------------------------------------------------------------------------------------------------------------------
--	Types
----------------------------------------------------------------------------------------------------------------------------

-- Register every district, building, hidden Service, modifier type and notification
-- identifier before it is referenced. Notification behavior is configured in section 7.

INSERT OR IGNORE INTO Types
        (   Type,                                               Kind   )
VALUES  (   'DISTRICT_CSC_APOTHECARIES_QUARTER',                'KIND_DISTRICT'   ),
        (   'BUILDING_CSC_APOTHECARIES_HERBALIST',              'KIND_BUILDING'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',             'KIND_BUILDING'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',              'KIND_BUILDING'   ),
        (   'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',        'KIND_BUILDING'   ),
        (   'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',        'KIND_BUILDING'   ),
        (   'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',        'KIND_BUILDING'   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_NEW',         'KIND_NOTIFICATION'   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_INCREASED',   'KIND_NOTIFICATION'   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_DECREASED',   'KIND_NOTIFICATION'   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_REMOVED',     'KIND_NOTIFICATION'   ),
        (   'NOTIFICATION_CSC_SPLENDID_APOTHECARIES',           'KIND_NOTIFICATION'   ),
        (   'MOMENT_CSC_SPLENDID_APOTHECARIES',                 'KIND_MOMENT'   ),
        (   'NOTIFICATION_CSC_THRIVING_APOTHECARIES',           'KIND_NOTIFICATION'   ),
        (   'MOMENT_CSC_THRIVING_APOTHECARIES',                 'KIND_MOMENT'   );

--========================================================================================================================--
/*	2. RESOURCES */
--========================================================================================================================--

----------------------------------------------------------------------------------------------------------------------------
--	Tags
----------------------------------------------------------------------------------------------------------------------------

-- BASE and SPEC are material classes. District-class tags identify customer
-- and sales relationships; optional resource/mod mappings are added by ModSupport.

INSERT OR IGNORE INTO Tags
        (   Tag,                                      Vocabulary   )
VALUES  (   'CLASS_CSC_APOTHECARIES_BASE',            'RESOURCE_CLASS'   ),
        (   'CLASS_CSC_APOTHECARIES_SPEC',            'RESOURCE_CLASS'   ),
        (   'CLASS_CSC_APOTHECARIES_SALES',           'DISTRICT_CLASS'   ),
        (   'CLASS_CSC_APOTHECARIES_SALES_FAITH',     'DISTRICT_CLASS'   ),
        (   'CLASS_CSC_APOTHECARIES_SALES_SCIENCE',   'DISTRICT_CLASS'   );

----------------------------------------------------------------------------------------------------------------------------
--	TypeTags
----------------------------------------------------------------------------------------------------------------------------

-- Map core resources and native districts into those classes. The other sections
-- consume the classes rather than maintaining another resource or district list.

INSERT OR IGNORE INTO TypeTags
        (   Type,                        Tag   )
VALUES  (   'RESOURCE_COCOA',            'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_COFFEE',           'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_INCENSE',          'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_OLIVES',           'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_SPICES',           'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_TEA',              'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_TOBACCO',          'CLASS_CSC_APOTHECARIES_BASE'   ),
        (   'RESOURCE_COPPER',           'CLASS_CSC_APOTHECARIES_SPEC'   ),
        (   'RESOURCE_IRON',             'CLASS_CSC_APOTHECARIES_SPEC'   ),
        (   'RESOURCE_MERCURY',          'CLASS_CSC_APOTHECARIES_SPEC'   ),
        (   'RESOURCE_SILVER',           'CLASS_CSC_APOTHECARIES_SPEC'   ),
        (   'DISTRICT_HOLY_SITE',        'CLASS_CSC_APOTHECARIES_SALES'   ),
        (   'DISTRICT_HOLY_SITE',        'CLASS_CSC_APOTHECARIES_SALES_FAITH'   ),
        (   'DISTRICT_COMMERCIAL_HUB',   'CLASS_CSC_APOTHECARIES_SALES'   ),
        (   'DISTRICT_COMMERCIAL_HUB',   'CLASS_CSC_APOTHECARIES_SALES_SCIENCE'   ),
        (   'DISTRICT_ENCAMPMENT',       'CLASS_CSC_APOTHECARIES_SALES'   ),
        (   'DISTRICT_ENCAMPMENT',       'CLASS_CSC_APOTHECARIES_SALES_SCIENCE'   ),
        (   'DISTRICT_CAMPUS',           'CLASS_CSC_APOTHECARIES_SALES'   ),
        (   'DISTRICT_CAMPUS',           'CLASS_CSC_APOTHECARIES_SALES_SCIENCE'   );

--========================================================================================================================--
/*	3. STAGE 1 - MATERIAL IMPROVEMENTS */
--========================================================================================================================--

----------------------------------------------------------------------------------------------------------------------------
--	ImprovementModifiers
----------------------------------------------------------------------------------------------------------------------------

-- Register the improvement-owned side of material exchanges. The improvement
-- finds an adjacent eligible Quarter; producer-owned reciprocal legs are declared
-- in section 5. Shared compilation supplies the detailed effects and gates.
-- Industry/Corporation hosts and optional improvements are added by later passes.

INSERT OR IGNORE INTO ImprovementModifiers
        (   ImprovementType,            ModifierId   )
VALUES  (   'IMPROVEMENT_PLANTATION',   'MOD_CSC_APOTHECARIES_BASE_IMPROVEMENT_ATTACH_QUARTER'   ),
        (   'IMPROVEMENT_MINE',         'MOD_CSC_APOTHECARIES_SPEC_IMPROVEMENT_ATTACH_QUARTER'   );

--========================================================================================================================--
/*	4. QUARTER DEFINITION AND MODIFIERS */
--========================================================================================================================--

----------------------------------------------------------------------------------------------------------------------------
--	Districts
----------------------------------------------------------------------------------------------------------------------------

-- Define placement eligibility, unlock, cost and specialty-district capacity.
-- Buildings are defined in section 5; section 6 supplies the native effect details.

INSERT OR IGNORE INTO Districts
    (
        DistrictType,
        Name,
        Description,
        PrereqTech,
        PrereqCivic,
        Cost,
        CostProgressionModel,
        CostProgressionParam1,
        MilitaryDomain,
        RequiresPlacement,
        Coast,
        RequiresPopulation,
        Aqueduct,
        InternalOnly,
        NoAdjacentCity,
        PlunderType,
        PlunderAmount,
        Appeal,
        OnePerCity,
        CaptureRemovesBuildings,
        CaptureRemovesCityDefenses,
        Maintenance,
        CityStrengthModifier,
        AdvisorType
    )
VALUES
    (
        /* DistrictType,               */  'DISTRICT_CSC_APOTHECARIES_QUARTER',
        /* Name,                       */  'LOC_DISTRICT_CSC_APOTHECARIES_QUARTER_NAME',
        /* Description,                */  'LOC_DISTRICT_CSC_APOTHECARIES_QUARTER_DESCRIPTION',
        /* PrereqTech,                 */  NULL,
        /* PrereqCivic,                */  'CIVIC_CRAFTSMANSHIP',
        /* Cost,                       */  60,
        /* CostProgressionModel,       */  'COST_PROGRESSION_GAME_PROGRESS',
        /* CostProgressionParam1,      */  250,
        /* MilitaryDomain,             */  'NO_DOMAIN',
        /* RequiresPlacement,          */  1,
        /* Coast,                      */  0,
        /* RequiresPopulation,         */  1,
        /* Aqueduct,                   */  0,
        /* InternalOnly,               */  0,
        /* NoAdjacentCity,             */  0,
        /* PlunderType,                */  'PLUNDER_GOLD',
        /* PlunderAmount,              */  50,
        /* Appeal,                     */  1,
        /* OnePerCity,                 */  1,
        /* CaptureRemovesBuildings,    */  0,
        /* CaptureRemovesCityDefenses, */  0,
        /* Maintenance,                */  1,
        /* CityStrengthModifier,       */  2,
        /* AdvisorType,                */  'ADVISOR_GENERIC'
    );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_QuarterMaterialAdjacencyConfig
----------------------------------------------------------------------------------------------------------------------------

-- Each matching adjacent Base or Spec resource contributes the declared
-- Production adjacency. The bundled adjacency processor expands these class rules.
-- Terrain and customer adjacency use the same bundled adjacency system.

INSERT OR IGNORE INTO CSC_QuarterMaterialAdjacencyConfig
        (   QuarterKey,       SourceTag,                       SourceFilter,   YieldType,            YieldChange,   AdjacencyType   )
VALUES  (   'APOTHECARIES',   'CLASS_CSC_APOTHECARIES_BASE',   '',             'YIELD_PRODUCTION',   1,             'FROM_RINGS_TYPETAG_RESOURCE'   ),
        (   'APOTHECARIES',   'CLASS_CSC_APOTHECARIES_SPEC',   '',             'YIELD_PRODUCTION',   1,             'FROM_RINGS_TYPETAG_RESOURCE'   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_QuarterPolicyAdjacencyConfig
----------------------------------------------------------------------------------------------------------------------------

-- Tell the shared adjacency processor which native policy doubles a customer
-- district's reciprocal adjacency return. This is separate from Quarter Gold.

INSERT OR IGNORE INTO CSC_QuarterPolicyAdjacencyConfig
        (   QuarterKey,       DistrictType,                PolicyType   )
VALUES  (   'APOTHECARIES',   'DISTRICT_HOLY_SITE',        'POLICY_SCRIPTURE'   ),
        (   'APOTHECARIES',   'DISTRICT_COMMERCIAL_HUB',   'POLICY_TOWN_CHARTERS'   ),
        (   'APOTHECARIES',   'DISTRICT_COMMERCIAL_HUB',   'POLICY_ECONOMIC_UNION'   ),
        (   'APOTHECARIES',   'DISTRICT_CAMPUS',           'POLICY_NATURAL_PHILOSOPHY'   ),
        (   'APOTHECARIES',   'DISTRICT_CAMPUS',           'POLICY_FIVE_YEAR_PLAN'   );

--========================================================================================================================--
/*	5. STAGES 2-4 - BUILDINGS AND SERVICES */
--========================================================================================================================--

-- Stage 2: Herbalist, Base purchases and Shrine exchange; Incense Bearer.
-- Stage 3: Apothecary, local Herbalist exchange and Market/Armory sales; Surgeon.
-- Stage 4: Alchemist, Spec purchases, Herbalist exchange and stepped sales
--          to adjacent Universities. The Pharmacologist requires both material classes.
-- Ordinary exchanges work independently of the additional Service unlocks.

----------------------------------------------------------------------------------------------------------------------------
--	Buildings
----------------------------------------------------------------------------------------------------------------------------

-- Define Stage 2, 3 and 4 producers and their hidden Service buildings.
-- Column labels are retained beside every value. Hidden Service rows represent
-- recipient-side state; active benefit wrappers are attached below.

INSERT OR IGNORE INTO Buildings
    (
        BuildingType,
        Name,
        Description,
        PrereqTech,
        PrereqCivic,
        Cost,
        PrereqDistrict,
        PurchaseYield,
        Maintenance,
        CitizenSlots,
        Entertainment,
        AdvisorType
    )
VALUES
-- Stage 2
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_HERBALIST',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION',
        /* PrereqTech,     */  'TECH_IRRIGATION',
        /* PrereqCivic,    */  NULL,
        /* Cost,           */  80,
        /* PrereqDistrict, */  'DISTRICT_CSC_APOTHECARIES_QUARTER',
        /* PurchaseYield,  */  'YIELD_GOLD',
        /* Maintenance,    */  2,
        /* CitizenSlots,   */  0,
        /* Entertainment,  */  0,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    ),
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_DESCRIPTION',
        /* PrereqTech,     */  NULL,
        /* PrereqCivic,    */  NULL,
        /* Cost,           */  0,
        /* PrereqDistrict, */  'DISTRICT_HOLY_SITE',
        /* PurchaseYield,  */  NULL,
        /* Maintenance,    */  0,
        /* CitizenSlots,   */  1,
        /* Entertainment,  */  0,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    ),
-- Stage 3
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_APOTHECARY',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_DESCRIPTION',
        /* PrereqTech,     */  NULL,
        /* PrereqCivic,    */  'CIVIC_GUILDS',
        /* Cost,           */  160,
        /* PrereqDistrict, */  'DISTRICT_CSC_APOTHECARIES_QUARTER',
        /* PurchaseYield,  */  'YIELD_GOLD',
        /* Maintenance,    */  2,
        /* CitizenSlots,   */  1,
        /* Entertainment,  */  1,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    ),
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_DESCRIPTION',
        /* PrereqTech,     */  NULL,
        /* PrereqCivic,    */  NULL,
        /* Cost,           */  0,
        /* PrereqDistrict, */  'DISTRICT_ENCAMPMENT',
        /* PurchaseYield,  */  NULL,
        /* Maintenance,    */  0,
        /* CitizenSlots,   */  1,
        /* Entertainment,  */  0,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    );

INSERT OR IGNORE INTO Buildings
    (
        BuildingType,
        Name,
        Description,
        PrereqCivic,
        Cost,
        PrereqDistrict,
        PurchaseYield,
        Maintenance,
        CitizenSlots,
        Entertainment,
        RegionalRange,
        MustPurchase,
        AdvisorType
    )
VALUES
-- Stage 4
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_ALCHEMIST',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION',
        /* PrereqCivic,    */  'CIVIC_THE_ENLIGHTENMENT',
        /* Cost,           */  250,
        /* PrereqDistrict, */  'DISTRICT_CSC_APOTHECARIES_QUARTER',
        /* PurchaseYield,  */  'YIELD_GOLD',
        /* Maintenance,    */  3,
        /* CitizenSlots,   */  1,
        /* Entertainment,  */  1,
        /* RegionalRange,  */  6,
        /* MustPurchase,   */  0,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    ),
    (
        /* BuildingType,   */  'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',
        /* Name,           */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME',
        /* Description,    */  'LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_DESCRIPTION',
        /* PrereqCivic,    */  NULL,
        /* Cost,           */  0,
        /* PrereqDistrict, */  'DISTRICT_CAMPUS',
        /* PurchaseYield,  */  NULL,
        /* Maintenance,    */  0,
        /* CitizenSlots,   */  1,
        /* Entertainment,  */  0,
        /* RegionalRange,  */  0,
        /* MustPurchase,   */  1,
        /* AdvisorType,    */  'ADVISOR_GENERIC'
    );

-- MustPurchase keeps internally granted Service records out of ordinary
-- production. Once granted, the slot survives loss of active supply.

UPDATE Buildings
SET MustPurchase = 1
WHERE BuildingType IN (
	'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',
	'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE'
);

----------------------------------------------------------------------------------------------------------------------------
--	Buildings_XP2
----------------------------------------------------------------------------------------------------------------------------

-- Hidden flags and Service grant records cannot be pillaged. Their active
-- benefits still depend on the functioning chain through the Service gates.

INSERT OR IGNORE INTO Buildings_XP2
        (   BuildingType,                                  Pillage   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',   0   ),
        (   'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',   0   ),
        (   'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',   0   );

----------------------------------------------------------------------------------------------------------------------------
--	BuildingPrereqs
----------------------------------------------------------------------------------------------------------------------------

-- Keep the authored producer ladder and local prerequisites together.

INSERT OR IGNORE INTO BuildingPrereqs
        (   Building,                                 PrereqBuilding   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'BUILDING_CSC_APOTHECARIES_HERBALIST'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',    'BUILDING_CSC_APOTHECARIES_HERBALIST'   );

----------------------------------------------------------------------------------------------------------------------------
--	Building_CitizenYieldChanges
----------------------------------------------------------------------------------------------------------------------------

-- These are real yields from assigned Quarter specialists. They are separate
-- from material purchases, customer sales and conditional Service effects.

INSERT INTO Building_CitizenYieldChanges
        (   BuildingType,                             YieldType,         YieldChange   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'YIELD_SCIENCE',   2   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'YIELD_GOLD',      1   );

INSERT OR IGNORE INTO Building_CitizenYieldChanges
        (   BuildingType,                            YieldType,         YieldChange   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'YIELD_SCIENCE',   1   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'YIELD_GOLD',      2   );

----------------------------------------------------------------------------------------------------------------------------
--	BuildingModifiers
----------------------------------------------------------------------------------------------------------------------------

-- Attach supplied-state properties and active Service wrappers to producers.
-- Ordinary exchange attachments are generated from the declarations below.
-- A Service has its own material/civic/customer gates in section 6; those gates
-- do not restrict an ordinary building sale unless its declaration says so.

INSERT OR IGNORE INTO BuildingModifiers
        (   BuildingType,                            ModifierId   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'MOD_CSC_APOTHECARIES_ALCHEMIST_SUPPLIED_PROPERTY'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_ATTACH_CAMPUS'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE_ATTACH_CUSTOMER'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP_ATTACH_CUSTOMER'   );

INSERT INTO BuildingModifiers
        (   BuildingType,                             ModifierId   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_HERBALIST',    'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_ATTACH_HOLY_SITE'   ),
        (   'BUILDING_CSC_APOTHECARIES_HERBALIST',    'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH_ATTACH_HOLY_SITE'   ),
        (   'BUILDING_CSC_APOTHECARIES_HERBALIST',    'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP_ATTACH_HOLY_SITE'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'MOD_CSC_APOTHECARIES_APOTHECARY_SUPPLIED_PROPERTY'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_ATTACH_ENCAMPMENT'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'MOD_CSC_APOTHECARIES_SURGEON_HEALING_ATTACH_ENCAMPMENT'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'MOD_CSC_APOTHECARIES_SURGEON_GPP_ATTACH_ENCAMPMENT'   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_QuarterFlowBuildings
----------------------------------------------------------------------------------------------------------------------------

-- Declare the exact building for each producer stage. Gameplay-derived readers,
-- AI and flow presentation reuse these stage identities.

INSERT OR IGNORE INTO CSC_QuarterFlowBuildings
        (   QuarterKey,       Stage,   BuildingType   )
VALUES  (   'APOTHECARIES',   2,       'BUILDING_CSC_APOTHECARIES_HERBALIST'   ),
        (   'APOTHECARIES',   3,       'BUILDING_CSC_APOTHECARIES_APOTHECARY'   ),
        (   'APOTHECARIES',   4,       'BUILDING_CSC_APOTHECARIES_ALCHEMIST'   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_MaterialTransactions
----------------------------------------------------------------------------------------------------------------------------

-- Identify the producer and the Base/Spec class it purchases. Stage 2 buys Base;
-- Stage 4 buys Spec. Payout legs below state the direction and yield explicitly.

INSERT INTO CSC_MaterialTransactions
        (   TransactionId,                       QuarterKey,       ProducerBuildingType,                    MaterialClass   )
VALUES
-- Stage 2
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'APOTHECARIES',   'BUILDING_CSC_APOTHECARIES_HERBALIST',   'CLASS_CSC_APOTHECARIES_BASE'   ),
-- Stage 4
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'APOTHECARIES',   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',   'CLASS_CSC_APOTHECARIES_SPEC'   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_MaterialTransactionYields
----------------------------------------------------------------------------------------------------------------------------

-- PRODUCER is income paid to the Quarter building; IMPROVEMENT is the supplier
-- return. Amounts are per qualifying exchange. Core declares non-Gold legs;
-- Gold adds its own legs, and M&C adds only its conditional delta.

INSERT INTO CSC_MaterialTransactionYields
    (
        TransactionId,
        LegKey,
        Recipient,
        YieldType,
        Amount,
        ImprovementScope,
        ImprovementType
    )
VALUES
-- Stage 2
    (
        'CSC_APOTHECARIES_HERBALIST_BASE',
        'INPUT_ORDINARY',
        'PRODUCER',
        'YIELD_SCIENCE',
        1,
        'REGISTERED_INPUT',
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_BASE',
        'RETURN_PRODUCTION_ORDINARY',
        'IMPROVEMENT',
        'YIELD_PRODUCTION',
        1,
        'ANY_PLAYER_IMPROVEMENT',
        NULL
    ),
-- Stage 4
    (
        'CSC_APOTHECARIES_ALCHEMIST_SPEC',
        'INPUT_ORDINARY',
        'PRODUCER',
        'YIELD_SCIENCE',
        1,
        'REGISTERED_INPUT',
        NULL
    ),
    (
        'CSC_APOTHECARIES_ALCHEMIST_SPEC',
        'RETURN_PRODUCTION_ORDINARY',
        'IMPROVEMENT',
        'YIELD_PRODUCTION',
        1,
        'ANY_PLAYER_IMPROVEMENT',
        NULL
    );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_BuildingTransactions
----------------------------------------------------------------------------------------------------------------------------

-- One batch owns partner families, geometry and quantity across all three stages.
-- SAME_CITY is an upstream/downstream exchange; ADJACENT_OWNED allows adjacent
-- sites in different cities of the same player. PARTNER_POPULATION scales with
-- the customer city. PARTNER_POPULATION_STEPS uses whole PopulationStep groups,
-- rounded for each customer before summing. PartnerDistrictMustFunction preserves
-- the authored district-pillage distinction.

INSERT INTO CSC_BuildingTransactions
    (
        TransactionId,
        QuarterKey,
        SourceBuildingType,
        PartnerBuildingType,
        SpatialRule,
        QuantityKind,
        QuantityAmount,
        PopulationStep,
        PartnerDistrictMustFunction,
        SellerPopulationProperty
    )
VALUES
-- Stage 2
    (
        'CSC_APOTHECARIES_HERBALIST_SHRINE',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_HERBALIST',
        'BUILDING_SHRINE',
        'ADJACENT_OWNED',
        'FIXED',
        1,
        NULL,
        0,
        NULL
    ),
-- Stage 3
    (
        'CSC_APOTHECARIES_APOTHECARY_MARKET',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_APOTHECARY',
        'BUILDING_MARKET',
        'ADJACENT_OWNED',
        'PARTNER_POPULATION',
        0.101,
        NULL,
        0,
        'CSC_APOTHECARIES_STAGE_3_CUSTOMER_POP'
    ),
    (
        'CSC_APOTHECARIES_APOTHECARY_ARMORY',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_APOTHECARY',
        'BUILDING_ARMORY',
        'ADJACENT_OWNED',
        'PARTNER_POPULATION',
        0.101,
        NULL,
        0,
        'CSC_APOTHECARIES_STAGE_3_CUSTOMER_POP'
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_APOTHECARY',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_HERBALIST',
        'BUILDING_CSC_APOTHECARIES_APOTHECARY',
        'SAME_CITY',
        'FIXED',
        1,
        NULL,
        0,
        NULL
    ),
-- Stage 4
    (
        'CSC_APOTHECARIES_ALCHEMIST_UNIVERSITY',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_ALCHEMIST',
        'BUILDING_UNIVERSITY',
        'ADJACENT_OWNED',
        'PARTNER_POPULATION_STEPS',
        1,
        5,
        1,
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_ALCHEMIST',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_HERBALIST',
        'BUILDING_CSC_APOTHECARIES_ALCHEMIST',
        'SAME_CITY',
        'FIXED',
        1,
        NULL,
        0,
        NULL
    );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_BuildingTransactionYields
----------------------------------------------------------------------------------------------------------------------------

-- SOURCE receives producer-side income; PARTNER receives the reciprocal
-- customer/upstream benefit. AmountPerUnit multiplies the transaction quantity.
-- AmountProperty names the shared Lua amount, not a second independent exchange.
-- Gold appends legs to these same identities in the companion file.

INSERT INTO CSC_BuildingTransactionYields
        (   TransactionId,                                              LegKey,                Recipient,   YieldType,            AmountPerUnit,   AmountProperty   )
VALUES
-- Stage 2
        (   'CSC_APOTHECARIES_HERBALIST_SHRINE',                        'PARTNER_RETURN',      'PARTNER',   'YIELD_FAITH',        1,               NULL   ),
        (   'CSC_APOTHECARIES_HERBALIST_SHRINE',                        'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               NULL   ),
-- Stage 3
        (   'CSC_APOTHECARIES_APOTHECARY_MARKET',                       'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               'CSC_APOTHECARIES_STAGE_3_CUSTOMER_RETURN_AMOUNT_Q8'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_MARKET',                       'PARTNER_RETURN',      'PARTNER',   'YIELD_SCIENCE',      1,               'CSC_APOTHECARIES_STAGE_3_MARKET_SCIENCE_AMOUNT_Q8'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_ARMORY',                       'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               'CSC_APOTHECARIES_STAGE_3_CUSTOMER_RETURN_AMOUNT_Q8'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_ARMORY',                       'PARTNER_RETURN',      'PARTNER',   'YIELD_SCIENCE',      1,               'CSC_APOTHECARIES_STAGE_3_ARMORY_SCIENCE_AMOUNT_Q8'   ),
        (   'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_APOTHECARY',   'PARTNER_RETURN',      'PARTNER',   'YIELD_SCIENCE',      1,               NULL   ),
        (   'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_APOTHECARY',   'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               NULL   ),
-- Stage 4
        (   'CSC_APOTHECARIES_ALCHEMIST_UNIVERSITY',                    'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               'CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_UNIVERSITY',                    'PARTNER_RETURN',      'PARTNER',   'YIELD_SCIENCE',      1,               'CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN'   ),
        (   'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_ALCHEMIST',    'PARTNER_RETURN',      'PARTNER',   'YIELD_SCIENCE',      1,               NULL   ),
        (   'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_ALCHEMIST',    'SOURCE_PRODUCTION',   'SOURCE',    'YIELD_PRODUCTION',   1,               NULL   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_TradeRouteChannels
----------------------------------------------------------------------------------------------------------------------------

-- Name supplied producers and the eligibility properties read by the route
-- scanner. These are ordinary goods-route channels, not Service grants.
-- Route payout identities are bound in section 6; the final shared route reader
-- publishes their effective native amounts after compatibility loading.

INSERT INTO CSC_TradeRouteChannels
    (
        ChannelId,
        QuarterKey,
        ProducerBuildingType,
        SupplyModifierId,
        RequireProducerBuilding,
        ImportField,
        ExportField,
        ImportProperty,
        ExportProperty
    )
VALUES
    (
        'APOTHECARIES_HERBS',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_HERBALIST',
        'MOD_CSC_APOTHECARIES_HERBALIST_SUPPLIED_PROPERTY',
        1,
        'ImportHerbsRoute',
        'ExportHerbsRoute',
        'CSC_APOTHECARIES_IMPORT_HERBS_ROUTE',
        'CSC_APOTHECARIES_EXPORT_HERBS_ROUTE'
    ),
    (
        'APOTHECARIES_APOTHECARY',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_APOTHECARY',
        'MOD_CSC_APOTHECARIES_APOTHECARY_SUPPLIED_PROPERTY',
        1,
        'ImportApothecaryRoute',
        'ExportApothecaryRoute',
        'CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',
        'CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE'
    ),
    (
        'APOTHECARIES_ALCHEMIST',
        'APOTHECARIES',
        'BUILDING_CSC_APOTHECARIES_ALCHEMIST',
        'MOD_CSC_APOTHECARIES_ALCHEMIST_SUPPLIED_PROPERTY',
        1,
        'ImportAlchemistRoute',
        'ExportAlchemistRoute',
        'CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',
        'CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE'
    );

--========================================================================================================================--
/*	6. PLUMBING */
--========================================================================================================================--

----------------------------------------------------------------------------------------------------------------------------
--	Bindings
----------------------------------------------------------------------------------------------------------------------------

-- Connect section 5's gameplay declarations to stable native modifier,
-- requirement and property identities. These rows contain implementation links;
-- change partners, quantities and payout terms in section 5 instead. Building/
-- material bindings feed the load-order-2500 compiler. Route bindings identify
-- retained native consumers to the final route reader; they add no extra payout.

INSERT INTO CSC_BuildingTransactionBindings
        (   TransactionId,                             LegKey,                ModifierPrefix,                                                          RequirementSetPrefix,                                               BindingKind   )
VALUES  (   'CSC_APOTHECARIES_APOTHECARY_MARKET',      'SOURCE_PRODUCTION',   'MOD_CSC_APOTHECARIES_CUSTOMER_RETURN_PROD_AMOUNT_BIT_',                 'REQSET_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_',              'CITY_RATE_BITS'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_MARKET',      'PARTNER_RETURN',      'MOD_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_',                     'REQSET_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_',             'CITY_RATE_BITS'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_ARMORY',      'SOURCE_PRODUCTION',   'MOD_CSC_APOTHECARIES_CUSTOMER_RETURN_PROD_AMOUNT_BIT_',                 'REQSET_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_',              'CITY_RATE_BITS'   ),
        (   'CSC_APOTHECARIES_APOTHECARY_ARMORY',      'PARTNER_RETURN',      'MOD_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_',                     'REQSET_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_',             'CITY_RATE_BITS'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_UNIVERSITY',   'SOURCE_PRODUCTION',   'MOD_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_PRODUCTION_BIT_',         'REQSET_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_',            'BUILDING_STACK_BITS'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_UNIVERSITY',   'PARTNER_RETURN',      'MOD_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_SCIENCE_BIT_',   'REQSET_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_',   'BUILDING_STACK_BITS'   );

INSERT INTO CSC_BuildingTransactionFixedBindings
    (
        TransactionId,
        LegKey,
        OwnerSide,
        RootModifierId,
        ChildModifierId,
        SubjectRequirementSetId,
        AdjacencyRequirementId,
        DistrictRequirementId,
        BuildingRequirementId
    )
VALUES
    (
        'CSC_APOTHECARIES_HERBALIST_SHRINE',
        'PARTNER_RETURN',
        'SOURCE',
        'MOD_CSC_APOTHECARIES_HERBALIST_ATTACH_HOLY_SITE_SHRINE',
        'MOD_CSC_APOTHECARIES_HERBALIST_FAITH_TO_SHRINE',
        'REQSET_CSC_APOTHECARIES_ADJ_HOLY_SITE_SHRINE',
        'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',
        'REQ_CSC_APOTHECARIES_DISTRICT_IS_HOLY_SITE',
        'REQ_CSC_APOTHECARIES_CITY_HAS_SHRINE'
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_SHRINE',
        'SOURCE_PRODUCTION',
        'PARTNER',
        'MOD_CSC_APOTHECARIES_SHRINE_ATTACH_QUARTER_PROD',
        'MOD_CSC_APOTHECARIES_SHRINE_PROD_TO_HERBALIST',
        'REQSET_CSC_ADJ_APOTHECARIES_QUARTER',
        'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',
        'REQ_CSC_APOTHECARIES_DISTRICT_IS_QUARTER',
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_APOTHECARY',
        'PARTNER_RETURN',
        'SOURCE',
        'MOD_CSC_APOTHECARIES_HERBALIST_SCIENCE_TO_APOTHECARY',
        'MOD_CSC_APOTHECARIES_HERBALIST_SCIENCE_TO_APOTHECARY',
        NULL,
        NULL,
        NULL,
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_APOTHECARY',
        'SOURCE_PRODUCTION',
        'PARTNER',
        'MOD_CSC_APOTHECARIES_APOTHECARY_PROD_TO_HERBALIST',
        'MOD_CSC_APOTHECARIES_APOTHECARY_PROD_TO_HERBALIST',
        NULL,
        NULL,
        NULL,
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_ALCHEMIST',
        'PARTNER_RETURN',
        'SOURCE',
        'MOD_CSC_APOTHECARIES_HERBALIST_SCIENCE_TO_ALCHEMIST',
        'MOD_CSC_APOTHECARIES_HERBALIST_SCIENCE_TO_ALCHEMIST',
        NULL,
        NULL,
        NULL,
        NULL
    ),
    (
        'CSC_APOTHECARIES_HERBALIST_CSC_APOTHECARIES_ALCHEMIST',
        'SOURCE_PRODUCTION',
        'PARTNER',
        'MOD_CSC_APOTHECARIES_ALCHEMIST_PROD_TO_HERBALIST',
        'MOD_CSC_APOTHECARIES_ALCHEMIST_PROD_TO_HERBALIST',
        NULL,
        NULL,
        NULL,
        NULL
    );

INSERT INTO CSC_MaterialTransactionBindings
        (   TransactionId,                       LegKey,                         RootModifierId,                                              ChildModifierId,                                           OwnerRequirementSetId,                     SubjectRequirementSetId   )
VALUES  (   'CSC_APOTHECARIES_HERBALIST_BASE',   'INPUT_ORDINARY',               'MOD_CSC_APOTHECARIES_BASE_IMPROVEMENT_ATTACH_QUARTER',      'MOD_CSC_APOTHECARIES_BASE_IMPROV_SCIENCE_TO_HERBALIST',   'REQSET_CSC_APOTHECARIES_PLOT_HAS_BASE',   'REQSET_CSC_ADJ_APOTHECARIES_QUARTER'   ),
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'RETURN_PRODUCTION_ORDINARY',   'MOD_CSC_APOTHECARIES_HERBALIST_ATTACH_ADJ_IMP_BASE_PROD',   'MOD_CSC_APOTHECARIES_PROD_TO_ADJ_BASE',                   NULL,                                      'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_BASE'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'INPUT_ORDINARY',               'MOD_CSC_APOTHECARIES_SPEC_IMPROVEMENT_ATTACH_QUARTER',      'MOD_CSC_APOTHECARIES_SPEC_SCIENCE_TO_ALCHEMIST',          'REQSET_CSC_APOTHECARIES_PLOT_HAS_SPEC',   'REQSET_CSC_ADJ_APOTHECARIES_QUARTER'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'RETURN_PRODUCTION_ORDINARY',   'MOD_CSC_APOTHECARIES_ALCHEMIST_ATTACH_ADJ_IMP_SPEC_PROD',   'MOD_CSC_APOTHECARIES_PROD_TO_ADJ_BASE',                   NULL,                                      'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_SPEC'   );

INSERT INTO CSC_MaterialTransactionGateBindings
        (   TransactionId,                       LegKey,                         RequirementSetId,                              RequirementId,                                   GateRole   )
VALUES  (   'CSC_APOTHECARIES_HERBALIST_BASE',   'INPUT_ORDINARY',               'REQSET_CSC_APOTHECARIES_PLOT_HAS_BASE',       'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE',   'MATERIAL_TAG'   ),
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'INPUT_ORDINARY',               'REQSET_CSC_ADJ_APOTHECARIES_QUARTER',         'REQ_CSC_APOTHECARIES_DISTRICT_IS_QUARTER',      'QUARTER_TYPE'   ),
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'INPUT_ORDINARY',               'REQSET_CSC_ADJ_APOTHECARIES_QUARTER',         'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',        'ADJACENCY'   ),
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'RETURN_PRODUCTION_ORDINARY',   'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_BASE',   'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',        'ADJACENCY'   ),
        (   'CSC_APOTHECARIES_HERBALIST_BASE',   'RETURN_PRODUCTION_ORDINARY',   'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_BASE',   'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE',   'MATERIAL_TAG'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'INPUT_ORDINARY',               'REQSET_CSC_APOTHECARIES_PLOT_HAS_SPEC',       'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_SPEC',   'MATERIAL_TAG'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'INPUT_ORDINARY',               'REQSET_CSC_ADJ_APOTHECARIES_QUARTER',         'REQ_CSC_APOTHECARIES_DISTRICT_IS_QUARTER',      'QUARTER_TYPE'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'INPUT_ORDINARY',               'REQSET_CSC_ADJ_APOTHECARIES_QUARTER',         'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',        'ADJACENCY'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'RETURN_PRODUCTION_ORDINARY',   'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_SPEC',   'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER',        'ADJACENCY'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST_SPEC',   'RETURN_PRODUCTION_ORDINARY',   'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_SPEC',   'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_SPEC',   'MATERIAL_TAG'   );

INSERT INTO CSC_TradeRoutePayoutBindings
        (   ChannelId,                   LegKey,                Recipient,       ModifierId   )
VALUES  (   'APOTHECARIES_HERBS',        'IMPORT_YIELD',        'ORIGIN',        'MOD_CSC_APOTHECARIES_HERBS_IMPORT_YIELD'   ),
        (   'APOTHECARIES_HERBS',        'EXPORT_PRODUCTION',   'DESTINATION',   'MOD_CSC_APOTHECARIES_HERBS_EXPORT_PRODUCTION'   ),
        (   'APOTHECARIES_APOTHECARY',   'IMPORT_YIELD',        'ORIGIN',        'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_SCIENCE'   ),
        (   'APOTHECARIES_APOTHECARY',   'IMPORT_AMENITY',      'ORIGIN',        'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_AMENITY'   ),
        (   'APOTHECARIES_APOTHECARY',   'EXPORT_PRODUCTION',   'DESTINATION',   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION'   ),
        (   'APOTHECARIES_ALCHEMIST',    'IMPORT_YIELD',        'ORIGIN',        'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_SCIENCE'   ),
        (   'APOTHECARIES_ALCHEMIST',    'IMPORT_AMENITY',      'ORIGIN',        'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_AMENITY'   ),
        (   'APOTHECARIES_ALCHEMIST',    'EXPORT_PRODUCTION',   'DESTINATION',   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION'   );

----------------------------------------------------------------------------------------------------------------------------
--	DistrictModifiers
----------------------------------------------------------------------------------------------------------------------------

-- Lua aggregates ordinary sales and routes before publishing city-center bits.
-- Attach each aggregate consumer once per receiving city, so multiple producers
-- do not multiply an already summed payment. Route bits use whole counts; Stage 3
-- amounts use Q8 rates, while Stage 4 uses whole per-customer population stacks.

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT 'DISTRICT_CITY_CENTER', 'MOD_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_PRODUCTION_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT 'DISTRICT_CITY_CENTER', 'MOD_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_SCIENCE_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT INTO DistrictModifiers
        (   DistrictType,             ModifierId   )
VALUES  (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_SCIENCE'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_AMENITY'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_CUSTOMER_RETURN_PROD_AMOUNT_BIT_1'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_SCIENCE'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_AMENITY'   ),
        (   'DISTRICT_CITY_CENTER',   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION'   );

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT  'DISTRICT_CITY_CENTER',       'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT  'DISTRICT_CITY_CENTER',       'MOD_CSC_APOTHECARIES_CUSTOMER_RETURN_PROD_AMOUNT_BIT_' || Bit
FROM CSC_Stage3RateBits
WHERE Bit > 1;

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT  'DISTRICT_CITY_CENTER',       'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT 'DISTRICT_CITY_CENTER', 'MOD_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

INSERT INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT 'DISTRICT_CITY_CENTER', 'MOD_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	Modifiers
----------------------------------------------------------------------------------------------------------------------------

-- Wrappers choose eligible recipients; leaves deliver the effect. Service
-- grants, active benefits, supplied properties and ordinary amount consumers keep
-- their separate identities. Generated ordinary exchange roots/leaves come from
-- the shared compiler and the bindings above.

-- The Surgeon contributes 10 HP to the receiving city property per adjacent
-- supplier. CSC_Surgeon.lua applies that total once per owner turn.
INSERT OR IGNORE INTO Modifiers
        (   ModifierId,                                                      ModifierType,                                            OwnerRequirementSetId,                             SubjectRequirementSetId   )
VALUES  (   'MOD_CSC_APOTHECARIES_ALCHEMIST_SUPPLIED_PROPERTY',              'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',                  'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',   NULL   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_GRANT',                    'MODIFIER_SINGLE_CITY_GRANT_BUILDING_IN_CITY_IGNORE',    NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_ATTACH_CAMPUS',            'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE',                   'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_MODIFIER',       NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE_ATTACH_CUSTOMER',   'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP',                       'MODIFIER_PLAYER_DISTRICT_ADJUST_GREAT_PERSON_POINTS',   NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP_ATTACH_CUSTOMER',       'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_SCIENCE',                 'MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE',              NULL,                                              'REQSET_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE_BIT_1'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_AMENITY',                 'MODIFIER_CSC_SINGLE_CITY_ADJUST_IMPORT_AMENITY',        NULL,                                              'REQSET_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE_BIT_1'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION',              'MODIFIER_BUILDING_YIELD_CHANGE',                        NULL,                                              'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_ATTACH_HOLY_SITE',         'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_HOLY_SITE_SHRINE'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_GRANT',                    'MODIFIER_SINGLE_CITY_GRANT_BUILDING_IN_CITY_IGNORE',    NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH_ATTACH_HOLY_SITE',    'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_HOLY_SITE_SHRINE'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH',                     'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_MODIFIER',       NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP_ATTACH_HOLY_SITE',      'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_HOLY_SITE_SHRINE'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP',                       'MODIFIER_PLAYER_DISTRICT_ADJUST_GREAT_PERSON_POINTS',   NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_APOTHECARY_SUPPLIED_PROPERTY',             'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',                  'REQSET_CSC_APOTHECARIES_STAGE_3_SUPPLY_PREREQ',   NULL   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_ATTACH_ENCAMPMENT',        'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_GRANT',                    'MODIFIER_SINGLE_CITY_GRANT_BUILDING_IN_CITY_IGNORE',    NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING_ATTACH_ENCAMPMENT',        'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING',                          'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',                  NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_GPP_ATTACH_ENCAMPMENT',            'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',         'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_GPP',                              'MODIFIER_PLAYER_DISTRICT_ADJUST_GREAT_PERSON_POINTS',   NULL,                                              NULL   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_SCIENCE',                'MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE',              NULL,                                              'REQSET_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE_BIT_1'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_AMENITY',                'MODIFIER_CSC_SINGLE_CITY_ADJUST_IMPORT_AMENITY',        NULL,                                              'REQSET_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE_BIT_1'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION',             'MODIFIER_BUILDING_YIELD_CHANGE',                        NULL,                                              'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1'   );

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_PRODUCTION_BIT_' || Bit, 'MODIFIER_BUILDING_YIELD_CHANGE', NULL, 'REQSET_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_SCIENCE_BIT_' || Bit, 'MODIFIER_BUILDING_YIELD_CHANGE', NULL, 'REQSET_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION_BIT_' || Bit,
	'MODIFIER_BUILDING_YIELD_CHANGE', NULL,
	'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_CUSTOMER_RETURN_PROD_AMOUNT_BIT_' || Bit,
	'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_PER_POPULATION', NULL,
	'REQSET_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION_BIT_' || Bit,
	'MODIFIER_BUILDING_YIELD_CHANGE', NULL,
	'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_PER_POPULATION', 'REQSET_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_PER_POPULATION', 'REQSET_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	ModifierArguments
----------------------------------------------------------------------------------------------------------------------------

-- Connect wrappers to leaves and supply yield, property or benefit parameters.
-- The shared compiler refreshes ordinary transaction amounts from section 5;
-- the bit consumers below implement the encoded amount.

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,                                                      Name,                     Value   )
VALUES  (   'MOD_CSC_APOTHECARIES_ALCHEMIST_SUPPLIED_PROPERTY',              'Key',                    'CSC_APOTHECARIES_ALCHEMIST_SUPPLIED'   ),
        (   'MOD_CSC_APOTHECARIES_ALCHEMIST_SUPPLIED_PROPERTY',              'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_GRANT',                    'BuildingType',           'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_ATTACH_CAMPUS',            'ModifierId',             'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_GRANT'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE',                   'YieldType',              'YIELD_SCIENCE'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE',                   'Amount',                 10   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE_ATTACH_CUSTOMER',   'ModifierId',             'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP',                       'GreatPersonClassType',   'GREAT_PERSON_CLASS_SCIENTIST'   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP',                       'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP_ATTACH_CUSTOMER',       'ModifierId',             'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_GPP'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_SCIENCE',                 'YieldType',              'YIELD_SCIENCE'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_SCIENCE',                 'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_ALCHEMIST_AMENITY',                 'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION',              'BuildingType',           'BUILDING_CSC_APOTHECARIES_ALCHEMIST'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION',              'YieldType',              'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION',              'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_ATTACH_HOLY_SITE',         'ModifierId',             'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_GRANT'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_GRANT',                    'BuildingType',           'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH_ATTACH_HOLY_SITE',    'ModifierId',             'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH',                     'YieldType',              'YIELD_FAITH'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH',                     'Amount',                 10   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP_ATTACH_HOLY_SITE',      'ModifierId',             'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP',                       'GreatPersonClassType',   'GREAT_PERSON_CLASS_PROPHET'   ),
        (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_GPP',                       'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_APOTHECARY_SUPPLIED_PROPERTY',             'Key',                    'CSC_APOTHECARIES_APOTHECARY_SUPPLIED'   ),
        (   'MOD_CSC_APOTHECARIES_APOTHECARY_SUPPLIED_PROPERTY',             'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_ATTACH_ENCAMPMENT',        'ModifierId',             'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_GRANT'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_GRANT',                    'BuildingType',           'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING_ATTACH_ENCAMPMENT',        'ModifierId',             'MOD_CSC_APOTHECARIES_SURGEON_HEALING'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING',                          'Key',                    'CSC_APOTHECARIES_SURGEON_HEALING'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING',                          'Amount',                 10   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_GPP_ATTACH_ENCAMPMENT',            'ModifierId',             'MOD_CSC_APOTHECARIES_SURGEON_GPP'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_GPP',                              'GreatPersonClassType',   'GREAT_PERSON_CLASS_GENERAL'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_GPP',                              'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_SCIENCE',                'YieldType',              'YIELD_SCIENCE'   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_SCIENCE',                'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_IMPORT_APOTHECARY_AMENITY',                'Amount',                 1   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION',             'BuildingType',           'BUILDING_CSC_APOTHECARIES_APOTHECARY'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION',             'YieldType',              'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION',             'Amount',                 1   );

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION_BIT_' || Bit, 'BuildingType', 'BUILDING_CSC_APOTHECARIES_ALCHEMIST'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION_BIT_' || Bit, 'YieldType', 'YIELD_PRODUCTION'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_ALCHEMIST_PRODUCTION_BIT_' || Bit, 'Amount', Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION_BIT_' || Bit, 'BuildingType', 'BUILDING_CSC_APOTHECARIES_APOTHECARY'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION_BIT_' || Bit, 'YieldType', 'YIELD_PRODUCTION'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_EXPORT_APOTHECARY_PRODUCTION_BIT_' || Bit, 'Amount', Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

----------------------------------------------------------------------------------------------------------------------------
--	RequirementSets
----------------------------------------------------------------------------------------------------------------------------

-- Name the AND/OR gates referenced by native effects. Service gates combine
-- their unlock, functioning supplier/producer and appropriate customer conditions.
-- Ordinary transaction eligibility remains distinct from Service prerequisites.

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,                                          RequirementSetType   )
VALUES  (   'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ',         'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',          'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1',    'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_MARKET',                      'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ARMORY',                      'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_SUPPLY_PREREQ',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY',           'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',         'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1',   'REQUIREMENTSET_TEST_ALL'   );

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL' FROM CSC_Stage3RateBits;

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL' FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	RequirementSetRequirements
----------------------------------------------------------------------------------------------------------------------------

-- Compose each named gate from its requirement IDs. Bit gates select one
-- published amount bit; Service gates preserve full gameplay eligibility.

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,                                          RequirementId   )
VALUES  (   'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',           'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',           'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY',           'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY',           'REQ_CSC_APOTHECARIES_DISTRICT_IS_CAMPUS'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY',           'REQ_CSC_APOTHECARIES_CITY_HAS_UNIVERSITY'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ',         'REQ_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ',         'REQ_CSC_APOTHECARIES_PLAYER_HAS_CHEMISTRY'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',          'REQ_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE'   ),
        (   'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1',    'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_PLAYER_HAS_MYSTICISM'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_MARKET',                      'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_MARKET',                      'REQ_CSC_APOTHECARIES_DISTRICT_IS_COMMERCIAL_HUB'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_MARKET',                      'REQ_CSC_APOTHECARIES_CITY_HAS_MARKET'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ARMORY',                      'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ARMORY',                      'REQ_CSC_APOTHECARIES_DISTRICT_IS_ENCAMPMENT'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ARMORY',                      'REQ_CSC_APOTHECARIES_CITY_HAS_ARMORY'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_SUPPLY_PREREQ',           'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_PLAYER_HAS_GUNPOWDER'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',           'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY',           'REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY',           'REQ_CSC_APOTHECARIES_DISTRICT_IS_ENCAMPMENT'   ),
        (   'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY',           'REQ_CSC_APOTHECARIES_CITY_HAS_ARMORY'   ),
        (   'REQSET_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',         'REQ_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE'   ),
        (   'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1',   'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1'   );

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit, 'REQ_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit, 'REQ_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit,
	'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit,
	'REQ_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit,
	'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQ_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQ_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	Requirements
----------------------------------------------------------------------------------------------------------------------------

-- Declare the native test and inversion for each condition. Ownership,
-- adjacency, building, supply and unlock tests are parameterized below.

INSERT OR IGNORE INTO Requirements
        (   RequirementId,                                             RequirementType,                            Inverse   )
VALUES  (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC',         'REQUIREMENT_COLLECTION_COUNT_ATLEAST',     0   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_CHEMISTRY',               'REQUIREMENT_PLAYER_HAS_TECHNOLOGY',        0   ),
        (   'REQ_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',              'REQUIREMENT_REQUIREMENTSET_IS_MET',        0   ),
        (   'REQ_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ',            'REQUIREMENT_REQUIREMENTSET_IS_MET',        0   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_CAMPUS',                 'REQUIREMENT_PLOT_DISTRICT_TYPE_MATCHES',   0   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_UNIVERSITY',                'REQUIREMENT_CITY_HAS_BUILDING',            0   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER',   'REQUIREMENT_COLLECTION_COUNT_ATLEAST',     0   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',             'REQUIREMENT_PLOT_PROPERTY_MATCHES',        0   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1',       'REQUIREMENT_PLOT_PROPERTY_MATCHES',        0   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_MYSTICISM',               'REQUIREMENT_PLAYER_HAS_CIVIC',             0   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE',         'REQUIREMENT_COLLECTION_COUNT_ATLEAST',     0   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER',   'REQUIREMENT_COLLECTION_COUNT_ATLEAST',     0   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_COMMERCIAL_HUB',         'REQUIREMENT_PLOT_DISTRICT_TYPE_MATCHES',   0   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_ENCAMPMENT',             'REQUIREMENT_PLOT_DISTRICT_TYPE_MATCHES',   0   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_MARKET',                    'REQUIREMENT_CITY_HAS_BUILDING',            0   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_ARMORY',                    'REQUIREMENT_CITY_HAS_BUILDING',            0   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_GUNPOWDER',               'REQUIREMENT_PLAYER_HAS_TECHNOLOGY',        0   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER',   'REQUIREMENT_COLLECTION_COUNT_ATLEAST',     0   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',            'REQUIREMENT_PLOT_PROPERTY_MATCHES',        0   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1',      'REQUIREMENT_PLOT_PROPERTY_MATCHES',        0   );

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT 'REQ_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT 'REQ_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_Stage3RateBits;

INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT 'REQ_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	RequirementArguments
----------------------------------------------------------------------------------------------------------------------------

-- Supply exact classes, building/district types, technologies/civics and property
-- thresholds for the tests above. This is the detailed wiring behind the readable
-- building/transaction declarations, not another source of economic terms.

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,                                             Name,                  Value   )
VALUES  (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC',         'CollectionType',      'COLLECTION_PLAYER_IMPROVEMENTS'   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC',         'Count',               1   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC',         'RequirementSetId',    'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_SPEC'   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_CHEMISTRY',               'TechnologyType',      'TECH_CHEMISTRY'   ),
        (   'REQ_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ',              'RequirementSetId',    'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ'   ),
        (   'REQ_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ',            'RequirementSetId',    'REQSET_CSC_APOTHECARIES_STAGE_4_PRODUCER_PREREQ'   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_CAMPUS',                 'DistrictType',        'DISTRICT_CAMPUS'   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_UNIVERSITY',                'BuildingType',        'BUILDING_UNIVERSITY'   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_UNIVERSITY',                'MustBeFunctioning',   1   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER',   'CollectionType',      'COLLECTION_PLAYER_DISTRICTS'   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER',   'Count',               1   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER',   'RequirementSetId',    'REQSET_CSC_APOTHECARIES_ADJ_CAMPUS_UNIVERSITY'   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',             'PropertyName',        'CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE'   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_ALCHEMIST_ROUTE',             'PropertyMinimum',     1   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1',       'PropertyName',        'CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1'   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_1',       'PropertyMinimum',     1   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_MYSTICISM',               'CivicType',           'CIVIC_MYSTICISM'   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE',         'CollectionType',      'COLLECTION_PLAYER_IMPROVEMENTS'   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE',         'Count',               1   ),
        (   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE',         'RequirementSetId',    'REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_BASE'   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER',   'CollectionType',      'COLLECTION_PLAYER_DISTRICTS'   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER',   'Count',               1   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER',   'RequirementSetId',    'REQSET_CSC_APOTHECARIES_ADJ_HOLY_SITE_SHRINE'   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_COMMERCIAL_HUB',         'DistrictType',        'DISTRICT_COMMERCIAL_HUB'   ),
        (   'REQ_CSC_APOTHECARIES_DISTRICT_IS_ENCAMPMENT',             'DistrictType',        'DISTRICT_ENCAMPMENT'   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_MARKET',                    'BuildingType',        'BUILDING_MARKET'   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_MARKET',                    'MustBeFunctioning',   1   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_ARMORY',                    'BuildingType',        'BUILDING_ARMORY'   ),
        (   'REQ_CSC_APOTHECARIES_CITY_HAS_ARMORY',                    'MustBeFunctioning',   1   ),
        (   'REQ_CSC_APOTHECARIES_PLAYER_HAS_GUNPOWDER',               'TechnologyType',      'TECH_GUNPOWDER'   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER',   'CollectionType',      'COLLECTION_PLAYER_DISTRICTS'   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER',   'Count',               1   ),
        (   'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER',   'RequirementSetId',    'REQSET_CSC_APOTHECARIES_ADJ_ENCAMPMENT_ARMORY'   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',            'PropertyName',        'CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE'   ),
        (   'REQ_CSC_APOTHECARIES_IMPORT_APOTHECARY_ROUTE',            'PropertyMinimum',     1   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1',      'PropertyName',        'CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1'   ),
        (   'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_1',      'PropertyMinimum',     1   );

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit, 'PropertyName', 'CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_ALCHEMIST_RETURN_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit, 'PropertyName', 'CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_SCIENCE_RETURN_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_Stage4StackBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit, 'PropertyName',
	'CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_ALCHEMIST_ROUTE_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit, 'PropertyName',
	'CSC_APOTHECARIES_STAGE_3_CUSTOMER_RETURN_AMOUNT_Q8_BIT_' || Bit
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_CUSTOMER_RETURN_AMOUNT_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_Stage3RateBits;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit, 'PropertyName',
	'CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_RouteStackBits
WHERE Bit > 1;

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'PropertyName', 'CSC_APOTHECARIES_STAGE_3_MARKET_SCIENCE_AMOUNT_Q8_BIT_' || Bit FROM CSC_Stage3RateBits;

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_MARKET_CUSTOMER_SCIENCE_BIT_' || Bit, 'PropertyMinimum', 1 FROM CSC_Stage3RateBits;

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'PropertyName', 'CSC_APOTHECARIES_STAGE_3_ARMORY_SCIENCE_AMOUNT_Q8_BIT_' || Bit FROM CSC_Stage3RateBits;

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_ARMORY_CUSTOMER_SCIENCE_BIT_' || Bit, 'PropertyMinimum', 1 FROM CSC_Stage3RateBits;

----------------------------------------------------------------------------------------------------------------------------
--	RouteImports
----------------------------------------------------------------------------------------------------------------------------

-- Expand the existing origin-side consumers for whole route counts. The route
-- scanner publishes bits; base +1 consumers and these 2/4/8/16 consumers pay the
-- same total without multiplying by producer count. Keep temporary channel/effect
-- setup, all dependent SELECTs and teardown together.

CREATE TEMP TABLE CSC_ApothecariesImportChannels (Channel TEXT PRIMARY KEY);

INSERT INTO CSC_ApothecariesImportChannels
        (   Channel   )
VALUES  (   'APOTHECARY'   ),
        (   'ALCHEMIST'   );

CREATE TEMP TABLE CSC_ApothecariesImportEffects (Effect TEXT PRIMARY KEY, ModifierType TEXT);

INSERT INTO CSC_ApothecariesImportEffects
        (   Effect,      ModifierType   )
VALUES  (   'SCIENCE',   'MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE'   ),
        (   'AMENITY',   'MODIFIER_CSC_SINGLE_CITY_ADJUST_IMPORT_AMENITY'   );

INSERT OR IGNORE INTO DistrictModifiers
        (   DistrictType,   ModifierId   )
SELECT 'DISTRICT_CITY_CENTER', 'MOD_CSC_APOTHECARIES_IMPORT_' || Channel || '_' || Effect || '_BIT_' || Bit
FROM CSC_ApothecariesImportChannels CROSS JOIN CSC_ApothecariesImportEffects CROSS JOIN CSC_RouteStackBits;

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_APOTHECARIES_IMPORT_' || Channel || '_' || Effect || '_BIT_' || Bit,
       ModifierType, 'REQSET_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit
FROM CSC_ApothecariesImportChannels CROSS JOIN CSC_ApothecariesImportEffects CROSS JOIN CSC_RouteStackBits;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_IMPORT_' || Channel || '_' || Effect || '_BIT_' || Bit, 'Amount', Bit
FROM CSC_ApothecariesImportChannels CROSS JOIN CSC_ApothecariesImportEffects CROSS JOIN CSC_RouteStackBits;

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_APOTHECARIES_IMPORT_' || Channel || '_SCIENCE_BIT_' || Bit, 'YieldType', 'YIELD_SCIENCE'
FROM CSC_ApothecariesImportChannels CROSS JOIN CSC_RouteStackBits;

INSERT OR IGNORE INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT 'REQ_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit, 'REQUIREMENT_PLOT_PROPERTY_MATCHES'
FROM CSC_ApothecariesImportChannels CROSS JOIN (SELECT 1 AS Bit UNION ALL SELECT Bit FROM CSC_RouteStackBits);

INSERT OR IGNORE INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_ApothecariesImportChannels CROSS JOIN (SELECT 1 AS Bit UNION ALL SELECT Bit FROM CSC_RouteStackBits);

INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit,
       'REQ_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit
FROM CSC_ApothecariesImportChannels CROSS JOIN (SELECT 1 AS Bit UNION ALL SELECT Bit FROM CSC_RouteStackBits);

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit,
       'PropertyName', 'CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit
FROM CSC_ApothecariesImportChannels CROSS JOIN (SELECT 1 AS Bit UNION ALL SELECT Bit FROM CSC_RouteStackBits);

INSERT OR IGNORE INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_CSC_APOTHECARIES_IMPORT_' || Channel || '_ROUTE_BIT_' || Bit, 'PropertyMinimum', 1
FROM CSC_ApothecariesImportChannels CROSS JOIN (SELECT 1 AS Bit UNION ALL SELECT Bit FROM CSC_RouteStackBits);

DROP TABLE CSC_ApothecariesImportEffects;

DROP TABLE CSC_ApothecariesImportChannels;

--========================================================================================================================--
/*	7. UI AND ART */
--========================================================================================================================--

-- Score completion and concurrent Services separately. Interest 2 gives the
-- timeline a large illustration and leaves opening it to the player.
INSERT INTO Moments
    (
        MomentType,
        Name,
        Description,
        InstanceDescription,
        InterestLevel,
        EraScore,
        BackgroundTexture
    )
VALUES
    (
        'MOMENT_CSC_SPLENDID_APOTHECARIES',
        'LOC_MOMENT_CSC_SPLENDID_APOTHECARIES',
        'LOC_MOMENT_CSC_SPLENDID_APOTHECARIES_DESCRIPTION',
        'LOC_MOMENT_CSC_SPLENDID_APOTHECARIES_INSTANCE_DESCRIPTION',
        2,
        2,
        'Moment_CSC_SplendidApothecaries.dds'
    ),
    (
        'MOMENT_CSC_THRIVING_APOTHECARIES',
        'LOC_MOMENT_CSC_THRIVING_APOTHECARIES',
        'LOC_MOMENT_CSC_THRIVING_APOTHECARIES_DESCRIPTION',
        'LOC_MOMENT_CSC_THRIVING_APOTHECARIES_INSTANCE_DESCRIPTION',
        2,
        3,
        'Moment_CSC_ThrivingApothecaries.dds'
    );

INSERT INTO Notifications
        (   NotificationType,                           SeverityType,   Icon,                                        ExpiresEndOfTurn,   AutoNotify,   AutoActivate   )
VALUES  (   'NOTIFICATION_CSC_SPLENDID_APOTHECARIES',   'MID',          'ICON_NOTIFICATION_PRIDE_MOMENT_RECORDED',   1,                  0,            0   ),
        (   'NOTIFICATION_CSC_THRIVING_APOTHECARIES',   'MID',          'ICON_NOTIFICATION_PRIDE_MOMENT_RECORDED',   1,                  0,            0   );

----------------------------------------------------------------------------------------------------------------------------
--	PresentationText
----------------------------------------------------------------------------------------------------------------------------

-- Append CSC disclosures to customer buildings and unlock descriptions.
-- These updates affect presentation; the actual eligibility remains above.

UPDATE Buildings
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_2_EFFECT'
	ELSE '{' || Description || '}' || '[NEWLINE][NEWLINE]{LOC_CSC_APOTHECARIES_STAGE_2_EFFECT}'
END
WHERE BuildingType = 'BUILDING_SHRINE'
	OR BuildingType IN (SELECT CivUniqueBuildingType FROM BuildingReplaces WHERE ReplacesBuildingType = 'BUILDING_SHRINE');

UPDATE Buildings
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT'
	-- Other Quarters may have appended keys already. Nested braces render blank in Civ VI.
	WHEN Description GLOB '{*' THEN Description || '{LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT_APPEND}'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT_APPEND}'
END
WHERE BuildingType = 'BUILDING_MARKET'
	OR BuildingType IN (SELECT CivUniqueBuildingType FROM BuildingReplaces WHERE ReplacesBuildingType = 'BUILDING_MARKET');

UPDATE Buildings
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT_APPEND}'
END
WHERE BuildingType = 'BUILDING_ARMORY'
	OR BuildingType IN (SELECT CivUniqueBuildingType FROM BuildingReplaces WHERE ReplacesBuildingType = 'BUILDING_ARMORY');

UPDATE Buildings
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT_APPEND}'
END
WHERE BuildingType = 'BUILDING_UNIVERSITY' OR BuildingType IN (SELECT CivUniqueBuildingType FROM BuildingReplaces WHERE ReplacesBuildingType = 'BUILDING_UNIVERSITY');

UPDATE Technologies
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_4_TECH'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_4_TECH_APPEND}'
END
WHERE TechnologyType = 'TECH_CHEMISTRY';

UPDATE Civics
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_2_CIVIC'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_2_CIVIC_APPEND}'
END
WHERE CivicType = 'CIVIC_MYSTICISM';

UPDATE Technologies
SET Description = CASE
	WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_APOTHECARIES_STAGE_3_TECH'
	ELSE '{' || Description || '}' || '{LOC_CSC_APOTHECARIES_STAGE_3_TECH_APPEND}'
END
WHERE TechnologyType = 'TECH_GUNPOWDER';

----------------------------------------------------------------------------------------------------------------------------
--	Notifications
----------------------------------------------------------------------------------------------------------------------------

-- Configure the notification identities registered in section 1. Shared Lua
-- observes active benefit wrappers below to report gains, losses and changes.

INSERT OR IGNORE INTO Notifications
        (   NotificationType,                                   SeverityType,   ExpiresEndOfTurn,   AutoNotify   )
VALUES  (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_NEW',         'HIGH',         0,                  0   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_INCREASED',   'HIGH',         0,                  0   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_DECREASED',   'HIGH',         0,                  0   ),
        (   'NOTIFICATION_CSC_APOTHECARIES_EFFECT_REMOVED',     'HIGH',         0,                  0   );

----------------------------------------------------------------------------------------------------------------------------
--	CSC_AbilityAttachModifiers
----------------------------------------------------------------------------------------------------------------------------

-- Observe active benefit wrappers rather than hidden Service grants. The shared
-- notification/MCUIS system counts one primary effect per active supplier.

INSERT INTO CSC_AbilityAttachModifiers
        (   ModifierId,                                                     AbilityIcon,                                        AbilityIconTarget,                             NotificationQuarter   )
VALUES  (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH_ATTACH_HOLY_SITE',   'ICON_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',   'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',   'APOTHECARIES'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING_ATTACH_ENCAMPMENT',       'ICON_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',   'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',   'APOTHECARIES'   );

INSERT OR IGNORE INTO CSC_AbilityAttachModifiers
        (   ModifierId,                                                      AbilityIcon,                                        AbilityIconTarget,                             NotificationQuarter   )
VALUES  (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE_ATTACH_CUSTOMER',   'ICON_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',   'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',   'APOTHECARIES'   );

----------------------------------------------------------------------------------------------------------------------------
--	ModifierStrings
----------------------------------------------------------------------------------------------------------------------------

-- Associate benefit leaves with localized preview text. Terms and eligibility
-- stay in gameplay declarations and requirements, not in these strings.

INSERT INTO ModifierStrings
        (   ModifierId,                                     Context,     'Text'   )
VALUES  (   'MOD_CSC_APOTHECARIES_INCENSE_BEARER_FAITH',    'Preview',   'LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_SERVICE_GRANT',   'Preview',   'LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME'   ),
        (   'MOD_CSC_APOTHECARIES_SURGEON_HEALING',         'Preview',   'LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_SERVICE_GRANT',   'Preview',   'LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME'   );

INSERT OR IGNORE INTO ModifierStrings
        (   ModifierId,                                      Context,     Text   )
VALUES  (   'MOD_CSC_APOTHECARIES_PHARMACOLOGIST_SCIENCE',   'Preview',   'LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_SERVICE_GRANT',    'Preview',   'LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME'   );

----------------------------------------------------------------------------------------------------------------------------
--	ArtProperties
----------------------------------------------------------------------------------------------------------------------------

-- Reuse the complete Service gate to write an art source property.
-- CSC_ArtProperties.lua mirrors that result into binary art-selection flags;
-- it does not implement another material/civic/customer eligibility calculation.

INSERT OR IGNORE INTO Modifiers
        (   ModifierId,                                    ModifierType,                             OwnerRequirementSetId,                             SubjectRequirementSetId   )
VALUES  (   'MOD_CSC_APOTHECARIES_STAGE_2_ART_PROPERTY',   'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',   'REQSET_CSC_APOTHECARIES_STAGE_2_EFFECT_PREREQ',   NULL   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_ART_PROPERTY',   'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',   'REQSET_CSC_APOTHECARIES_STAGE_3_EFFECT_PREREQ',   NULL   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_ART_PROPERTY',   'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',   'REQSET_CSC_APOTHECARIES_STAGE_4_EFFECT_PREREQ',   NULL   );

INSERT OR IGNORE INTO ModifierArguments
        (   ModifierId,                                    Name,       Value   )
VALUES  (   'MOD_CSC_APOTHECARIES_STAGE_2_ART_PROPERTY',   'Key',      'CSC_APOTHECARIES_STAGE_2_EFFECT_FAITH'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_2_ART_PROPERTY',   'Amount',   1   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_ART_PROPERTY',   'Key',      'CSC_APOTHECARIES_STAGE_3_EFFECT_HEALING'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_3_ART_PROPERTY',   'Amount',   1   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_ART_PROPERTY',   'Key',      'CSC_APOTHECARIES_STAGE_4_EFFECT_SCIENCE'   ),
        (   'MOD_CSC_APOTHECARIES_STAGE_4_ART_PROPERTY',   'Amount',   1   );

INSERT OR IGNORE INTO BuildingModifiers
        (   BuildingType,                             ModifierId   )
VALUES  (   'BUILDING_CSC_APOTHECARIES_HERBALIST',    'MOD_CSC_APOTHECARIES_STAGE_2_ART_PROPERTY'   ),
        (   'BUILDING_CSC_APOTHECARIES_APOTHECARY',   'MOD_CSC_APOTHECARIES_STAGE_3_ART_PROPERTY'   ),
        (   'BUILDING_CSC_APOTHECARIES_ALCHEMIST',    'MOD_CSC_APOTHECARIES_STAGE_4_ART_PROPERTY'   );
