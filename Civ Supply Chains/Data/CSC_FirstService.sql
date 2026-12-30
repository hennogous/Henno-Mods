-- One milestone per major civilization, shared by every Quarter and stage.
-- Gameplay observes the same positive Service properties as expanded art.
INSERT OR IGNORE INTO Types
        (   Type,                               Kind   )
VALUES  (   'NOTIFICATION_CSC_FIRST_SERVICE',   'KIND_NOTIFICATION'   ),
        (   'MOMENT_CSC_FIRST_SERVICE',         'KIND_MOMENT'   );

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
        'MOMENT_CSC_FIRST_SERVICE',
        'LOC_MOMENT_CSC_FIRST_SERVICE',
        'LOC_MOMENT_CSC_FIRST_SERVICE_DESCRIPTION',
        'LOC_MOMENT_CSC_FIRST_SERVICE_INSTANCE_DESCRIPTION',
        2,
        2,
        'Moment_CSC_FirstService.dds'
    );

INSERT INTO Notifications
        (   NotificationType,                   SeverityType,   Icon,                                        ExpiresEndOfTurn,   AutoNotify,   AutoActivate   )
VALUES  (   'NOTIFICATION_CSC_FIRST_SERVICE',   'MID',          'ICON_NOTIFICATION_PRIDE_MOMENT_RECORDED',   1,                  0,            0   );
