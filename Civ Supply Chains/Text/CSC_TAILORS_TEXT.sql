-- CSC_TAILORS_TEXT
-- Generated from project\localization\CSC_TAILORS_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,                                                                                               Text   )
VALUES  (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME',                                                             'Divine Right'   ),
        (   'en_US',    'LOC_DISTRICT_CSC_TAILORS_QUARTER_NAME',                                                           'Tailors'' Quarter'   ),
        (   'en_US',    'LOC_DISTRICT_CSC_TAILORS_QUARTER_DESCRIPTION',                                                    'A district in your city specializing in tailoring.[NEWLINE][NEWLINE]+1 [ICON_Production] Production from every 2 adjacent River segments.[NEWLINE]+1 [ICON_Production] Production from each adjacent [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials resource from this supply chain.[NEWLINE]+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Harbor, and +1 [ICON_Production] Production in return.[NEWLINE]+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Commercial Hub, Holy Site and Theater Square, and +1 [ICON_Culture] Culture in return.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_SPLENDID_TAILORS',                                                                 'Splendid Tailors'' Quarter Completed'   ),
        (   'en_US',    'LOC_MOMENT_CSC_SPLENDID_TAILORS_DESCRIPTION',                                                     'Complete your civilization''s first Tailors'' Quarter with a starting adjacency bonus of at least +4 from [ICON_Production] Production and [ICON_Gold] Gold combined.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_SPLENDID_TAILORS_INSTANCE_DESCRIPTION',                                            'Bolts of cloth hang from the balconies of {1_CityName}. A visitor can tell which colors are in fashion before setting foot in the market.'   ),
        (   'en_US',    'LOC_NOTIFICATION_CSC_SPLENDID_TAILORS_SUMMARY',                                                   'The Tailors'' Quarter in {1_CityName} earned +{2_Score} [ICON_GLORY_GOLDEN_AGE] Era Score. Select to view this Historic Moment.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_THRIVING_TAILORS',                                                                 'Thriving Tailors'' Quarter'   ),
        (   'en_US',    'LOC_MOMENT_CSC_THRIVING_TAILORS_DESCRIPTION',                                                     'For the first time, have Stage 2, 3 and 4 Services active at the same time in a single Tailors'' Quarter.'   ),
        (   'en_US',    'LOC_MOMENT_CSC_THRIVING_TAILORS_INSTANCE_DESCRIPTION',                                            'A bolt of cloth comes ashore in {1_CityName}. The sacristan has ordered new vestments, and the performers need their costumes by opening night.'   ),
        (   'en_US',    'LOC_NOTIFICATION_CSC_THRIVING_TAILORS_SUMMARY',                                                   'All three stages of the Tailors'' Quarter in {1_CityName} are providing Services. +{2_Score} [ICON_GLORY_GOLDEN_AGE] Era Score. Select to view this Historic Moment.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_NAME',                                                  'Textile Workshop'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION',                                           '+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local Tailor and Fashion House, providing +1 [ICON_Culture] Culture to each in return.[NEWLINE]+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Lighthouse, and +1 [ICON_Production] Production in return.[NEWLINE]At Naval Tradition, a Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_TAILOR_NAME',                                                            'Tailor'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_TAILOR_DESCRIPTION',                                                     '+1 [ICON_Culture] Culture from the local Textile Workshop, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]+0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold from each adjacent Temple or Market per [ICON_Citizen] Citizen in its city, and +0.1 [ICON_Culture] Culture per [ICON_Citizen] Citizen to that city in return.[NEWLINE]At {LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}, a Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.[NEWLINE]+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Culture] Culture and +1 [ICON_Amenities] Amenity to the origin city in return, if the Tailor is locally supplied and the origin city does not have a Tailors'' Quarter.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_NAME',                                                     'Fashion House'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION',                                              '+1 [ICON_Culture] Culture from the local Textile Workshop, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Amphitheater, Bolshoi Theatre, Broadway or Sydney Opera House for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.[NEWLINE]At Opera and Ballet:[NEWLINE]an Amphitheater adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service in the Theater Square: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House, and +1 [ICON_Citizen] Citizen slot in the Theater Square.[NEWLINE]Bolshoi Theatre adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.[NEWLINE]Broadway adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.[NEWLINE]Sydney Opera House adjacent to a supplied Fashion House establishes an {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.[NEWLINE]+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Culture] Culture and +1 [ICON_Amenities] Amenity to the origin city in return, if the Fashion House is locally supplied and the origin city does not have a Tailors'' Quarter.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME',                                                   'Dockmaster'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_DESCRIPTION',                                            'At Naval Tradition, a Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME',                                                   'Sacristan'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION',                                            'At {LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}, a Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_MARKET_EFFECT',                                                           '+0.1 [ICON_Culture] Culture from each adjacent Tailor per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_MARKET_EFFECT_APPEND',                                                    '[NEWLINE][NEWLINE]+0.1 [ICON_Culture] Culture from each adjacent Tailor per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT',                                                           '+0.1 [ICON_Culture] Culture from each adjacent Tailor per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.[NEWLINE][NEWLINE]At {LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}, a Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT_APPEND',                                                    '[NEWLINE][NEWLINE]+0.1 [ICON_Culture] Culture from each adjacent Tailor per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.[NEWLINE][NEWLINE]At {LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}, a Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_CIVIC',                                                                   'A Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_CIVIC_APPEND',                                                            '[NEWLINE][NEWLINE]A Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION',                                                      '{LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME}: {1_TotalAmount}% [ICON_Faith] Faith and {2_TotalStack} [ICON_GreatProphet] Great Prophet {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Tailor; other?Tailors;} [ICON_ARROW] adjacent Temple.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_NEW',                                                  'a new {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service: {1_NewAmount}% [ICON_Faith] Faith, {2_NewStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Holy Site'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_INCREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service increased: {1_IncreaseAmount}% [ICON_Faith] Faith and {2_IncreasedStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_DECREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service decreased: {1_DecreaseAmount}% [ICON_Faith] Faith and {2_DecreasedStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_REMOVED',                                              '{LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} effects deactivated: {1_LostAmount}% [ICON_Faith] Faith and {2_LostStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME',                                                   'Stage Manager'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_DESCRIPTION',                                            'At Opera and Ballet, an Amphitheater adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service in the Theater Square: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House, and +1 [ICON_Citizen] Citizen slot in the Theater Square.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_AMPHITHEATER_EFFECT',                                                     '+1 [ICON_Culture] Culture from each adjacent Fashion House for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE][NEWLINE]At Opera and Ballet, an Amphitheater adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service in the Theater Square: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House, and +1 [ICON_Citizen] Citizen slot in the Theater Square.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_AMPHITHEATER_EFFECT_APPEND',                                              '[NEWLINE][NEWLINE]{LOC_CSC_TAILORS_STAGE_4_AMPHITHEATER_EFFECT}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_CIVIC',                                                                   'An Amphitheater adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service in the Theater Square: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House, and +1 [ICON_Citizen] Citizen slot in the Theater Square.[NEWLINE]Bolshoi Theatre adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.[NEWLINE]Broadway adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.[NEWLINE]Sydney Opera House adjacent to a supplied Fashion House establishes an {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_CIVIC_APPEND',                                                            '[NEWLINE][NEWLINE]{LOC_CSC_TAILORS_STAGE_4_CIVIC}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION',                                                      '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME}: {1_TotalAmount} [ICON_Tourism] Tourism and {2_TotalStack} [ICON_GreatArtist] Great Artist {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Fashion House; other?Fashion Houses;} [ICON_ARROW] adjacent Amphitheater.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_NEW',                                                  'a new {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service: {1_NewAmount} [ICON_Tourism] Tourism, {2_NewStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Theater Square'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_INCREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service increased: {1_IncreaseAmount} [ICON_Tourism] Tourism and {2_IncreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_DECREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service decreased: {1_DecreaseAmount} [ICON_Tourism] Tourism and {2_DecreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_REMOVED',                                              '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} effects deactivated: {1_LostAmount} [ICON_Tourism] Tourism and {2_LostStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BOLSHOI',                                              '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME}: {1_TotalAmount} [ICON_Tourism] Tourism and {2_TotalStack} [ICON_GreatArtist] Great Artist {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Fashion House; other?Fashion Houses;} [ICON_ARROW] adjacent Bolshoi Theatre.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BOLSHOI_NEW',                                          'a new {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service: {1_NewAmount} [ICON_Tourism] Tourism and {2_NewStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BOLSHOI_INCREASED',                                    '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service increased: {1_IncreaseAmount} [ICON_Tourism] Tourism and {2_IncreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BOLSHOI_DECREASED',                                    '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service decreased: {1_DecreaseAmount} [ICON_Tourism] Tourism and {2_DecreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BOLSHOI_REMOVED',                                      '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} effects deactivated: {1_LostAmount} [ICON_Tourism] Tourism and {2_LostStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}. The established service remains'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BROADWAY',                                             '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME}: {1_TotalAmount} [ICON_Tourism] Tourism and {2_TotalStack} [ICON_GreatArtist] Great Artist {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Fashion House; other?Fashion Houses;} [ICON_ARROW] adjacent Broadway.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BROADWAY_NEW',                                         'a new {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service: {1_NewAmount} [ICON_Tourism] Tourism and {2_NewStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BROADWAY_INCREASED',                                   '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service increased: {1_IncreaseAmount} [ICON_Tourism] Tourism and {2_IncreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BROADWAY_DECREASED',                                   '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service decreased: {1_DecreaseAmount} [ICON_Tourism] Tourism and {2_DecreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_BROADWAY_REMOVED',                                     '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} effects deactivated: {1_LostAmount} [ICON_Tourism] Tourism and {2_LostStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}. The established service remains'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_SYDNEY',                                               '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME}: {1_TotalAmount} [ICON_Tourism] Tourism and {2_TotalStack} [ICON_GreatArtist] Great Artist {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Fashion House; other?Fashion Houses;} [ICON_ARROW] adjacent Sydney Opera House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_SYDNEY_NEW',                                           'a new {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service: {1_NewAmount} [ICON_Tourism] Tourism and {2_NewStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_SYDNEY_INCREASED',                                     '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service increased: {1_IncreaseAmount} [ICON_Tourism] Tourism and {2_IncreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_SYDNEY_DECREASED',                                     '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service decreased: {1_DecreaseAmount} [ICON_Tourism] Tourism and {2_DecreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_EFFECT_DESCRIPTION_SYDNEY_REMOVED',                                       '{LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} effects deactivated: {1_LostAmount} [ICON_Tourism] Tourism and {2_LostStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}. The established service remains'   ),
        (   'en_US',    'LOC_CSC_WONDER_SERVICES_PLOT_TOOLTIP_HEADER',                                                     ''   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT',                                                                  '+1 [ICON_Production] Production from each adjacent Textile Workshop, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE][NEWLINE]At Naval Tradition, a Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_CIVIC',                                                                   'A Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_CIVIC_APPEND',                                                            '[NEWLINE][NEWLINE]A Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION',                                                      '{LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME}: {1_TotalAmount}% [ICON_Production] Production toward Renaissance Era or earlier naval units and {2_TotalStack} [ICON_GreatAdmiral] Great Admiral {3_TotalStackCount : plural 1?point; other?points;}.[NEWLINE]Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Textile Workshop; other?Textile Workshops;} [ICON_ARROW] adjacent Lighthouse.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_NEW',                                                  'a new {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service: {1_NewAmount}% [ICON_Production] Production toward Renaissance Era or earlier naval units and {2_NewStack} [ICON_GreatAdmiral] Great Admiral {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Harbor'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_INCREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service increased: {1_IncreaseAmount}% [ICON_Production] Production toward Renaissance Era or earlier naval units and {2_IncreasedStack} [ICON_GreatAdmiral] Great Admiral {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_DECREASED',                                            '{LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service decreased: {1_DecreaseAmount}% [ICON_Production] Production toward Renaissance Era or earlier naval units and {2_DecreasedStack} [ICON_GreatAdmiral] Great Admiral {3_StackCount : plural 1?point; other?points;}'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_REMOVED',                                              '{LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} effects deactivated: {1_LostAmount}% [ICON_Production] Production toward Renaissance Era or earlier naval units and {2_LostStack} [ICON_GreatAdmiral] Great Admiral {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCBASE_TITLE',                     'Base Materials'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCBASE_PARA_1',                    ''   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSPEC_TITLE',                     'Specialty Materials'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSPEC_PARA_1',                    ''   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCGOODS_TITLE',                    'Goods Providers'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSALES_TITLE',                    'Sales Districts'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_HISTORY_TITLE',                     'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_HISTORY_PARA_1',                    'Textile making was among the most widespread urban industries long before the factory age. Spinning, weaving, dyeing, fulling and finishing demanded distinct skills, tools, and dependable supplies of fibre, color, water and trade. In medieval and early modern towns these crafts often gathered around workshops, markets and waterfronts, where merchants could turn local materials into cloth that travelled much farther than the field or flock that supplied it. The Tailors'' Quarter represents that first concentration: a practical neighborhood of makers transforming raw material into a durable, valuable good.'   ),
        (   'en_US',    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_HISTORY_PARA_2',                    'Fibres processed in a workshop become tailored consumer goods, then fashion and performance goods sold into the institutions where a city presents itself to its people and the wider world. And so, as the chain develops, cloth becomes more than a necessity: tailors serve religious ceremony, civic display, theaters and commerce; fine dyes, silk, silver and gold make dress a visible language of wealth, office and taste.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER_CSCHAIN_TITLE',            'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER_CSCHAIN_PARA_1',           'From nearby cotton fields and flax plots, bundles of fibre arrive at the Textile Workshop; wool joins them where flocks are kept. Spinning wheels draw the fibres into thread, and looms turn that thread into sturdy lengths of cloth. The local Tailor cuts these bolts into everyday clothing, while the Fashion House selects finer weaves for elaborate dress. Heavier canvas passes to an adjacent Lighthouse for the harbor''s sails and stores, carrying the Quarter''s work from loom to waterfront.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER_HISTORY_TITLE',            'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER_HISTORY_PARA_1',           'Before cloth could be cut into a garment, raw fibre had to be cleaned, spun into yarn and woven. Dyeing, fulling and other finishing work could follow. Each task called for its own tools and practiced hands, and the quality of one step shaped what the next craftsperson could make. Textile workshops helped bring these skills together and gave tailors dependable bolts of cloth rather than an uncertain assortment of household pieces.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER_HISTORY_PARA_2',           'That output served more than clothing. Towns needed plain fabric for daily wear and finer cloth for ceremonial and fashionable dress, while ports depended on strong canvas for sails, awnings and coverings. Merchants carried fibre in from fields and flocks and sent woven goods onward through markets and harbors. The textile workshop stood between those worlds, turning rural materials into something that could be worn at home or carried across the sea.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_LIGHTHOUSE_CHAPTER_CSCHAIN_TITLE',                              'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_LIGHTHOUSE_CHAPTER_CSCHAIN_PARA_1',                             'In the Harbor below the Lighthouse, sailmakers cut and stitch canvas from the adjacent Textile Workshop into sails for the city''s ships.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_TITLE',             'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_PARA_1',            'The Textile Workshop draws on improved Tailors'' [ICON_CSC_BASE] Base Materials nearby, turns their fibres into cloth and sail canvas, and sends that steady flow to the adjacent Lighthouse.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as a Dockmaster in the Harbor, coordinating crews, stores and waterfront traffic so the city can fit out early naval vessels more efficiently and cultivate experienced Great Admirals.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_HISTORY_TITLE',             'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_HISTORY_PARA_1',            'Busy harbors required more than quays and warehouses. Dockmasters allocated berths, coordinated loading crews, supervised stores and repairs, and kept vessels moving through limited waterfront space. As maritime states expanded, this everyday administration became part of naval power: fleets could be built and supplied more reliably, while officers gained the logistical experience on which successful commands depended.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_CSCHAIN_TITLE',                      'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_CSCHAIN_PARA_1',                     'Cloth arriving from the local Textile Workshop becomes fitted garments, work clothes and ceremonial dress in the Tailor''s hands. Nearby Temples and Markets draw those finished goods into religious and commercial life, while trade routes carry garments to cities without a Tailors'' Quarter.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_TITLE',                      'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_PARA_1',                     'Tailoring emerged as a specialized urban trade wherever woven cloth became valuable enough to cut and fit rather than use in simple lengths. Tailors measured customers, shaped panels and coordinated the work of apprentices and finishers, concentrating skills that distinguished made clothing from household sewing.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_PARA_2',                     'Guilds protected standards and training, while religious houses commissioned vestments and civic markets widened demand for recognizable styles. Together, institutional orders and everyday commerce allowed specialist tailors to serve a broader public and made clothing an increasingly visible sign of occupation, devotion and status.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_CHAPTER_CSCHAIN_TITLE',             'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_CHAPTER_CSCHAIN_PARA_1',            'The Tailor draws on cloth from the local Textile Workshop, turns it into garments and vestments, and supplies those finished goods to the adjacent Temple.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as a Sacristan in the Holy Site, caring for the material life of worship so the city deepens its Faith and supports the work of Great Prophets.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_CHAPTER_HISTORY_TITLE',             'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_CHAPTER_HISTORY_PARA_1',            'Sacristans cared for vestments, sacred furnishings, records and the daily material needs of worship. Their work linked textile crafts and other urban suppliers to religious institutions, ensuring that ceremony could be sustained through orderly preparation, maintenance and stewardship.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_CSCHAIN_TITLE',               'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_CSCHAIN_PARA_1',              'The Fashion House brings the Textile Workshop''s cloth together with improved [ICON_CSC_SPEC] Specialty Materials: dyes give it colour, silk lends lustre and fine metalwork finishes the garment. Designers, cutters and embroiderers turn these supplies into distinctive dress for the audiences and performers of nearby Amphitheaters, the Bolshoi Theatre, Broadway and Sydney Opera House. Demand grows with the population of each customer city, while trade routes carry fashionable goods to cities without a Tailors'' Quarter of their own.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_HISTORY_TITLE',               'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_HISTORY_PARA_1',              'Fashion houses grew from the workshops of dressmakers, tailors and merchants who served courts and prosperous cities. A reputation for a particular cut or finish could draw customers beyond the neighbourhood; by the nineteenth century, leading houses increasingly presented coordinated collections and made the designer''s name part of the garment''s appeal. Their work still depended on a wide circle of skilled cutters, seamstresses, embroiderers and finishers.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_HISTORY_PARA_2',              'Fine clothing joined ordinary textile production to costly and far-reaching supplies. Silk, rich dyes, lace and silver ornament required specialist knowledge and dependable trade, while fashions changed the value of colours, fabrics and silhouettes. Dress advertised rank, wealth and belonging, but its spread through shops, illustrations and imitation also gave wider audiences a share in styles once associated with a small elite.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_HISTORY_PARA_3',              'Performance made clothing a public art. Theater and opera workshops used costume to establish character, period and spectacle, while the dress of patrons turned the auditorium into another stage for social display. Fashion houses supplied and interpreted both worlds, drawing ideas from celebrated performers and bringing theatrical effects into everyday dress. Their place in the city rested as much on cultural visibility as on the garments they sold.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_CHAPTER_CSCHAIN_TITLE',             'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_CHAPTER_CSCHAIN_PARA_1',            'The Fashion House draws on cloth from the local Textile Workshop and improved [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials nearby, turns them into costumes and performance dress, and supplies the adjacent Amphitheater.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as a Stage Manager in the Theater Square at Opera and Ballet, coordinating performers, costumes and production work so that each performance contributes to the city''s Tourism and the development of Great Artists.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_CHAPTER_HISTORY_TITLE',             'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_CHAPTER_HISTORY_PARA_1',            'Theater depended on someone who could turn the work of many crafts into a performance that began on time and unfolded in the right order. Stage managers coordinated performers, costumes, scenery, rehearsals and cues, keeping practical records and resolving the small disruptions that could bring a production to a halt. As urban theaters and opera houses developed larger companies and more elaborate staging, this coordination became an enduring profession: less visible than the actors or designers, but essential to the venue''s artistic life.'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME',                                           'Ballet Dancer'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_DESCRIPTION',                                    'At Opera and Ballet, Bolshoi Theatre adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_BOLSHOI_EFFECT',                                                          '+1 [ICON_Culture] Culture from each adjacent Fashion House for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE][NEWLINE]At Opera and Ballet, Bolshoi Theatre adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_BOLSHOI_EFFECT_APPEND',                                                   '[NEWLINE][NEWLINE]{LOC_CSC_TAILORS_STAGE_4_BOLSHOI_EFFECT}'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME',                                          'Musical Actor'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_DESCRIPTION',                                   'At Opera and Ballet, Broadway adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT',                                                         '+1 [ICON_Culture] Culture from each adjacent Fashion House for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE][NEWLINE]At Opera and Ballet, Broadway adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT_APPEND',                                                  '[NEWLINE][NEWLINE]{LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT}'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME',                                            'Opera Singer'   ),
        (   'en_US',    'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_DESCRIPTION',                                     'At Opera and Ballet, Sydney Opera House adjacent to a supplied Fashion House establishes an {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_SYDNEY_EFFECT',                                                           '+1 [ICON_Culture] Culture from each adjacent Fashion House for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE][NEWLINE]At Opera and Ballet, Sydney Opera House adjacent to a supplied Fashion House establishes an {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_NAME} service: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Fashion House.'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_4_SYDNEY_EFFECT_APPEND',                                                    '[NEWLINE][NEWLINE]{LOC_CSC_TAILORS_STAGE_4_SYDNEY_EFFECT}'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_CHAPTER_CSCHAIN_TITLE',     'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_CHAPTER_CSCHAIN_PARA_1',    'The Fashion House draws on cloth from the local Textile Workshop and improved [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials nearby, turns them into ballet costumes and ribbons, and supplies the adjacent Bolshoi Theatre.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as a Ballet Dancer at the Bolshoi Theatre at Opera and Ballet, bringing movement and costume together in performances that contribute to the city''s Tourism and the development of Great Artists.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_CHAPTER_HISTORY_TITLE',     'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_CHAPTER_HISTORY_PARA_1',    'Ballet developed from European court entertainments into a professional stage art supported by schools, companies and a demanding daily practice. Dancers learned to tell stories through movement, often performing as part of a closely rehearsed ensemble. Their costumes helped establish character while allowing the body''s movements to remain visible. The profession joined artistic expression to sustained physical training, and large theaters such as the Bolshoi gave dancers a lasting place in a city''s public cultural life.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_CHAPTER_CSCHAIN_TITLE',      'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_CHAPTER_CSCHAIN_PARA_1',     'The Fashion House draws on cloth from the local Textile Workshop and improved [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials nearby, turns them into operatic costumes and performance dress, and supplies the adjacent Sydney Opera House.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as an Opera Singer at Sydney Opera House at Opera and Ballet, giving voice and character to staged works that contribute to the city''s Tourism and the development of Great Artists.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_CHAPTER_HISTORY_TITLE',      'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_CHAPTER_HISTORY_PARA_1',     'Opera grew into a distinctive form of theater during the seventeenth century, placing the sung voice at the center of dramatic storytelling. Singers combined musical training with the work of portraying a character, supported by orchestras, scenery and costumes. Dress could establish a role''s social position, period or personality before a word was sung. The Opera Singer became a professional interpreter of this shared stagecraft, giving audiences a story through both the sound of the voice and the presence of the performer.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_CHAPTER_CSCHAIN_TITLE',    'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_CHAPTER_CSCHAIN_PARA_1',   'The Fashion House draws on cloth from the local Textile Workshop and improved [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials nearby, turns them into theatrical costumes, and supplies the adjacent Broadway.[NEWLINE][NEWLINE]This gives a Citizen the opportunity to take up employment as a Musical Actor at Broadway at Opera and Ballet, joining acting, song and movement in performances that contribute to the city''s Tourism and the development of Great Artists.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_CHAPTER_HISTORY_TITLE',    'Historical Context'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_CHAPTER_HISTORY_PARA_1',   'Musical theater brought acting, song and dance into the same performance. As songs became more closely integrated with dramatic stories, performers needed to carry a character through dialogue, music and movement rather than present each skill as a separate attraction. Broadway became a prominent setting for this demanding combination of crafts. Costumes helped make quick changes of character and scene legible to the audience, while the Musical Actor brought the written role to life through a performance shared with the company.'   );

-- Stage 4 customer Civilopedia integration
-- Wonders use the Building layout but look up chapters in the WONDERS section.
CREATE TEMP TABLE TAILORS_STAGE4_CUSTOMERS (PagePrefix TEXT PRIMARY KEY, Overview TEXT);
INSERT INTO TAILORS_STAGE4_CUSTOMERS
        (   PagePrefix,                                             Overview   )
VALUES  (   'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_AMPHITHEATER',       'The Amphitheater gives fashionable dress a public setting: the Fashion House supplies performers and patrons, connecting the textile trades to the city''s cultural life.'   ),
        (   'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARAE',              'The Marae brings the Fashion House''s craft into a gathering place where performance, ceremony and community give clothing its public meaning.'   ),
        (   'LOC_PEDIA_WONDERS_PAGE_BUILDING_BOLSHOI_THEATRE',      'The Bolshoi Theatre draws on the Fashion House for the costumes and ceremonial dress that join textile craft to the spectacle of opera and ballet.'   ),
        (   'LOC_PEDIA_WONDERS_PAGE_BUILDING_BROADWAY',             'Broadway brings the Fashion House into the lively exchange between theatrical costume, celebrated performers and the fashions of the street.'   ),
        (   'LOC_PEDIA_WONDERS_PAGE_BUILDING_SYDNEY_OPERA_HOUSE',   'Sydney Opera House gives the Fashion House a prominent venue for performance dress, linking specialist craft to a city''s cultural identity.'   );

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', PagePrefix || '_CHAPTER_CSCHAIN_TITLE', 'Supply Chains'
FROM TAILORS_STAGE4_CUSTOMERS;

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', PagePrefix || '_CHAPTER_CSCHAIN_PARA_1', Overview
FROM TAILORS_STAGE4_CUSTOMERS;
DROP TABLE TAILORS_STAGE4_CUSTOMERS;

-- Tailors' Quarter Civilopedia data
CREATE TEMP TABLE TAILORS_RESOURCES (
    ResourceName TEXT,
    ResourceCategory TEXT,
    DisplayName TEXT
);

CREATE TEMP TABLE TAILORS_SALES_DISTRICTS (
    DistrictType TEXT,
    Overview TEXT
);

INSERT INTO TAILORS_RESOURCES
        (   ResourceName,          ResourceCategory,           DisplayName   )
VALUES  (   'RESOURCE_COTTON',     'CLASS_CSC_TAILORS_BASE',   'Cotton'   ),
        (   'RESOURCE_CSC_FLAX',   'CLASS_CSC_TAILORS_BASE',   'Flax'   ),
        (   'RESOURCE_DYES',       'CLASS_CSC_TAILORS_SPEC',   'Dyes'   ),
        (   'RESOURCE_SILK',       'CLASS_CSC_TAILORS_SPEC',   'Silk'   ),
        (   'RESOURCE_SILVER',     'CLASS_CSC_TAILORS_SPEC',   'Silver'   );

INSERT INTO TAILORS_SALES_DISTRICTS
        (   DistrictType,                Overview   )
VALUES  (   'DISTRICT_HARBOR',           'Bales of cloth move naturally through the Harbor, where dockside demand and overseas trade draw the work of nearby textile makers toward the waterfront.[NEWLINE][NEWLINE]+1 [ICON_Production] Production from each adjacent Tailors'' Quarter, and +1 [ICON_Gold] Gold in return.'   ),
        (   'DISTRICT_COMMERCIAL_HUB',   'The Commercial Hub brings staple provisions and finished cloth into the same busy exchange, giving bakers and tailors a common place to reach the city''s buyers.[NEWLINE][NEWLINE]+1 [ICON_Food] Food from each adjacent Bakers'' Quarter, and +1 [ICON_Gold] Gold in return.[NEWLINE]+1 [ICON_Culture] Culture from each adjacent Tailors'' Quarter, and +1 [ICON_Gold] Gold in return.'   ),
        (   'DISTRICT_HOLY_SITE',        'Vestments, hangings and ceremonial cloth tie the work of the Tailors'' Quarter to the ritual and visual life of the Holy Site.[NEWLINE][NEWLINE]+1 [ICON_Culture] Culture from each adjacent Tailors'' Quarter, and +1 [ICON_Gold] Gold in return.'   ),
        (   'DISTRICT_THEATER',          'Costumes, drapery and fashionable display make the Tailors'' Quarter a natural partner to the stages and audiences of the Theater Square.[NEWLINE][NEWLINE]+1 [ICON_Culture] Culture from each adjacent Tailors'' Quarter, and +1 [ICON_Gold] Gold in return.'   );

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US',
    CASE ResourceCategory
        WHEN 'CLASS_CSC_TAILORS_BASE' THEN 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCBASE_PARA_1'
        WHEN 'CLASS_CSC_TAILORS_SPEC' THEN 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSPEC_PARA_1'
    END,
    '[ICON_BULLET]' || GROUP_CONCAT('[ICON_' || ResourceName || '] ' || DisplayName, ' [NEWLINE][ICON_BULLET]')
FROM TAILORS_RESOURCES
GROUP BY ResourceCategory;

UPDATE LocalizedText
SET Text = Text || '[NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors'' Quarter'
WHERE Tag IN (SELECT 'LOC_PEDIA_RESOURCES_PAGE_' || ResourceName || '_CHAPTER_CSCQUAR_PARA_1' FROM TAILORS_RESOURCES);

INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_RESOURCES_PAGE_' || ResourceName || '_CHAPTER_CSCQUAR_TITLE', 'Supply Chains'
FROM TAILORS_RESOURCES;

INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_RESOURCES_PAGE_' || ResourceName || '_CHAPTER_CSCQUAR_PARA_1',
    CASE ResourceCategory
        WHEN 'CLASS_CSC_TAILORS_BASE' THEN '[ICON_CSC_BASE] Base Materials:[NEWLINE][NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors'' Quarter'
        WHEN 'CLASS_CSC_TAILORS_SPEC' THEN '[ICON_CSC_SPEC] Specialty Materials:[NEWLINE][NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors'' Quarter'
    END
FROM TAILORS_RESOURCES;

UPDATE LocalizedText
SET Text = Text || '[NEWLINE][NEWLINE]' || (
    SELECT Overview FROM TAILORS_SALES_DISTRICTS
    WHERE 'LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_PARA_1' = LocalizedText.Tag
)
WHERE Tag IN (
    SELECT 'LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_PARA_1'
    FROM TAILORS_SALES_DISTRICTS
    WHERE DistrictType <> 'DISTRICT_COMMERCIAL_HUB'
);

INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_TITLE', 'Supply Chains'
FROM TAILORS_SALES_DISTRICTS;

INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_PARA_1', Overview
FROM TAILORS_SALES_DISTRICTS
WHERE DistrictType <> 'DISTRICT_COMMERCIAL_HUB';

-- The Commercial Hub is a shared sales district. Curate its complete section as
-- one integrated passage rather than stacking independent Quarter fragments.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US',
    'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_COMMERCIAL_HUB_CHAPTER_CSCHAIN_PARA_1',
    Overview
FROM TAILORS_SALES_DISTRICTS
WHERE DistrictType = 'DISTRICT_COMMERCIAL_HUB';

-- The shared Market chapter lives in CSC_QUARTERS_TEXT. Keep Temple effects here.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,                                                                 Text   )
VALUES  (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_TEMPLE_CHAPTER_CSCHAIN_TITLE',    'Supply Chains'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_TEMPLE_CHAPTER_CSCHAIN_PARA_1',   'Temples draw on the Tailor for vestments, hangings and other ceremonial cloth, joining material craft to the city''s religious life.'   );

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT Language, REPLACE(Tag, 'BUILDING_TEMPLE_', Replacement || '_'), Text
FROM LocalizedText
CROSS JOIN (SELECT 'BUILDING_STAVE_CHURCH' AS Replacement UNION ALL SELECT 'BUILDING_PRASAT')
WHERE Language = 'en_US' AND Tag IN (
    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_TEMPLE_CHAPTER_CSCHAIN_TITLE',
    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_TEMPLE_CHAPTER_CSCHAIN_PARA_1'
);

DROP TABLE TAILORS_RESOURCES;
DROP TABLE TAILORS_SALES_DISTRICTS;

-- Keep the Theater Square's existing Quarter overview and add one service pointer.
UPDATE LocalizedText
SET Text = Text || '[NEWLINE][NEWLINE]At Opera and Ballet, an Amphitheater adjacent to a supplied Fashion House establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_NAME} service in the Theater Square.'
WHERE Language = 'en_US' AND Tag = 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_THEATER_CHAPTER_CSCHAIN_PARA_1';

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT Language, 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_ACROPOLIS_CHAPTER_CSCHAIN_TITLE', Text
FROM LocalizedText WHERE Tag = 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_THEATER_CHAPTER_CSCHAIN_TITLE';
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT Language, 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_ACROPOLIS_CHAPTER_CSCHAIN_PARA_1', Text
FROM LocalizedText WHERE Tag = 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_THEATER_CHAPTER_CSCHAIN_PARA_1';

-- Building Civilopedia Services
-- Keep the full descriptions for production, purchase and map tooltips.
-- Only the Pedia reads the shorter variants. Reuse the same service text
-- and unlock tokens, including the 6T override for the Sacristan.
CREATE TEMP TABLE TAILORS_PEDIA_SERVICES (
    PageId TEXT PRIMARY KEY, DescriptionTag TEXT, Unlock TEXT, ServiceTag TEXT
);

INSERT INTO TAILORS_PEDIA_SERVICES
        (   PageId,                           DescriptionTag,                                            Unlock,                                    ServiceTag   )
VALUES  (   'CSC_TAILORS_TEXTILE_WORKSHOP',   'LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION',   'Naval Tradition',                         'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'CSC_TAILORS_TAILOR',             'LOC_BUILDING_CSC_TAILORS_TAILOR_DESCRIPTION',             '{LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}',   'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'LIGHTHOUSE',                     'LOC_CSC_TAILORS_STAGE_2_EFFECT',                          'Naval Tradition',                         'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'TEMPLE',                         'LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT',                   '{LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME}',   'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'AMPHITHEATER',                   'LOC_CSC_TAILORS_STAGE_4_AMPHITHEATER_EFFECT',             'Opera and Ballet',                        'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_DESCRIPTION'   ),
        (   'BOLSHOI_THEATRE',                'LOC_CSC_TAILORS_STAGE_4_BOLSHOI_EFFECT',                  'Opera and Ballet',                        'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_DESCRIPTION'   ),
        (   'BROADWAY',                       'LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT',                 'Opera and Ballet',                        'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_DESCRIPTION'   ),
        (   'SYDNEY_OPERA_HOUSE',             'LOC_CSC_TAILORS_STAGE_4_SYDNEY_EFFECT',                   'Opera and Ballet',                        'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_DESCRIPTION'   );

-- A single Service appears on both sides of the transaction. Only its
-- own venue gets a chapter, never another venue's benefits or Citizen slot.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', D.Tag || '_PEDIA',
    REPLACE(D.Text, CASE WHEN D.Tag GLOB 'LOC_BUILDING_*' THEN '[NEWLINE]' ELSE '[NEWLINE][NEWLINE]' END || S.Text, '')
FROM TAILORS_PEDIA_SERVICES P
JOIN LocalizedText D ON D.Language = 'en_US' AND D.Tag = P.DescriptionTag
JOIN LocalizedText S ON S.Language = 'en_US' AND S.Tag = P.ServiceTag;

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_' || PageId || '_CHAPTER_CSCSERVICES_PARA_1',
    'At ' || Unlock || ':[NEWLINE]' || UPPER(SUBSTR(Rule, 1, 1)) || SUBSTR(Rule, 2)
FROM (
    SELECT P.PageId, P.Unlock, REPLACE(S.Text, 'At ' || P.Unlock || ', ', '') AS Rule
    FROM TAILORS_PEDIA_SERVICES P
    JOIN LocalizedText S ON S.Language = 'en_US' AND S.Tag = P.ServiceTag
);

-- The Fashion House grants all four Services at the same civic.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_CSC_TAILORS_FASHION_HOUSE_CHAPTER_CSCSERVICES_PARA_1',
    'At Opera and Ballet:[NEWLINE]' || REPLACE(Text, '[NEWLINE]', '[NEWLINE][NEWLINE]')
FROM LocalizedText WHERE Language = 'en_US' AND Tag = 'LOC_CSC_TAILORS_STAGE_4_CIVIC';

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', D.Tag || '_PEDIA',
    REPLACE(D.Text, '[NEWLINE]At Opera and Ballet:[NEWLINE]' || LOWER(SUBSTR(C.Text, 1, 1)) || SUBSTR(C.Text, 2), '')
FROM LocalizedText D JOIN LocalizedText C ON C.Language = D.Language
WHERE D.Language = 'en_US' AND D.Tag = 'LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION'
  AND C.Tag = 'LOC_CSC_TAILORS_STAGE_4_CIVIC';

-- Buildings with a base-game description get the exchange as an appendix.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', P.DescriptionTag || '_APPEND_PEDIA', '[NEWLINE][NEWLINE]' || T.Text
FROM TAILORS_PEDIA_SERVICES P JOIN LocalizedText T ON T.Tag = P.DescriptionTag || '_PEDIA'
WHERE T.Language = 'en_US' AND P.DescriptionTag GLOB 'LOC_CSC_*' AND P.PageId <> 'LIGHTHOUSE';

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', REPLACE(T.Tag, R.BasePage, R.Replacement), T.Text
FROM LocalizedText T CROSS JOIN (
    SELECT 'BUILDING_TEMPLE' AS BasePage, 'BUILDING_PRASAT' AS Replacement
    UNION ALL SELECT 'BUILDING_TEMPLE', 'BUILDING_STAVE_CHURCH'
    UNION ALL SELECT 'BUILDING_AMPHITHEATER', 'BUILDING_MARAE'
) R
WHERE T.Language = 'en_US' AND T.Tag = 'LOC_PEDIA_PAGE_' || R.BasePage || '_CHAPTER_CSCSERVICES_PARA_1';

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_' || PageId || '_CHAPTER_CSCSERVICES_TITLE', 'Services'
FROM (
    SELECT PageId FROM TAILORS_PEDIA_SERVICES
    UNION ALL SELECT 'CSC_TAILORS_FASHION_HOUSE'
    UNION ALL SELECT 'PRASAT'
    UNION ALL SELECT 'STAVE_CHURCH'
    UNION ALL SELECT 'MARAE'
);

DROP TABLE TAILORS_PEDIA_SERVICES;
