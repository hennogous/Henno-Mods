"""Use the main mod's Lite actions on a frozen, pre-Lite benchmark build.

Both stacks get identical files. Only Civ's ModInUse evaluation should tell
them apart. Keep copies with the observations so an interrupted game can
only resume on the exact same Lua, database, selector and manifest.
"""
from hashlib import sha256

from driver import require
from mature_guidance_replay import replace


class LiteRelease:
    def __init__(self, manifest, out):
        from rhai5_delivery import package, MANIFEST
        self.manifest = manifest
        self.original = manifest.read_bytes()
        self.payload = package(self.original, trace=True)
        self.created = {}
        require(manifest.name == MANIFEST and list(self.payload)[-1] == MANIFEST,
                'Install the correct CSC manifest last')
        self.files = {manifest.parent / name: data for name, data in self.payload.items()
                      if name != MANIFEST}
        self.identity = {name: sha256(data).hexdigest() for name, data in self.payload.items()}
        for name, data in self.payload.items():
            archive = out / 'lite-release' / name
            archive.parent.mkdir(parents=True, exist_ok=True)
            archive.write_bytes(data)

    def install(self):
        # Exclusive creation protects local files even if ModBuddy has
        # rebuilt the installed copy since the queue's initial preflight.
        require(self.manifest.read_bytes() == self.original, 'CSC manifest drift')
        for path, data in self.files.items():
            with path.open('xb') as stream:
                self.created[path] = data
                stream.write(data)
        replace(self.manifest, self.payload[self.manifest.name])

    def restore(self):
        current = self.manifest.read_bytes()
        if current != self.original:
            require(current == self.payload[self.manifest.name], 'CSC changed during the replay')
            replace(self.manifest, self.original)
        for path, data in self.created.items():
            require(path.read_bytes() == data, 'Preserve altered file for review: ' + str(path))
            path.unlink()
        self.created.clear()

    @staticmethod
    def verify(db, workshop, log):
        """Check selection and the actual native inputs before autoplay."""
        require(db.execute('SELECT Workshop FROM CSC_AI_LiteProfile').fetchall() == [(int(workshop),)],
                'ModInUse selected the wrong Lite policy')
        expected = 'CSC_LITE_WORKSHOP_START' if workshop else 'CSC_LITE_STANDALONE_START'
        require('CSC_AI_Lite: ' + expected in log and 'CSC_AI_Lite: CSC_LOCAL_CUE_INSTALLED' in log,
                'Shared gameplay context did not start')
        preferences = db.execute("""SELECT COUNT(*) FROM AiFavoredItems
            WHERE ListType='CSC_AI_RH_FIRST_PRODUCERS'""").fetchone()[0]
        require(bool(preferences) == workshop, 'Workshop preference leaked or is absent')
        for table in ('CSC_AI_LightInvestments', 'CSC_AI_LightSupply', 'CSC_AI_LiteInvestmentTypes'):
            require(db.execute('SELECT 1 FROM ' + table + ' LIMIT 1').fetchone(),
                    'Empty Lite catalogue: ' + table)
