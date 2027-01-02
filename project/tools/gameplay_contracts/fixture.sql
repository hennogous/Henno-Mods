-- Small inputs representing the game before CSC actions run. Use the same
-- tables for all five features, so duplicated IDs fail during integration.
CREATE TABLE Types(Type PRIMARY KEY, Kind);
CREATE TABLE Buildings(BuildingType PRIMARY KEY, PrereqCivic, PrereqTech, Description,
    Name, PrereqDistrict, Cost, InternalOnly, CitizenSlots, AdvisorType);
CREATE TABLE Building_CitizenYieldChanges(BuildingType, YieldType, YieldChange, PRIMARY KEY(BuildingType, YieldType));
CREATE TABLE Buildings_XP2(BuildingType PRIMARY KEY, Pillage);
CREATE TABLE CivilopediaPageExcludes(SectionId, PageId, PRIMARY KEY(SectionId, PageId));
CREATE TABLE Districts(DistrictType PRIMARY KEY);
CREATE TABLE BuildingModifiers(BuildingType, ModifierId, PRIMARY KEY(BuildingType, ModifierId));
CREATE TABLE DistrictModifiers(DistrictType, ModifierId);
CREATE TABLE Modifiers(ModifierId PRIMARY KEY, ModifierType, OwnerRequirementSetId, SubjectRequirementSetId, RunOnce, Permanent);
CREATE TABLE ModifierArguments(ModifierId, Name, Value, PRIMARY KEY(ModifierId, Name));
CREATE TABLE Requirements(RequirementId PRIMARY KEY, RequirementType);
CREATE TABLE RequirementArguments(RequirementId, Name, Value, PRIMARY KEY(RequirementId, Name));
CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY, RequirementSetType);
CREATE TABLE RequirementSetRequirements(RequirementSetId, RequirementId, PRIMARY KEY(RequirementSetId, RequirementId));
CREATE TABLE Beliefs(BeliefType PRIMARY KEY, Name, Description, BeliefClassType);
CREATE TABLE BeliefModifiers(BeliefType, ModifierId);
CREATE TABLE Policies(PolicyType PRIMARY KEY, Name, Description, PrereqCivic, PrereqTech, GovernmentSlotType);
CREATE TABLE Units(UnitType PRIMARY KEY, Domain, FormationClass, CanTrain);
INSERT INTO Units VALUES ('UNIT_WARRIOR','DOMAIN_LAND','FORMATION_CLASS_LAND_COMBAT',1),
    ('UNIT_BUILDER','DOMAIN_LAND','FORMATION_CLASS_CIVILIAN',1),
    ('UNIT_GALLEY','DOMAIN_SEA','FORMATION_CLASS_NAVAL',1);
CREATE TABLE CSC_QuarterFlowBuildings(QuarterKey,Stage,BuildingType);
CREATE TABLE CSC_Stage3CustomerTransactions(SellerReturnAmountProperty);
INSERT INTO CSC_Stage3CustomerTransactions VALUES ('CSC_BAKERS_MARKET'),('CSC_TAILORS_CUSTOMER'),('CSC_TAILORS_CUSTOMER');
CREATE TABLE CSC_MaterialTransactions(TransactionId,ProducerBuildingType);
CREATE TABLE CSC_MaterialTransactionBindings(TransactionId,LegKey,SubjectRequirementSetId,RootModifierId,ChildModifierId);
CREATE TABLE CSC_MaterialTransactionYields(TransactionId,LegKey,YieldType,Recipient);
CREATE TABLE GovernorPromotionModifiers(GovernorPromotionType,ModifierId);
-- The standard domestic bonus is independent of both Growth and flour.
INSERT INTO GovernorPromotionModifiers VALUES
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_SURPLUS_LOGISTICS','SURPLUS_LOGISTICS_EXTRA_GROWTH'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_SURPLUS_LOGISTICS','SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD');
INSERT INTO ModifierArguments VALUES
    ('SURPLUS_LOGISTICS_EXTRA_GROWTH','Amount',20),
    ('SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD','Amount',2),
    ('SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD','YieldType','YIELD_FOOD'),
    ('SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD','Domestic',1);
-- Seed the GS attachments so a missing replacement leaves a detectable bonus.
INSERT INTO GovernorPromotionModifiers VALUES
    ('GOVERNOR_PROMOTION_ZONING_COMMISSIONER','ZONING_COMMISSIONER_FASTER_DISTRICT_CONSTRUCTION'),
    ('GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR','TAX_COLLECTOR_ADJUST_CITIZEN_GPT'),
    ('GOVERNOR_PROMOTION_MERCHANT_RENEWABLE_ENERGY','RENEWABLE_ENERGY_IMPROVEMENT_BUILDING_GOLD'),
    ('GOVERNOR_PROMOTION_MERCHANT_RENEWABLE_ENERGY','RENEWABLE_ENERGY_IMPROVEMENT_PLOTS_GOLD'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST','INDUSTRIALIST_RESOURCE_POWER_PROVIDED'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST','INDUSTRIALIST_COAL_POWER_PLANT_PRODUCTION'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST','INDUSTRIALIST_OIL_POWER_PLANT_PRODUCTION'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST','INDUSTRIALIST_NUCLEAR_POWER_PLANT_PRODUCTION');
