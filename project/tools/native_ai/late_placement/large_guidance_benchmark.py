"""Run the qualified three-way CSC benchmark on one pinned opening."""
import argparse
import shutil
import time
from pathlib import Path

from driver import load, require, sha, write_json
from full_game_results import economy
from lightweight_guidance import replay
from lightweight_results import compare


def run(root, reference, roster_source, seed, lite_restore_profile=None,lite_resume_save=None,
        full_resume_save=None, after=None):
    study = load(reference / 'study.json')
    game = load(roster_source)['game']
    endpoint = game['endpoint']
    require((game['size'], game['speed'], len(game['roster']), endpoint) in
            [('large','standard',10,500), ('small','online',6,200)], 'Unexpected benchmark format')
    game.update(game_seed=seed + 1)
    study.update(seeds=[seed], endpoint=endpoint)
    if endpoint == 200:
        study['comparison'] = 'Stock, qualified responsive AI Lite and AI Full on Small Continents, Online.'
    study['pins']['seeds'] = {str(seed): game}
    root.mkdir(parents=True, exist_ok=True)
    if (root / 'study.json').exists():
        require(load(root / 'study.json') == study, 'Saved benchmark configuration differs')
    else:
        write_json(root / 'study.json', study)
    if after:
        print('Waiting for completed predecessor',after,flush=True)
        while not (after/'comparison.json').is_file():
            time.sleep(15*60)
    package = Path(study['pins']['packages']['csc']['path'])
    qualification = load(reference / 'qualification-package.json')

    def verify_package():
        differences = [name for name, digest in qualification.items() if sha(package / name) != digest]
        require(not differences, 'Installed CSC differs from qualified package: ' + ', '.join(differences))

    verify_package()
    shutil.copyfile(reference / 'candidate.modinfo', root / 'candidate.modinfo')
    fixture = reference / '281126037'
    # Reuse the actual published qualification switches for each arm. The
    # protocol also pins the generated Lite SQL/Lua bytes independent of seed.
    native = load(fixture / 'lite-responsive-trade-t200' / 'protocol.json')
    options = {k: native[k] for k in ('deposit_cues', 'layout_floor', 'frontier',
               'release_ambiguous_floor', 'vocabulary', 'service_guidance', 'chain_opportunities',
               'supply_guard', 'customer_standing', 'operating_customer', 'responsive_reviews',
               'city_buildings', 'producer_value')}
    folder = root / str(seed)
    if lite_restore_profile is not None:
        require(lite_restore_profile.is_file(), 'Missing original player profile')
        options['restore_profile'] = lite_restore_profile
    options['resume_save'] = lite_resume_save
    arms = [('prepare', 'opening', {}), ('stock', f'stock-t{endpoint}', {}),
            ('native', f'lite-t{endpoint}', options), ('prepare-advanced', 'prepare-advanced', {}),
            ('advanced', f'full-t{endpoint}', dict(ce_opening=True, as_installed=True, deposit_cues=True,
                                           resume_save=full_resume_save))]
    for mode, label, flags in arms:
        opening = mode.startswith('prepare')
        receipt = folder / label / ('checkpoint.json' if opening else 'measured.json')
        if not receipt.is_file():
            recovery = root / (label + '-recovery.json')
            if recovery.exists() and not opening:
                paths = load(recovery)
                flags.update(resume_save=Path(paths['save']), restore_profile=Path(paths['preferences']))
            verify_package()
            print('Starting', label, flush=True)
            replay(root, seed, mode, 1 if opening else endpoint, label=label, **flags)
        require(receipt.is_file(), 'Missing ' + str(receipt))
        if mode == 'native':
            actual = load(folder / label / 'protocol.json')
            require(all(actual[k] == native[k] for k in ('gameplay_sha256', 'active_sha256')),
                    'Lite differs from the qualified treatment')
        print('Verified', label, flush=True)
    verify_package()
    folders = [folder / name for mode, name, _ in arms if not mode.startswith('prepare')]
    # Each arm has validated its full census and saved its usable timing
    # intervals. An endpoint autosave may precede the final UI clock.
    result = compare(folders)
    for arm in folders:
        result['arms'][arm.name][f'ai_economy_at_{endpoint}'] = economy(arm / f'full-census-{endpoint}.json')[0]
    write_json(root / 'comparison.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('reference', type=Path)
    parser.add_argument('roster_source', type=Path)
    parser.add_argument('seed', type=int)
    parser.add_argument('--lite-restore-profile', type=Path)
    parser.add_argument('--lite-resume-save', type=Path)
    parser.add_argument('--full-resume-save', type=Path)
    parser.add_argument('--after', type=Path, help='Wait for the preceding trio to finish before using Civ')
    run(**vars(parser.parse_args()))
