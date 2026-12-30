-- Thumbnails use the same indices at all three Firaxis sizes.
INSERT INTO IconTextureAtlases
        (   Name,                          IconSize,   IconsPerRow,   IconsPerColumn,   Filename   )
VALUES  (   'ICON_ATLAS_CSC_GREATWORKS',   45,         3,             2,                'CSC_GreatWorks45.dds'   ),
        (   'ICON_ATLAS_CSC_GREATWORKS',   64,         3,             2,                'CSC_GreatWorks64.dds'   ),
        (   'ICON_ATLAS_CSC_GREATWORKS',   256,        3,             2,                'CSC_GreatWorks256.dds'   );

INSERT INTO IconDefinitions
        (   Name,                                Atlas,                         "Index"   )
VALUES  (   'ICON_GREATWORK_CSC_ARCIMBOLDO_1',   'ICON_ATLAS_CSC_GREATWORKS',   0   ),
        (   'ICON_GREATWORK_CSC_ARCIMBOLDO_2',   'ICON_ATLAS_CSC_GREATWORKS',   1   ),
        (   'ICON_GREATWORK_CSC_ARCIMBOLDO_3',   'ICON_ATLAS_CSC_GREATWORKS',   2   ),
        (   'ICON_GREATWORK_CSC_SHARAKU_1',      'ICON_ATLAS_CSC_GREATWORKS',   3   ),
        (   'ICON_GREATWORK_CSC_SHARAKU_2',      'ICON_ATLAS_CSC_GREATWORKS',   4   ),
        (   'ICON_GREATWORK_CSC_SHARAKU_3',      'ICON_ATLAS_CSC_GREATWORKS',   5   );
