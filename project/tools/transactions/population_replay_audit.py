"""Build a read-only FireTuner check from the *original* population script.

Run the generated chunk in a gameplay context between autoplay blocks.
Use the uninstrumented, pinned baseline as the input. The original catalogue,
global scans and rounding code provide the reference. No callbacks are
registered. Never run either real writer to correct state before comparing it.
"""
from pathlib import Path


def audit(source: str) -> str:
    # Cut before the first event registration and make the former public
    # refresh lexical to this command. Drop both mutation helpers completely.
    prefix, writer = source.split('local function CSC_WriteAmountBits(', 1)
    head, tail = prefix.split('local function CSC_SetPropertyIfChanged(', 1)
    reads = 'local function CSC_CityHasFunctioningBuilding('
    prefix = head + reads + tail.split(reads, 1)[1]
    publication = 'local function CSC_WriteReturnState('
    body = publication + writer.split(publication, 1)[1].split('function CSC_OnCustomerPopulationPlayerRefresh(', 1)[0]
    body = body.replace('function CSC_RefreshCustomerPopulationReturns()',
                        'local function scanReference()')
    if 'CSC_CreateReturnStates();' not in body or 'local function scanReference()' not in body:
        raise ValueError('Expected the pre-optimisation world scanner')
    result = prefix + r"""
local cities, reads, stale, population, rates, stacks = 0, 0, 0, 0, 0, 0
local function CSC_SetPropertyIfChanged(owner, name, expected)
    local value = owner:GetProperty(name) or 0
    reads = reads + 1
    if value ~= expected then
        stale = stale + 1
        if stale <= 8 then
            print('CSC_RETURN_MISMATCH', owner:GetX(), owner:GetY(), name, value, expected)
        end
    end
end
local function CSC_WriteAmountBits(city, plot, name, amount)
    if amount ~= 0 then
        if STAGE3_AMOUNT_PROPERTIES[name] then rates = rates + 1
        else stacks = stacks + 1 end
    end
    -- Check both mirrors even if the cached raw amount already matches.
    for _,owner in ipairs({city,plot}) do
        CSC_SetPropertyIfChanged(owner,name,amount)
        for _,bit in ipairs(AMOUNT_STACK_BITS) do
            CSC_SetPropertyIfChanged(owner,CSC_GetBitProperty(name,bit),CSC_GetBitValue(amount,bit))
        end
    end
end
""" + body + r"""
scanReference()
for _,player in ipairs(PlayerManager.GetAlive()) do
    for _,city in player:GetCities():Members() do
        cities = cities + 1
        population = population + city:GetPopulation()
    end
end
print('CSC_RETURN_AUDIT',Game.GetCurrentGameTurn(),cities,population,reads,stale,rates,stacks)
"""
    if ':SetProperty' in result or '.Add(' in result:
        raise ValueError('Unexpected writes or event registration in the reference')
    return result


def install(source: str) -> str:
    """Audit the T220–230 window at handoffs and selected gameplay events."""
    return 'function CSC_CheckPopulationReplay()\n' + audit(source) + r"""
end
-- Install after the gameplay listeners. Catch a local change before the
-- next global pass could hide a missed update. T225 can begin in gameplay
-- before the UI clock advances, so the return interval can include a check.
local checked = {}
local function sample(event)
    local turn = Game.GetCurrentGameTurn()
    if (turn == 220 or turn == 225) and not checked[turn] then
        checked[turn] = true
        print('CSC_RETURN_EVENT',turn,event)
        CSC_CheckPopulationReplay()
    end
end
Events.CityPopulationChanged.Add(function() sample('population') end)
Events.BuildingChanged.Add(function() sample('building') end)
print('CSC_RETURN_AUDIT_READY')
"""


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(audit(args.baseline.read_text(encoding='utf-8-sig')), encoding='utf-8')
