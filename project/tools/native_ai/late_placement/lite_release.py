"""Use the main mod's Lite actions on a frozen, pre-Lite benchmark build.

Both stacks get identical files. Only Civ's ModInUse evaluation should tell
them apart. Keep copies with the observations so an interrupted game can
only resume on the exact same Lua, database, selector and manifest.
"""
from hashlib import sha256
import json
from tempfile import TemporaryDirectory
from pathlib import Path

from driver import require
from mature_guidance_replay import replace

# A normal Lite pin adds three files to a pre-Lite CSC installation.
# An explicitly measured preview optimization also exercises the existing
# UI bridge. That file belongs to the underlying mod and must be restored.
PREVIEW = 'Lua_UI/Adjacencies/CSC_AdjacencyUI.lua'


def frozen_payload(directory, original, expected=None, *, measured_files=None):
    """Keep a single candidate for the series while the ModBuddy source moves on."""
    from rhai5_delivery import FILES, MANIFEST, package
    with_preview = (directory/PREVIEW).is_file() or PREVIEW in (expected or {})
    names = (*FILES, PREVIEW, MANIFEST) if with_preview else (*FILES, MANIFEST)
    if not directory.exists():
        # A holdout must replay the bytes that earned selection even when
        # the working tree already contains the next experiment.
        if measured_files is None:
            payload = package(original, trace=True)
        else:
            require(expected is not None, 'The measured game must identify its release')
            payload = {name:(measured_files/name).read_bytes() for name in names}
        hashes = {name: sha256(payload[name]).hexdigest() for name in names}
        require(expected is None or expected == hashes, 'Files differ from this named release')
        # Publish only a complete package. A launcher arriving concurrently
        # reads and validates the copy that won the directory rename.
        with TemporaryDirectory(dir=directory.parent) as temp:
            stage = Path(temp)/'release'
            for name in names:
                dest = stage/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(payload[name])
            (stage/'identity.json').write_text(json.dumps(dict(
                base=sha256(original).hexdigest(), files=hashes)), encoding='utf8')
            try:
                stage.rename(directory)
            except FileExistsError:
                pass
    receipt = json.loads((directory/'identity.json').read_text(encoding='utf8'))
    require(receipt['base'] == sha256(original).hexdigest(), 'Frozen release has a different base mod')
    payload = {name: (directory/name).read_bytes() for name in names}
    hashes = {name: sha256(data).hexdigest() for name,data in payload.items()}
    require(hashes == receipt['files'] and (expected is None or expected == hashes),
            'Frozen release changed')
    return payload


class LiteRelease:
    def __init__(self, manifest, out, pin=None):
        from rhai5_delivery import package, MANIFEST
        self.manifest = manifest
        self.original = manifest.read_bytes()
        if pin is None:
            self.payload = package(self.original, trace=True)
        else:
            receipt = pin.with_suffix('.json')
            expected = json.loads(receipt.read_text(encoding='utf-8-sig')) if receipt.is_file() else None
            self.payload = frozen_payload(pin,self.original,expected)
        self.created = {}
        require(manifest.name == MANIFEST and list(self.payload)[-1] == MANIFEST,
                'Install the correct CSC manifest last')
        self.files = {manifest.parent / name: data for name, data in self.payload.items()
                      if name not in (MANIFEST, PREVIEW)}
        self.preview = manifest.parent/PREVIEW
        self.original_preview = None
        self.preview_installed = False
        if PREVIEW in self.payload:
            require(PREVIEW.encode() in self.original, 'Base manifest does not load the preview')
            self.original_preview = self.preview.read_bytes()
            # Keep the original with the session for recovery after a host
            # interruption. Never overwrite an earlier recovery copy.
            out.mkdir(parents=True,exist_ok=True)
            with (out/'original-adjacency-ui.lua').open('xb') as backup:
                backup.write(self.original_preview)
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
        if self.original_preview is not None:
            require(self.preview.read_bytes()==self.original_preview, 'Preview changed before staging')
            replace(self.preview,self.payload[PREVIEW])
            self.preview_installed = True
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
        if self.preview_installed:
            current = self.preview.read_bytes()
            if current!=self.original_preview:
                require(current==self.payload[PREVIEW], 'Preserve changed UI preview for review')
                replace(self.preview,self.original_preview)
            self.preview_installed = False

    def verify(self, db, workshop, log):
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
        # A failed SQL action can leave the early tables and Lua context
        # intact. Verify the end of each section promised by this pin.
        # Historical controls predate Service research and still need to run.
        from rhai5_delivery import SQL
        definitions=self.payload[SQL]
        if b'YIELD_CSC_AI_CUSTOMER_SITE' in definitions:
            require(db.execute("SELECT 1 FROM Yields WHERE YieldType='YIELD_CSC_AI_CUSTOMER_SITE'").fetchone(),
                    'Incomplete Lite customer rules')
        if b'YIELD_CSC_AI_SITE_PRIORITY' in definitions:
            priority=db.execute("""SELECT DISTINCT y.DefaultValue,CAST(a.Value AS INTEGER)
                FROM ModifierArguments u JOIN Yields y ON y.YieldType=u.Value
                JOIN ModifierArguments a USING(ModifierId)
                WHERE u.Name='YieldType' AND u.Value='YIELD_CSC_AI_SITE_PRIORITY'
                AND a.Name='Amount' ORDER BY 2""").fetchall()
            require(priority==([] if workshop else [(18,-1),(18,1)]),
                    'Unexpected signed customer weights: '+str(priority))
        if not workshop and b'CREATE TABLE CSC_AI_ServiceResearch' in definitions:
            require(db.execute('SELECT 1 FROM CSC_AI_ServiceResearch LIMIT 1').fetchone(),
                    'Empty Lite research catalogue')
            missing=db.execute("""SELECT DISTINCT r.Topic FROM CSC_AI_ServiceResearch r
                WHERE (SELECT COUNT(*) FROM Strategy_Priorities s WHERE s.StrategyType IN
                    ('CSC_AI_UNLOCK_'||r.Topic||'_1','CSC_AI_UNLOCK_'||r.Topic||'_2')) <> 2""").fetchall()
            require(not missing,'Incomplete research strategies: '+str(missing))
        if not workshop and b'CSC_AI_PairedInvestments' in definitions:
            missing=db.execute("""SELECT DISTINCT i.BuildingType FROM CSC_AI_LightInvestments i
                WHERE i.Stage=4 AND NOT EXISTS (SELECT 1 FROM ModifierArguments a
                    WHERE a.ModifierId='CSC_AI_CLOSE_'||i.BuildingType AND a.Name='BuildingType'
                    AND a.Value=i.BuildingType)""").fetchall()
            require(not missing,'Incomplete Stage 4 closing rules: '+str(missing))
