"""Execute a declarative, restricted demonstration pipeline, capture each stage's status and duration, and verify failure short-circuiting."""
import sys
from pipeline_executor import run as execute

def base_run(data):
    steps = []
    for step in data['stages']:
        action = step['action']
        script = {'compile': "compile('x=1','<demo>','exec'); print('compiled')", 'test': "assert 3*3==9; print('passed')", 'failure': 'raise SystemExit(1)', 'package': "print('packaged')"}.get(action)
        if script is None:
            raise ValueError('Unknown synthetic step')
        steps.append({'name': step['name'], 'args': [sys.executable, '-c', script]})
    results = execute(steps)
    done = {x['name'] for x in results}
    return {'stages': results, 'skipped': [x['name'] for x in steps if x['name'] not in done], 'status': 'passed' if len(results) == len(steps) and all((x['code'] == 0 for x in results)) else 'failed'}


from stage_dependency_graph import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
