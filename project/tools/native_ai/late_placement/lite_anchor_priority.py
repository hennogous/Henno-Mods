"""Freeze a one-variable cross-industry comparison on the exchange2 opening."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, read, require
from lite_release import frozen_payload
from rhai5_delivery import LUA


def build(script):
    # Keep the original site proposal in the trace. An additional receipt
    # names the actual final band immediately before publishing the flags.
    before = b'local function reviewCity(chosen,chosenCenter,id,turn)'
    publish = b'        update(chosen,chosenCenter,id,profile,cue,turn)'
    survey = b'    local proposals={}'
    choose = b'            cue = pairPolicy.choose(sites,chosen,id,profile,turn)'
    for key in (before, publish, survey, choose):
        require(script.count(key)==1, 'Check exchange2 diagnostic boundary '+key.decode())
    return (script.replace(before,read(HERE/'lite_anchor_priority.lua').encode()+b'\n'+before)
            .replace(survey,survey+b'\n    local surveyed={}')
            .replace(choose,choose+b'\n            surveyed[profile.district.Index]=sites')
            .replace(publish,b"""        local reduced,removed=anchorPriority(snapshot,id,profile,surveyed[ix],cue,proposals)
        if reduced then
            print('CSC_TEST_ANCHOR_PRIORITY',turn,id,chosen:GetID(),ix,cue.target,cue.gain,reduced.gain,removed)
            cue=reduced
        end
"""+publish))


def pin(root):
    manifest=(root/'candidate.modinfo').read_bytes()
    files=frozen_payload(root/'release-exchange2',manifest)
    files[LUA]=build(files[LUA])
    expected={name:sha256(data).hexdigest() for name,data in files.items()}
    with TemporaryDirectory() as temp:
        for name,data in files.items():
            path=Path(temp)/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        # Preserve the measured UI-only version and its inactive offer.
        frozen_payload(root/'release-exchange2priorityQ',manifest,expected,measured_files=Path(temp))
    return expected[LUA]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    print(pin(parser.parse_args().root))