INSERT INTO GovernorPromotionModifiers
SELECT 'GOVERNOR_PROMOTION_MERCHANT_CURATOR','CURATOR_DOUBLE_' || object || '_TOURISM'
FROM (SELECT 'MUSIC' object UNION SELECT 'WRITING' UNION SELECT 'LANDSCAPE'
      UNION SELECT 'PORTRAIT' UNION SELECT 'SCULPTURE' UNION SELECT 'RELIGIOUS');
CREATE TABLE ImprovementModifiers(ImprovementType,ModifierId);
INSERT INTO BuildingModifiers VALUES
    ('BUILDING_HYDROELECTRIC_DAM','MERCHANT_RENEWABLE_ENERGY_HYDROELECTRIC_DAM_FREE_POWER');
INSERT INTO ImprovementModifiers VALUES
    ('IMPROVEMENT_SOLAR_FARM','MERCHANT_RENEWABLE_ENERGY_SOLAR_FARM_GENERATE_POWER'),
    ('IMPROVEMENT_WIND_FARM','MERCHANT_RENEWABLE_ENERGY_WIND_FARM_GENERATE_POWER'),
    ('IMPROVEMENT_OFFSHORE_WIND_FARM','MERCHANT_RENEWABLE_ENERGY_OFFSHORE_WIND_FARM_GENERATE_POWER'),
    ('IMPROVEMENT_GEOTHERMAL_PLANT','MERCHANT_RENEWABLE_ENERGY_GEOTHERMAL_GENERATE_POWER');
CREATE TABLE TraitModifiers(TraitType,ModifierId);
INSERT INTO CSC_MaterialTransactionYields VALUES
    ('GRAIN','INPUT_ORDINARY','YIELD_FOOD','PRODUCER'),('FIBRE','INPUT_ORDINARY','YIELD_CULTURE','PRODUCER'),
    ('HERBS','INPUT_ORDINARY','YIELD_SCIENCE','PRODUCER'),('SPEC','INPUT_ORDINARY','YIELD_FOOD','PRODUCER');
INSERT INTO CSC_QuarterFlowBuildings VALUES
    ('BAKERS',2,'MILL'), ('TAILORS',2,'WORKSHOP'), ('APOTHECARIES',2,'HERBALIST'), ('BAKERS',4,'CAFE');
INSERT INTO CSC_MaterialTransactions VALUES
    ('GRAIN','MILL'), ('FIBRE','WORKSHOP'), ('HERBS','HERBALIST'), ('SPEC','CAFE');
