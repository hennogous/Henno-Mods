"""Audit repeated standalone Lite customer suggestions against actual districts.

A case is a player, city and district type. Count one opportunity even if the
city changes its target or several sellers want the same district. Plot matches
are a measure of execution. A different plot can still serve another Quarter.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path


def contract_segments(folder):
    """Keep the original production history up to a saved turn's start.

    The controller joins Lua observations when it changes observer. Native
    contracts live in separate CSV files. The AI decisions on that boundary
    belong to the resumed game, including where execution diverges.
    """
    receipt = folder/'resumed.json'
    if receipt.is_file():
        recovery = json.loads(receipt.read_text(encoding='utf-8-sig'))
        prior = folder.parent/Path(recovery['prior']).name
        yield prior, 0, recovery['turn']
        yield folder, recovery['turn'], None
    else:
        yield folder, 0, None


def strategy_lines(folder, filename):
    """Keep strategy and research rows on the same clock as the contracts.

    An autosave begins before the AI decisions for that turn. A later
    shutdown can leave several extra turns of old decisions in the archive.
    Preserve the earlier activation state but take the saved turn itself
    from the new game. These three native logs have a numeric first field
    and no multiline records. Fail on missing segments rather than silently
    classifying earlier requests as ignored.
    """
    for path,start,stop in contract_segments(Path(folder)):
        with (path/filename).open(encoding='utf-8-sig',errors='replace') as stream:
            for line in stream:
                field=line.partition(',')[0].strip()
                if field.isdigit() and start<=int(field) and (stop is None or int(field)<stop):
                    yield line


def district_strategy_history(folder):
    """Keep actual native strategy changes distinct from Lua demand events."""
    history = defaultdict(list)
    for path,start,stop in contract_segments(folder):
        source = path/'AI_Victories.csv'
        if not source.exists():
            return {}
        with source.open(encoding='utf-8-sig',errors='replace') as stream:
            for record in csv.reader(stream,skipinitialspace=True):
                if len(record)<4 or not record[0].isdigit() or not record[1].isdigit():
                    continue
                turn,player = int(record[0]),int(record[1])
                key,state = record[2].strip(),record[3].strip()
                if (start<=turn and (stop is None or turn<stop)
                        and key.startswith('CSC_AI_WANT_DISTRICT_') and state in ('Following','Stopped')):
                    history[player,key.removeprefix('CSC_AI_WANT_')].append((turn,state))
    return history


def district_contracts(folder):
    """Share the nomination clock across successful sales and lost suppliers."""
    offers = defaultdict(list)
    submitted = defaultdict(set)
    selected = defaultdict(set)
    for path,first_turn,limit in contract_segments(folder):
        with (path/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
            for record in csv.reader(stream):
                r = [cell.strip() for cell in record]
                if len(r)<8 or not r[0].isdigit() or not r[1].isdigit():
                    continue
                t=int(r[0])
                if t<first_turn or (limit is not None and t>=limit):
                    continue
                pid=int(r[1])
                if len(r)>10 and r[5]=='SUBMITTED' and r[8].startswith('DISTRICT_'):
                    offers[pid,r[2]].append((t,r[8],r[9],r[10]))
                    if r[4].startswith('CONTRACT '):
                        submitted[pid,r[2],r[8],r[4]].add(t)
                elif r[5].startswith('DISTRICT_') and r[7].startswith('CONTRACT '):
                    selected[pid,r[2],r[5],t].add(r[7])
    return offers, submitted, selected


def winning_request(player, name, host, start, submitted, selected):
    """Only join the unique selection at foundation to its own earlier request."""
    winners = selected.get((player,name,host,start),set())
    winner = next(iter(winners)) if len(winners)==1 else None
    bids = submitted.get((player,name,host,winner),set())
    return winner, min((t for t in bids if t<=start),default=None) if winner else None


def opportunities(folder, through=250, followup=30, *, min_reviews=2, shared_turns=None):
    """Keep the repeated-offer series comparable, optionally include fast decisions.

    The recipient district ID identifies the physical link even for a customer
    of another city's producer. Restrict benefit counts to observed, complete
    readings. A nomination or mere adjacency cannot create Service turns here.
    """
    names = defaultdict(set)
    kinds, founded, done = {}, {}, {}
    plans = defaultdict(list)
    forecasts = defaultdict(set)
    anticipating = set()
    hosts = defaultdict(set)
    prices = {}
    sellers = defaultdict(set)
    districts = defaultdict(set)
    shared_sites = defaultdict(set)
    shared_prices = {}
    prepared = defaultdict(set)
    links = defaultdict(set)
    readings = set()
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if '\t' not in line:
                continue
            prefix, *a = line.strip().split('\t')
            tag = prefix.split(': ')[-1]
            if tag in ('CSC_VOCAB_SITE','CSC_READY_YIELD') and a[3].startswith('LOC_'):
                names[int(a[1]),int(a[2])].add(a[3])
            elif tag == 'CSC_QUARTER_WATCH_DISTRICT_INDEX':
                row = dict(x.split('=',1) for x in a)
                kinds[int(row['index'])] = row['districtType']
            elif tag == 'CSC_MILESTONE_SERVICE_END':
                t,_,unresolved = map(int,a)
                if not unresolved and t<=through and (shared_turns is None or t in shared_turns):
                    readings.add(t)
            elif tag == 'CSC_MILESTONE_SERVICE_LINK':
                t,p,_,_,service,source,receiver = a
                links[int(p),receiver].add((int(t),source,service))
            elif tag == 'CSC_LITE_SITE_PRICE':
                t,p,c,host,plot,_,weight,confident = a
                prices[int(p),int(c),host,int(t),int(plot)] = int(weight),confident=='true'
            elif tag == 'CSC_LITE_SHARED_PRICE':
                t,p,c,host,plot,peer,_ = a
                shared_prices[int(p),int(c),host,int(t),int(plot)] = int(peer)
            elif tag == 'CSC_LITE_SHARED_CUSTOMER_SITES':
                t,p,c,host,plot,peers = a
                shared_sites[int(p),int(c),host,int(t),int(plot)].update(map(int,peers.split(',')))
            elif tag == 'CSC_QUARTER_WATCH_SITE':
                row = dict(x.split('=',1) for x in a)
                site = tuple(int(row[k]) for k in ('player','city','district','plot'))
                districts[site].add((int(row['turn']),row['districtID']))
            elif tag == 'CSC_LITE_EXCHANGE':
                t,p,c,_,seller,q,source,ix,plot,_,_,step = a
                # The saved plan can refer to an empty Quarter site. Only
                # a real seller in a customer step can explain a live sale.
                if step=='customer' and int(ix) in kinds:
                    key = int(p),int(c),kinds[int(ix)],int(t),int(plot)
                    sellers[key].add((int(p),int(seller),int(q),int(source)))
            elif tag == 'CSC_LITE_CUSTOMER_INVESTMENT':
                t,p,c,host,plot,availability,basis = a
                hosts[int(t),int(p),int(c),int(plot)].add(host)
                if availability=='prepared' and basis=='working_supply' and int(t)<=through:
                    prepared[int(p),int(c),host].add((int(t),int(plot)))
                if availability=='available' and basis=='working_supply' and int(t)<=through:
                    plans[int(p),int(c),host].append((int(t),int(plot)))
            elif tag == 'CSC_LITE_FUTURE_BUYER':
                t,p,c,plot,building = a
                forecasts[int(t),int(p),int(c),int(plot)].add(building)
            elif tag == 'CSC_LITE_BUYER_BEFORE_SELLER':
                t,p,c,plot,building = a
                anticipating.add((int(t),int(p),int(c),int(plot),building))
            elif tag == 'CSC_QUARTER_WATCH_OTHER_DISTRICT':
                row = dict(x.split('=',1) for x in a)
                key = int(row['player']),int(row['city']),kinds[int(row['district'])]
                t = int(row['turn'])
                if t>through:
                    continue
                if row['event']=='foundation':
                    founded.setdefault(key,(t,int(row['plot']),row['districtID']))
                if row['complete']=='true':
                    done.setdefault((key,row['districtID']),t)

    # The native production file supplies city names, the watcher supplies
    # city IDs. Keep uncertain joins out of the contract denominator.
    owners = Counter((p,n) for (p,_),aliases in names.items() for n in aliases)
    offers, submitted, selected = district_contracts(folder)
    strategies = district_strategy_history(folder)

    for key,events in sorted(plans.items()):
        p,c,host = key
        start,tile,district = founded.get(key,(None,None,None))
        events = sorted(set((t,i) for t,i in events if start is None or t<=start))
        if not events or len({t for t,_ in events})<min_reviews or events[0][0]>through-followup:
            continue
        first, last = events[0][0], events[-1][0]
        aliases = names[p,c]
        name = next(iter(aliases)) if len(aliases)==1 else None
        if owners[p,name]!=1:
            name=None
        # Allow a short tail for the next native comparison. Orders before
        # first readiness (or outside that tail) are separately inspectable.
        end = min(start or through,last+12)
        trials = [r for r in offers[p,name] if first<=r[0]<=end]
        # A city can retarget the same plot. Join an offer only to an
        # unambiguous district from that review turn. Keep later nominations
        # separate so an earlier contract cannot count as follow-through.
        buyers = [(t,i,b) for t,i in events if hosts[t,p,c,i]=={host}
                  for b in sorted(forecasts.get((t,p,c,i),()))]
        later = [r for r in trials if buyers and r[0]>=buyers[0][0] and r[1]==host]
        # A change in the review cadence can remove the second observation
        # even when the first offer succeeds. Keep the date of the first
        # signed upgrade and its target independently of subsequent retries.
        upgrades = [(t,i) for t,i in events if prices.get((p,c,host,t,i),(0,False))[0]>0]
        # A shared site can receive a price without authorizing an
        # investment forecast. Keep the actual eligibility bit alongside
        # the independently observed future buyer, even for an unbuilt host.
        confident = [t for t,i in events if prices.get((p,c,host,t,i),(0,False))[1]]
        working = sorted((t,source,service) for t,source,service in links.get((p,district),())
                         if start is not None and t>=start and t in readings)
        # A T93 foundation can use a contract submitted on T91. A T92
        # match in the city preview can then be too late. Keep the saved
        # contract number, rather than assuming the last offer was chosen.
        winner, nomination = winning_request(p,name,host,start,submitted,selected)
        guidance = sorted(set(events) | {(t,i) for t,i in prepared[key] if t<=(start or through)})
        # A prepared site can attract investment, but only a buildable
        # district gets a buyer. Flag the last working-supply suggestion
        # before the winning request. A later one can change seller or
        # target. This measures timing, not the lifetime of the modifier.
        early = [(t,i,b) for t,i,b in buyers if (t,p,c,i,b) in anticipating]
        first_cue = guidance[0][0]
        prior = [(t,i) for t,i in guidance if nomination is not None and t<nomination]
        latest = prior[-1] if prior else None
        early_prior = any((t,i)==latest for t,i,_ in early)
        # A target can survive even as the clues change underneath it.
        # Weight zero means no additional price pass was logged. An exact
        # solver term can still have the ordinary six-weight private yield.
        last_price = prices.get((p,c,host,*latest)) if latest else None
        # A district may take deliveries from several Quarters. Measure
        # the proposed link separately from all benefits at that recipient.
        # A peer must actually receive positive spill before it counts.
        cue = (p,c,host,*latest) if latest else None
        peer = shared_prices.get(cue)
        peer_used = peer is not None and peer==tile and tile in shared_sites.get(cue,())
        seller = None
        if cue and len(sellers.get(cue,()))==1:
            site, = sellers[cue]
            ids = {i for t,i in districts[site] if t<=latest[0]}
            if len(ids)==1:
                seller, = ids
        seller_turns = [t for t,source,_ in working if source==seller]
        # Include cities that never submitted a contract. Group by the
        # first early forecast, so a change of plans cannot move a failed
        # cross-city proposal into the local denominator. Only count turns
        # delivered by this physical seller to the actual recipient.
        early_origin, early_source, early_turns = None, None, 0
        if early:
            t,i,_ = early[0]
            sources = sellers.get((p,c,host,t,i),())
            early_origin = 'unknown'
            if len(sources)==1:
                site, = sources
                early_origin = 'same_city' if site[1]==c else 'cross_city'
                ids = {identity for when,identity in districts[site] if when<=t}
                if len(ids)==1:
                    early_source, = ids
                    early_turns = sum(source==early_source for _,source,_ in working)
        # The player-wide strategy can be renewed by another city. Report
        # the last state before nomination to avoid ordering events across
        # different logs within a single turn.
        prior_state = next(((t,state) for t,state in reversed(strategies.get((p,host),()))
                            if nomination is not None and t<nomination),None)
        timing = None if nomination is None else (
            'before' if first_cue<nomination else 'same_turn' if first_cue==nomination else 'after')
        yield dict(player=p,city=c,name=name,host=host,first=first,last=last,
                   reviews=len(events),repeat=first!=last,targets=sorted({i for _,i in events}),
                   first_cue=first_cue,winning_request=nomination,offer_timing=timing,
                   last_prior_cue=latest,matching_prior=bool(latest and latest[1]==tile),
                   last_prior_price=last_price[0] if last_price else None,
                   shared_price_peer=peer,shared_peer_used=peer_used,
                   planned_seller=seller,planned_seller_turns=len(seller_turns),
                   planned_seller_first=min(seller_turns,default=None),
                   last_prior_strategy=prior_state,
                   first_confident=confident[0] if confident else None,
                   first_upgrade=upgrades[0][0] if upgrades else None,
                   upgraded_match=any(i==tile for _,i in upgrades),
                   first_service=working[0][0] if working else None,service_turns=len(working),
                   buyer_before_seller=early,early_buyer_prior=early_prior,
                   early_origin=early_origin,early_source=early_source,early_turns=early_turns,
                   future_buyers=buyers, submitted_from_offer=later[0][0] if later else None,
                   submitted=any(r[1]==host for r in trials) if name else None,
                   contracts=trials,foundation=start,plot=tile,
                   exact=any(tile==i for _,i in events),completion=done.get((key,district)))


def early_conversion(rows):
    """Split the first buyer-before-seller forecast by the producer's city.

    The final recipient can work with an entirely different Quarter.
    Preserve the original pairing even when the urban plan changes.
    """
    result = {}
    for origin in ('same_city','cross_city','unknown'):
        cases = [r for r in rows if r['early_origin']==origin]
        result[origin] = dict(
            opportunities=len(cases), identified=sum(r['early_source'] is not None for r in cases),
            before_request=sum(r['winning_request'] is not None and
                               r['buyer_before_seller'][0][0]<r['winning_request'] for r in cases),
            founded=sum(r['foundation'] is not None for r in cases),
            first_tile=sum(r['plot']==r['buyer_before_seller'][0][1] for r in cases),
            served=sum(r['early_turns']>0 for r in cases), turns=sum(r['early_turns'] for r in cases))
    return result


def totals(rows):
    return dict(opportunities=len(rows),identified=sum(bool(r['name']) for r in rows),
                before_request=sum(r['offer_timing']=='before' for r in rows),
                same_turn=sum(r['offer_timing']=='same_turn' for r in rows),
                after_request=sum(r['offer_timing']=='after' for r in rows),
                matching_prior=sum(r['matching_prior'] for r in rows),
                upgraded=sum(r['first_upgrade'] is not None for r in rows),
                upgraded_match=sum(r['upgraded_match'] for r in rows),
                priced_before_request=sum(bool(r['last_prior_price']) for r in rows),
                priced_before_request_match=sum(bool(r['last_prior_price']) and r['matching_prior'] for r in rows),
                shared_price_before_request=sum(r['shared_price_peer'] is not None for r in rows),
                shared_alternate_used=sum(r['shared_peer_used'] for r in rows),
                seller_identified=sum(r['planned_seller'] is not None for r in rows),
                seller_served=sum(r['planned_seller_first'] is not None for r in rows),
                seller_turns=sum(r['planned_seller_turns'] for r in rows),
                operating=sum(r['first_service'] is not None for r in rows),
                operating_by_150=sum((r['first_service'] or 9999)<=150 for r in rows),
                service_turns=sum(r['service_turns'] for r in rows),
                service_turns_on_target=sum(r['service_turns'] for r in rows if r['exact']),
                with_forecast=sum(bool(r['future_buyers']) for r in rows),
                buyer_before_seller=sum(bool(r['buyer_before_seller']) for r in rows),
                early_buyer_prior=sum(r['early_buyer_prior'] for r in rows),
                early_buyer_matched=sum(r['early_buyer_prior'] and r['matching_prior'] for r in rows),
                early_buyer_seller_turns=sum(r['planned_seller_turns'] for r in rows if r['early_buyer_prior']),
                submitted_from_offer=sum(r['submitted_from_offer'] is not None for r in rows),
                submitted=sum(r['submitted'] is True for r in rows),
                founded=sum(bool(r['foundation']) for r in rows),
                exact=sum(r['exact'] for r in rows),
                complete=sum(bool(r['completion']) for r in rows))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--details',action='store_true')
    args=parser.parse_args()
    records=[dict(folder=str(folder),**r) for folder in args.folders for r in opportunities(folder)]
    result={'total':totals(records),'early_conversion':early_conversion(records)}
    for host in sorted({r['host'] for r in records}):
        result[host]=totals([r for r in records if r['host']==host])
    if args.details:
        result['cases']=records
    print(json.dumps(result,indent=2))
