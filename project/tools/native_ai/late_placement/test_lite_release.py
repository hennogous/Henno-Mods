"""Exercise the actual release overlay on a throwaway pre-Lite package."""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lite_release import LiteRelease, PREVIEW, frozen_payload
import rhai5_delivery as delivery


class ReleaseQueueTests(unittest.TestCase):
    def test_retiring_one_build_preserves_diagnostics_and_measured_games(self):
        from rhai5_workshop_controls import check_release_queue
        with TemporaryDirectory() as folder:
            root = Path(folder)
            arm = root/'standalone-lite'/'old-arm'
            check_release_queue(root, arm, 'trial', 250)
            (root/'paused-releases.txt').write_text('prior\ntrial\n', encoding='utf-8-sig')
            for label, turn in [('trial2', 250), ('trial', 75), (None, 250)]:
                check_release_queue(root, arm, label, turn)
            with self.assertRaises(SystemExit) as exc:
                check_release_queue(root, arm, 'trial', 250)
            self.assertEqual(exc.exception.code, 75)
            self.assertFalse(arm.exists())
            arm.mkdir(parents=True)
            (arm/'measured.json').touch()
            check_release_queue(root, arm, 'trial', 250)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.install=self.base/'install'
        self.install.mkdir()
        for name in delivery.FILES:
            (self.install/name).parent.mkdir(parents=True,exist_ok=True)
        self.manifest=self.install/delivery.MANIFEST
        self.original=f"""<Mod id="{delivery.CSC}">
            <ActionCriteria/><InGameActions>
            <UpdateDatabase id="connector"><File>{delivery.CONNECTOR}</File></UpdateDatabase>
            <AddGameplayScripts id="main"><File>{delivery.ENTRY}</File></AddGameplayScripts>
            </InGameActions><Files/></Mod>""".encode()
        self.manifest.write_bytes(self.original)
        self.release=LiteRelease(self.manifest,self.base/'observations')

    def test_optional_ui_is_pinned_restored_and_never_deleted_as_a_new_file(self):
        from hashlib import sha256
        previous=self.install/PREVIEW
        previous.parent.mkdir(parents=True,exist_ok=True)
        previous.write_bytes(b'original')
        original=self.original.replace(b'<Files/>',f'<Files><File>{PREVIEW}</File></Files>'.encode())
        self.manifest.write_bytes(original)
        measured=self.base/'observations/lite-release'
        (measured/PREVIEW).parent.mkdir(parents=True,exist_ok=True)
        (measured/PREVIEW).write_bytes(b'new')
        identity={**self.release.identity,PREVIEW:sha256(b'new').hexdigest()}
        pin=self.base/'with-preview'
        frozen_payload(pin,original,identity,measured_files=measured)
        for rebuild in (False,True):
            folder=self.base/str(rebuild)
            trial=LiteRelease(self.manifest,folder,pin)
            self.assertEqual(trial.identity,identity)
            trial.install()
            self.assertEqual(previous.read_bytes(),b'new')
            self.assertEqual((folder/'original-adjacency-ui.lua').read_bytes(),b'original')
            if rebuild:
                previous.write_bytes(b'user build')
                with self.assertRaises(RuntimeError):
                    trial.restore()
                self.assertEqual(previous.read_bytes(),b'user build')
            else:
                trial.restore()
                self.assertEqual(previous.read_bytes(),b'original')
            self.assertEqual(self.manifest.read_bytes(),original)

    def test_partial_database_action_aborts_before_autoplay(self):
        # A Lua startup receipt can survive failure halfway through gameplay
        # SQL. Exercise the same checks as a pinned, standalone replay.
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile AS SELECT 0 Workshop;
            CREATE TABLE AiFavoredItems(ListType);
            CREATE TABLE CSC_AI_LightInvestments AS SELECT 4 Stage,'SELLER' BuildingType;
            CREATE TABLE CSC_AI_LightSupply AS SELECT 1;
            CREATE TABLE CSC_AI_LiteInvestmentTypes AS SELECT 1;
            CREATE TABLE Yields(YieldType,DefaultValue);
            CREATE TABLE CSC_AI_ServiceResearch AS SELECT 'TOPIC' Topic;
            CREATE TABLE Strategy_Priorities(StrategyType);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
        """)
        log='CSC_AI_Lite: CSC_LITE_STANDALONE_START\nCSC_AI_Lite: CSC_LOCAL_CUE_INSTALLED'
        def verify():
            self.release.verify(db,False,log)
        with self.assertRaisesRegex(RuntimeError,'Incomplete Lite customer'):
            verify()
        db.execute("INSERT INTO Yields VALUES ('YIELD_CSC_AI_CUSTOMER_SITE',6)")
        with self.assertRaisesRegex(RuntimeError,'signed customer'):
            verify()
        db.execute("INSERT INTO Yields VALUES ('YIELD_CSC_AI_SITE_PRIORITY',18)")
        db.executemany("INSERT INTO ModifierArguments VALUES (?,?,?)",[
            (sign,key,value) for sign in (-1,1) for key,value in
            [('YieldType','YIELD_CSC_AI_SITE_PRIORITY'),('Amount',sign)]])
        db.execute("INSERT INTO Strategy_Priorities VALUES ('CSC_AI_UNLOCK_TOPIC_1')")
        with self.assertRaisesRegex(RuntimeError,'Incomplete research'):
            verify()
        db.execute("INSERT INTO Strategy_Priorities VALUES ('CSC_AI_UNLOCK_TOPIC_2')")
        with self.assertRaisesRegex(RuntimeError,'Incomplete Stage 4'):
            verify()
        db.execute("INSERT INTO ModifierArguments VALUES ('CSC_AI_CLOSE_SELLER','BuildingType','SELLER')")
        verify()

    def test_identical_manifest_and_policy_for_both_stacks(self):
        self.release.install()
        for name, data in self.release.payload.items():
            self.assertEqual((self.install/name).read_bytes(),data)
            self.assertEqual((self.base/'observations/lite-release'/name).read_bytes(),data)
        self.release.restore()
        self.assertEqual(self.manifest.read_bytes(),self.original)
        self.assertFalse(any((self.install/name).exists() for name in delivery.FILES))
        other=LiteRelease(self.manifest,self.base/'next')
        self.assertEqual(other.identity,self.release.identity)

    def test_a_rebuild_during_staging_survives_cleanup(self):
        own=self.install/delivery.LUA
        own.write_bytes(b'user build')
        with self.assertRaises(FileExistsError):
            self.release.install()
        self.release.restore()
        self.assertEqual(self.manifest.read_bytes(),self.original)
        self.assertEqual(own.read_bytes(),b'user build')
        self.assertFalse((self.install/delivery.MARKER).exists())
        self.assertFalse((self.install/delivery.SQL).exists())

    def test_next_game_uses_identical_frozen_files_after_source_changes(self):
        pin=self.base/'release-example'
        original=frozen_payload(pin,self.original,self.release.identity)
        with patch.object(delivery,'package',side_effect=AssertionError('repackaged the source')):
            again=LiteRelease(self.manifest,self.base/'next',pin)
            self.assertEqual(again.payload,original)
            with self.assertRaisesRegex(RuntimeError,'different base'):
                frozen_payload(pin,b'<Mod/>')
            (pin/delivery.LUA).write_bytes(b'changed')
            with self.assertRaisesRegex(RuntimeError,'Frozen release changed'):
                frozen_payload(pin,self.original)

    def test_select_completed_game_without_reading_working_tree(self):
        self.release.install()
        archived=self.base/'observations/lite-release'
        with patch.object(delivery,'package',side_effect=AssertionError('repackaged the source')):
            payload=frozen_payload(self.base/'selected',self.original,self.release.identity,
                                   measured_files=archived)
            self.assertEqual(payload,self.release.payload)
            (archived/delivery.LUA).write_bytes(b'different planner')
            with self.assertRaisesRegex(RuntimeError,'Files differ'):
                frozen_payload(self.base/'other',self.original,self.release.identity,
                               measured_files=archived)
        self.assertFalse((self.base/'other').exists())
