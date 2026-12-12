from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from driver import load, sha, write_json
from large_guidance_benchmark import recovery_flags
from surviving_observer import archive_for_recovery, recovery_handoff


class ObserverRecoveryTests(unittest.TestCase):
    def test_return_seat_changes_before_the_last_live_sample(self):
        # T153 was still active on the first attempt. On reload the same
        # observer died before the controller could hand back control.
        self.assertEqual(recovery_handoff(150,153),151)
        for last in (None,150,151):
            self.assertEqual(recovery_handoff(150,last),150)

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.arm = root/'full'
        self.arm.mkdir()
        self.recovery = root/'full-recovery.json'
        write_json(self.arm/'session-closed.json', {'verified':True})
        write_json(self.arm/'original-preferences.json', {})
        write_json(self.arm/'protocol.json', {'turn':250})

    def record_elimination(self, last_live):
        autosaves = []
        for turn in (95,100,104):
            file = self.arm/f'AutoSave_{turn:04d}.Civ6Save'
            file.write_bytes(f'CIV6 {turn}'.encode())
            autosaves.append(dict(turn=turn,archive=str(file),status='archived',sha256=sha(file)))
        write_json(self.arm/'observer-eliminated.json', dict(last_live_turn=last_live,autosaves=autosaves))

    def test_select_latest_boundary_with_both_clock_and_service_observations(self):
        self.record_elimination(104)
        (self.arm/'previous-Lua.log').write_text(
            'PlotInfo: CSC_GUIDANCE_CLOCK 95 120.5\n'
            'PlotInfo: CSC_MILESTONE_SERVICE_END\t95\t0\t0\n', encoding='utf-8')
        (self.arm/'Lua.log').write_text('PlotInfo: CSC_GUIDANCE_CLOCK 100 140.5\n',encoding='utf-8')
        with patch('surviving_observer.native_inventory',return_value=[]):
            archive_for_recovery(self.arm,self.recovery)
        flags = recovery_flags(load(self.recovery))
        self.assertTrue(flags['surviving_observer'])
        self.assertEqual(flags['resume_save'].name,'interrupted-T95.Civ6Save')
        self.assertEqual(flags['resume_save'].read_bytes(),b'CIV6 95')
        interrupted = flags['resume_save'].parent/'interrupted-Lua.log'
        self.assertIn('CSC_GUIDANCE_CLOCK 100',interrupted.read_text())
        self.assertFalse(self.arm.exists())

    def test_reject_changed_save_before_renaming_the_attempt(self):
        self.record_elimination(101)
        (self.arm/'Lua.log').write_text(
            'PlotInfo: CSC_MILESTONE_SERVICE_END\t100\t0\t0\n'
            'PlotInfo: CSC_GUIDANCE_CLOCK 100 140.5\n', encoding='utf-8')
        (self.arm/'AutoSave_0100.Civ6Save').write_bytes(b'CIV6 changed')
        with patch('surviving_observer.native_inventory',return_value=[]):
            with self.assertRaisesRegex(RuntimeError,'differs from its receipt'):
                archive_for_recovery(self.arm,self.recovery)
        self.assertTrue(self.arm.is_dir())
        self.assertFalse(self.recovery.exists())

    def test_keep_existing_arm_when_native_owner_remains(self):
        with patch('surviving_observer.native_inventory',return_value=[{'pid':1}]):
            with self.assertRaisesRegex(RuntimeError,'must close and restore settings'):
                archive_for_recovery(self.arm,self.recovery)
        self.assertTrue(self.arm.is_dir())
        self.assertFalse(self.recovery.exists())

    def test_find_measured_boundary_in_legacy_autosave_rotation(self):
        write_json(self.arm/'observer-eliminated.json',dict(last_live_turn=104,autosaves=[]))
        write_json(self.arm/'launch-bootstrap.json',dict(time=time.time()-60))
        (self.arm/'Lua.log').write_text(
            'PlotInfo: CSC_MILESTONE_SERVICE_END\t100\t0\t0\n'
            'PlotInfo: CSC_GUIDANCE_CLOCK 100 140.5\n', encoding='utf-8')
        saves = self.arm.parent/'Saves'
        (saves/'auto').mkdir(parents=True)
        (saves/'auto'/'AutoSave_0100.Civ6Save').write_bytes(b'CIV6 100')
        with patch('surviving_observer.native_inventory',return_value=[]):
            recovered = archive_for_recovery(self.arm,self.recovery,saves)
        self.assertEqual(Path(recovered['save']).read_bytes(),b'CIV6 100')

    def test_stall_skips_the_popup_turn_and_checks_observer_budget(self):
        write_json(self.arm/'launch-bootstrap.json',dict(time=time.time()-60))
        write_json(self.arm/'preferences-restored.json',dict(verified=True))
        status=dict(turn=190,target=195,remaining=5,active=True,local_player=-1,player0_human=False)
        saves=self.arm.parent/'Saves'
        (saves/'auto').mkdir(parents=True)
        with (self.arm/'Lua.log').open('w') as log:
            for turn in (185,190):
                log.write(f'CSC_MILESTONE_SERVICE_END {turn} 0 0\nCSC_GUIDANCE_CLOCK {turn} 120.5\n')
                (saves/'auto'/f'AutoSave_{turn:04d}.Civ6Save').write_bytes(f'CIV6 {turn}'.encode())
        with patch('surviving_observer.native_inventory',return_value=[]):
            for invalid in [dict(remaining=4),dict(local_player=0),dict(active=False)]:
                write_json(self.arm/'live-status.json',dict(status,**invalid))
                with self.assertRaisesRegex(RuntimeError,'handoff'):
                    archive_for_recovery(self.arm,self.recovery,saves,stalled_handoff=True)
            write_json(self.arm/'live-status.json',status)
            result=archive_for_recovery(self.arm,self.recovery,saves,stalled_handoff=True)
        self.assertEqual(recovery_flags(result)['resume_save'].read_bytes(),b'CIV6 185')
        self.assertTrue(result['surviving_observer'])
