"""Exercise the actual release overlay on a throwaway pre-Lite package."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lite_release import LiteRelease, frozen_payload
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
