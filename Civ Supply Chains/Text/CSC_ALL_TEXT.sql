-- CSC_ALL_TEXT
-- Generated from project\localization\CSC_ALL_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,                                                   Text   )
VALUES  (   'en_US',    'LOC_BELIEF_CSC_BAKERS_NAME',                          'Lady of the Hearth'   ),
        (   'en_US',    'LOC_BELIEF_CSC_BAKERS_DESCRIPTION',                   '+1 [ICON_Faith] Faith from tiles with [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials for the Bakers'' Quarter.'   ),
        (   'en_US',    'LOC_BELIEF_CSC_TAILORS_NAME',                         'Threads of Fate'   ),
        (   'en_US',    'LOC_BELIEF_CSC_TAILORS_DESCRIPTION',                  '+1 [ICON_Faith] Faith from tiles with [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials for the Tailors'' Quarter.'   ),
        (   'en_US',    'LOC_BELIEF_CSC_APOTHECARIES_NAME',                    'Balm of the Gods'   ),
        (   'en_US',    'LOC_BELIEF_CSC_APOTHECARIES_DESCRIPTION',             '+1 [ICON_Faith] Faith from tiles with [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials for the Apothecaries'' Quarter.'   ),
        (   'en_US',    'LOC_CSC_ENGINEERING_TRIGGER',                         'Build 2 Quarters.'   ),
        (   'en_US',    'LOC_CSC_ENGINEERING_STORY',                           'Your artisans have learned to lay out roads and drains to serve entire Quarters. Your engineers are ready to plan larger works.'   ),
        (   'en_US',    'LOC_CSC_CONSTRUCTION_TRIGGER',                        'Build Ancient Walls.'   ),
        (   'en_US',    'LOC_CSC_CONSTRUCTION_STORY',                          'Building your city''s walls has taught your masons how to lay foundations that can bear the weight of much larger structures.'   ),
        (   'en_US',    'LOC_CSC_FEUDALISM_TRIGGER',                           'Have a supplied Water Mill or Wind Mill adjacent to a Granary.'   ),
        (   'en_US',    'LOC_CSC_FEUDALISM_STORY',                             'Farmers bring their grain to the lord''s mill and leave a share of the harvest in his granary. In return, they look to him for protection.'   ),
        (   'en_US',    'LOC_CSC_NAVAL_TRADITION_TRIGGER',                     'Have a supplied Textile Workshop adjacent to a Lighthouse.'   ),
        (   'en_US',    'LOC_CSC_NAVAL_TRADITION_STORY',                       'With a steady supply of canvas, your sailmakers can fit out a fleet. Seasoned sailors are teaching a new generation how to handle those sails.'   ),
        (   'en_US',    'LOC_CSC_GUILDS_TRIGGER',                              'Have 2 different supplied Stage 2 supply chains.'   ),
        (   'en_US',    'LOC_CSC_GUILDS_STORY',                                'As more workshops open, the masters of each trade meet to agree on standards for their goods and the training of apprentices.'   ),
        (   'en_US',    'LOC_CSC_OPERA_BALLET_TRIGGER',                        'Have a supplied Fashion House adjacent to an Amphitheater.'   ),
        (   'en_US',    'LOC_CSC_OPERA_BALLET_STORY',                          'Your dressmakers have outfitted an entire company of dancers. A composer in the audience has begun writing music for their next performance.'   ),
        (   'en_US',    'LOC_CSC_CHEMISTRY_TRIGGER',                           'Have a supplied Alchemist adjacent to a University.'   ),
        (   'en_US',    'LOC_CSC_CHEMISTRY_STORY',                             'Your alchemists have opened their workshops to university scholars. By weighing each ingredient and repeating the experiments, they can now predict how substances will react.'   ),
        (   'en_US',    'LOC_POLICY_CSC_GUILD_CHARTERS_NAME',                  'Guild Charters'   ),
        (   'en_US',    'LOC_POLICY_CSC_GUILD_CHARTERS_DESCRIPTION',           '+20% [ICON_Production] Production towards Quarters and their buildings.'   ),
        (   'en_US',    'LOC_POLICY_CSC_RURAL_CRAFTS_NAME',                    'Rural Crafts'   ),
        (   'en_US',    'LOC_POLICY_CSC_RURAL_CRAFTS_DESCRIPTION',             'Materials improvements gain +1 [ICON_Production] Production per sale to a Quarter.'   ),
        (   'en_US',    'LOC_POLICY_CSC_JOURNEYMEN_NAME',                      'Journeymen'   ),
        (   'en_US',    'LOC_POLICY_CSC_JOURNEYMEN_DESCRIPTION',               '+2 [ICON_Production] Production and +1 [ICON_Gold] Gold per Citizen working in a Quarter.'   ),
        (   'en_US',    'LOC_POLICY_CSC_MARKET_RIGHTS_NAME',                   'Market Rights'   ),
        (   'en_US',    'LOC_POLICY_CSC_MARKET_RIGHTS_DESCRIPTION',            'Markets provide +1 [ICON_Amenities] Amenity per adjacent Quarter selling them consumer goods (up to +3).'   ),
        (   'en_US',    'LOC_POLICY_CSC_INDUSTRIAL_SCHOOLS_NAME',              'Industrial Schools'   ),
        (   'en_US',    'LOC_POLICY_CSC_INDUSTRIAL_SCHOOLS_DESCRIPTION',       'Quarter buildings gain +1 of their Quarter’s main yield per Materials purchase.'   ),
        (   'en_US',    'LOC_POLICY_CSC_NATIONAL_MARKET_NAME',                 'National Market'   ),
        (   'en_US',    'LOC_POLICY_CSC_NATIONAL_MARKET_DESCRIPTION',          'Domestic [ICON_TradeRoute] Trade Routes can import specialty goods even when the origin city has the corresponding Quarter.'   ),
        (   'en_US',    'LOC_POLICY_CSC_MECHANICS_INSTITUTES_NAME',            'Mechanics’ Institutes'   ),
        (   'en_US',    'LOC_POLICY_CSC_MECHANICS_INSTITUTES_DESCRIPTION',     '+2 [ICON_Science] Science per district hosting at least one active Service.'   ),
        (   'en_US',    'LOC_POLICY_CSC_GREAT_EXHIBITIONS_NAME',               'Great Exhibitions'   ),
        (   'en_US',    'LOC_POLICY_CSC_GREAT_EXHIBITIONS_DESCRIPTION',        '+3 [ICON_Tourism] Tourism per active Service.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_FIRST_SERVICE',                        'First Service Established'   ),
        (   'en_US',    'LOC_MOMENT_CSC_FIRST_SERVICE_DESCRIPTION',            'Activate your civilization''s first Service in any Quarter.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_FIRST_SERVICE_INSTANCE_DESCRIPTION',   'A bell rings in {1_CityName}. The clerk opens a fresh ledger and writes in the name of the first customer.'   ),
        (   'en_US',    'LOC_NOTIFICATION_CSC_FIRST_SERVICE_SUMMARY',          'Your civilization''s first Service is now active in {1_CityName}. +{2_Score} [ICON_GLORY_GOLDEN_AGE] Era Score. Select to view this Historic Moment.'   ),
        (   'en_US',    'LOC_CLASS_CSC_BASE_NAME',                             '[ICON_CSC_BASE] Base Materials'   ),
        (   'en_US',    'LOC_CLASS_CSC_SPEC_NAME',                             '[ICON_CSC_SPEC] Specialty Materials'   ),
        (   'en_US',    'LOC_CLASS_CSC_SALES_NAME',                            '[ICON_CSC_SALES] Sales'   ),
        (   'en_US',    'LOC_RESOURCE_WINE_NAME',                              'Grapes'   ),
        (   'en_US',    'LOC_CSC_AI_PLACEMENT_NAME',                           'Supply Chain Planning'   );

-- Governor promotion additions
-- Retain the localized promotion and any wording from earlier integrations.
UPDATE LocalizedText SET Text = Text || '[NEWLINE][NEWLINE]Putting-Out System allows Quarter buildings in this city to buy Materials from up to two tiles away. Services and exports still require adjacent Materials.'
WHERE Language = 'en_US' AND Tag = 'LOC_GOVERNOR_PROMOTION_ZONING_COMMISSIONER_DESCRIPTION';
UPDATE LocalizedText SET Text = Text || '[NEWLINE][NEWLINE]Division of Labour gives Stage 2 buildings +2 [ICON_Production] Production per sale within their own Quarter.'
WHERE Language = 'en_US' AND Tag = 'LOC_GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST_DESCRIPTION';
UPDATE LocalizedText SET Text = Text || '[NEWLINE][NEWLINE]Court Patronage doubles the yields customers in this city receive from specialty goods purchases.'
WHERE Language = 'en_US' AND Tag = 'LOC_GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR_DESCRIPTION';
