-- Representative 6T objectives after its boost migration. The old Water Mill
-- row is absent because CSC removes that building.
UPDATE Boosts SET TechnologyType='TECH_6T_PHYSICS' WHERE TechnologyType='TECH_CHEMISTRY';
INSERT INTO Boosts(TechnologyType,Boost,BoostClass,TriggerDescription,BoostingCivicType) VALUES
 ('TECH_6T_ALCHEMY',50,'BOOST_TRIGGER_CULTURVATE_CIVIC','LOC_BOOST_TRIGGER_6T_ALCHEMY','CIVIC_DIVINE_RIGHT'),
 ('TECH_6T_REFRIGERATION',40,'BOOST_TRIGGER_CULTURVATE_CIVIC','LOC_BOOST_TRIGGER_6T_REFRIGERATION','CIVIC_PROFESSIONAL_SPORTS');
INSERT INTO Boosts(CivicType,BoostClass,TriggerDescription,NumItems,BuildingType) VALUES
 ('CIVIC_6T_CONSUMERISM','BOOST_TRIGGER_HAVE_X_BUILDINGS','LOC_BOOST_TRIGGER_6T_CONSUMERISM',2,'BUILDING_SEAPORT');
