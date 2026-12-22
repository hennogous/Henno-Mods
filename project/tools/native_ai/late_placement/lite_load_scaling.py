"""Exercise AI Lite's actual customer and supplier SQL on an archived Gameplay DB.

This is an offline catalogue stress test. Never open the player's database for
writing. Add synthetic customers to the ordinary district and replacement
registries, without pretending that map generation or AI decision time scales
in the same way as the SQL. Use game-controller runs to measure those costs.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import sqlite3
from time import perf_counter


SOURCE = Path(__file__).resolve().parents[4]/'Civ Supply Chains/Data/CSC_Q_ALL_AI_Lite.sql'
SCHEMAS = ('Requirements','RequirementArguments','RequirementSets',
           'RequirementSetRequirements','Modifiers','ModifierArguments')
FACTS = ('Districts','DistrictReplaces','Buildings','District_Adjacencies',
         'Features','Terrains','Improvements','CSC_AI_LiteProfile',
         'CSC_AbilityAttachModifiers','CSC_QuarterMaterialAdjacencyConfig')
PREFIXES = ('CUSTOMER_HINT','SERVICE_SITE','GUARD')


def family(column):
    return '('+' OR '.join(f"{column} GLOB 'CSC_AI_{name}_*'" for name in PREFIXES)+')'


def generator():
    sql = SOURCE.read_text(encoding='utf-8-sig')
    pieces = []
    for name in ('LightCustomerClues','LiteGuardRules','GradedCustomerClues',
                 'LiteCustomerGuardThresholds','LiteServiceSiteRules','WeightedServiceSiteRules'):
        start = sql.index('CREATE TEMP TABLE CSC_AI_'+name+' AS')
        # The unweighted service rows supply the other two price levels.
        if name == 'LiteServiceSiteRules':
            end = sql.index('-- Stock terrain and feature descriptors',start)
        elif name == 'WeightedServiceSiteRules':
            end = sql.index('-- Offset the Workshop',start)
        else:
            end = sql.index(';',sql.index('DROP TABLE CSC_AI_'+name,start))+1
        pieces.append(sql[start:end])
    return '\n'.join(pieces)


def expand(db,n):
    # These are data fixtures only. A replacement of Campus inherits its
    # Service host identity. An unrelated district receives supplier guards.
    for i in range(n):
        host = f'DISTRICT_TRIAL_{i}'
        db.execute('INSERT INTO Districts(DistrictType,RequiresPlacement) VALUES (?,1)',(host,))
        if i%2 == 0:
            db.execute("INSERT INTO DistrictReplaces VALUES (?, 'DISTRICT_CAMPUS')",(host,))
            db.execute("INSERT INTO District_Adjacencies VALUES (?, 'CSC_AI_CUSTOMER_TRIAL')",(host,))
        for table,col in [('Features','FeatureType'),('Improvements','ImprovementType'),('Terrains','TerrainType')]:
            if table!='Terrains' or i%4 == 0:
                db.execute(f'INSERT INTO {table} ({col}) VALUES (?)',(col.upper()+'_TRIAL_'+str(i),))
        if i%4 == 0:
            q = 'TRIAL_'+str(i)
            db.execute('INSERT INTO CSC_QuarterMaterialAdjacencyConfig(QuarterKey) VALUES (?)',(q,))
            db.execute('INSERT INTO Districts(DistrictType,RequiresPlacement) VALUES (?,1)',
                       ('DISTRICT_CSC_'+q+'_QUARTER',))


def measure(db,n):
    for table in FACTS:
        db.execute(f'CREATE TABLE {table} AS SELECT * FROM base.{table}')
    for table in SCHEMAS:
        db.execute(db.execute('SELECT sql FROM base.sqlite_master WHERE name=?',(table,)).fetchone()[0])
        key = 'ModifierId' if table.startswith('Modifier') else (
            'RequirementSetId' if table.startswith('RequirementSet') else 'RequirementId')
        db.execute(f'INSERT INTO {table} SELECT * FROM base.{table} WHERE NOT '+
                   family(key)+f" AND {key} NOT GLOB 'CSC_AL_*'")
    expand(db,n)
    start = perf_counter()
    db.executescript(generator())
    elapsed = perf_counter()-start
    stats = dict(extra_districts=n,sql_seconds=round(elapsed,3))
    def count(query):
        return db.execute('SELECT COUNT(*) FROM '+query).fetchone()[0]
    for table in ('Districts','DistrictReplaces','Terrains','Features','Improvements'):
        stats[table] = count(table)
    stats['quarters'] = db.execute(
        'SELECT COUNT(DISTINCT QuarterKey) FROM CSC_QuarterMaterialAdjacencyConfig').fetchone()[0]
    stats['signals'] = count('CSC_AI_LiteGateCodes')
    stats['shared_checks'] = count("Requirements WHERE RequirementId GLOB 'CSC_AL_*'")
    stats['links'] = count('RequirementSetRequirements WHERE '+family('RequirementSetId'))
    if count('Modifiers WHERE '+family('ModifierId')) != stats['signals']:
        raise ValueError('Signal missing from the code table')
    db.execute('CREATE UNIQUE INDEX unique_codes ON CSC_AI_LiteGateCodes(Code)')
    if count("""(SELECT Rule FROM CSC_AI_LiteGateCodes
            LEFT JOIN RequirementSetRequirements ON RequirementSetId=Rule
            LEFT JOIN Requirements USING(RequirementId)
            GROUP BY Rule HAVING COUNT(RequirementType)<>CASE WHEN Code<0 THEN 3 ELSE 8 END)"""):
        raise ValueError('Incomplete native predicates')
    if not n:
        # Include every column (amount, thresholds, district, yield, and
        # native type), plus both directions to catch drops and additions.
        for table,key in [('Modifiers','ModifierId'),('ModifierArguments','ModifierId'),
                          ('RequirementSets','RequirementSetId')]:
            for a,b in [('main','base'),('base','main')]:
                if db.execute(f'SELECT * FROM {a}.{table} WHERE '+family(key)+
                              f' EXCEPT SELECT * FROM {b}.{table} WHERE '+family(key)+' LIMIT 1').fetchone():
                    raise ValueError(f'Native definitions differ in {table} ({a} vs {b})')
        stats['native_definitions_equal'] = True
    return stats


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('database',type=Path)
    parser.add_argument('extra',nargs='*',type=int,default=[0,20,60])
    args = parser.parse_args()
    for extra in args.extra:
        conn = sqlite3.connect(':memory:',uri=True)
        try:
            conn.execute('ATTACH DATABASE ? AS base',(args.database.resolve().as_uri()+'?mode=ro',))
            print(json.dumps(measure(conn,extra)),flush=True)
        finally:
            conn.close()