INSERT INTO CSC_MaterialTransactionBindings(TransactionId,LegKey,SubjectRequirementSetId)
SELECT TransactionId, 'RETURN_PRODUCTION_ORDINARY', TransactionId || '_REQ' FROM CSC_MaterialTransactions;
INSERT INTO CSC_MaterialTransactionBindings(TransactionId,LegKey,SubjectRequirementSetId) VALUES ('GRAIN','RETURN_PRODUCTION_INDUSTRY','GRAIN_REQ');
-- Material transactions originate at buildings. Rural Crafts originates
-- at the player. Exercise both shared and Quarter-specific adjacency IDs.
INSERT INTO Requirements VALUES
    ('REQ_CSC_PLOT_ADJ_TO_OWNER', 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER'),
    ('REQ_CSC_TAILORS_PLOT_ADJ_TO_OWNER', 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER'),
    ('REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER', 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER');
INSERT INTO Requirements
SELECT TransactionId || '_MATERIAL', 'REQUIREMENT_REQUIREMENTSET_IS_MET' FROM CSC_MaterialTransactions;
INSERT INTO RequirementSetRequirements
SELECT TransactionId || '_REQ', TransactionId || '_MATERIAL' FROM CSC_MaterialTransactions;
INSERT INTO RequirementSetRequirements VALUES
    ('GRAIN_REQ','REQ_CSC_PLOT_ADJ_TO_OWNER'),
    ('FIBRE_REQ','REQ_CSC_TAILORS_PLOT_ADJ_TO_OWNER'),
    ('HERBS_REQ','REQ_CSC_APOTHECARIES_PLOT_ADJ_TO_OWNER');
CREATE TABLE PolicyModifiers(PolicyType, ModifierId);
CREATE TABLE CSC_QuarterAdjacencyCards(RuleId PRIMARY KEY, PolicyType);
CREATE TABLE CSC_AdjacencyRules(ID PRIMARY KEY, DistrictType, ProvideType, ModifierOwner,
    AdjacencyType, MinRings, MaxRings, Rings, YieldType, YieldChange);
CREATE TABLE CSC_AdjacencyUnitSteps(ID PRIMARY KEY);
CREATE TABLE CSC_AdjacencyPolicyReturns(ID, PolicyType, YieldType, YieldChange, ReturnId, MaxCount);
CREATE TABLE CSC_AdjacencyBits(Bit);
CREATE TABLE Moments(MomentType PRIMARY KEY, Name, Description, InstanceDescription, InterestLevel, EraScore, BackgroundTexture);
CREATE TABLE Notifications(NotificationType PRIMARY KEY, SeverityType, Icon, ExpiresEndOfTurn, AutoNotify, AutoActivate);
CREATE TABLE GreatPersonIndividuals(GreatPersonIndividualType PRIMARY KEY, Name, GreatPersonClassType,
    EraType, Gender, ActionCharges, ActionRequiresOwnedTile, ActionRequiresCompletedDistrictType,
    ActionNameTextOverride, ActionEffectTextOverride, AreaHighlightRadius, ActionRequiresNoMilitaryUnit,
    ActionRequiresMissingBuildingType);
CREATE TABLE GreatPersonIndividualBirthModifiers(GreatPersonIndividualType, ModifierId);
CREATE TABLE GreatPersonIndividualActionModifiers(GreatPersonIndividualType, ModifierId, AttachmentTargetType);
CREATE TABLE GreatWorks(GreatWorkType PRIMARY KEY, GreatWorkObjectType, GreatPersonIndividualType, Name, Image, Tourism);
CREATE TABLE GreatWork_YieldChanges(GreatWorkType, YieldType, YieldChange);
CREATE TABLE CSC_TradeRouteChannels(ChannelId PRIMARY KEY, QuarterKey, ProducerBuildingType, SupplyModifierId,
    RequireProducerBuilding, ImportField, ExportField, ImportProperty, ExportProperty, DomesticPlayerProperty, MaxBit);
CREATE TABLE CSC_TradeRoutePayoutBindings(ChannelId, LegKey, Recipient, ModifierId);
CREATE TABLE CSC_TradeRouteCounterBits(Bit);
INSERT INTO CSC_TradeRouteCounterBits VALUES (1), (2), (4), (8), (16), (32), (64), (128), (256), (512), (1024), (2048), (4096);
INSERT INTO CSC_TradeRouteChannels(ChannelId, QuarterKey, ProducerBuildingType, SupplyModifierId, RequireProducerBuilding)
VALUES ('APOTHECARIES_APOTHECARY','APOTHECARIES','BUILDING_CSC_APOTHECARIES_APOTHECARY','MEDICINE_SUPPLY',1);
CREATE TABLE CivicSpecialUnlockables(Unlockable PRIMARY KEY, PrereqCivic, Description, Background, Icon, Civilopedia);
CREATE TABLE TechSpecialUnlockables(Unlockable PRIMARY KEY, PrereqTech, Description, Background, Icon, Civilopedia);
CREATE TABLE Boosts(TechnologyType, CivicType, Boost DEFAULT 40, BoostClass, TriggerDescription, TriggerLongDescription,
    BuildingType, NumItems DEFAULT 1, ImprovementType, Unit1Type, RequirementSetId, BoostingCivicType);
INSERT INTO Boosts(CivicType,BoostClass,TriggerDescription,NumItems,BuildingType,ImprovementType,Unit1Type) VALUES
 ('CIVIC_FEUDALISM','BOOST_TRIGGER_HAVE_X_IMPROVEMENTS','LOC_BOOST_TRIGGER_FEUDALISM',6,NULL,'IMPROVEMENT_FARM',NULL),
 ('CIVIC_GUILDS','BOOST_TRIGGER_HAVE_X_BUILDINGS','LOC_BOOST_TRIGGER_GUILDS',2,'BUILDING_MARKET',NULL,NULL),
 ('CIVIC_OPERA_BALLET','BOOST_TRIGGER_HAVE_X_BUILDINGS','LOC_BOOST_TRIGGER_OPERA_BALLET',1,'BUILDING_MUSEUM_ART',NULL,NULL),
 ('CIVIC_NAVAL_TRADITION','BOOST_TRIGGER_KILL_WITH','LOC_BOOST_TRIGGER_NAVAL_TRADITION',1,NULL,NULL,'UNIT_QUADRIREME');
INSERT INTO Boosts(TechnologyType,BoostClass,TriggerDescription,NumItems,BuildingType) VALUES
 ('TECH_ENGINEERING','BOOST_TRIGGER_CONSTRUCT_BUILDING','LOC_BOOST_TRIGGER_ENGINEERING',1,'BUILDING_WALLS'),
 ('TECH_CHEMISTRY','BOOST_TRIGGER_HAVE_ALLIANCE_LEVEL_X','LOC_BOOST_TRIGGER_CHEMISTRY',2,NULL);
