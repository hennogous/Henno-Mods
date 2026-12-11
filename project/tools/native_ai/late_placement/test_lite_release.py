"""Exercise the actual release overlay on a throwaway pre-Lite package."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lite_release import LiteRelease
import rhai5_delivery as delivery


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
