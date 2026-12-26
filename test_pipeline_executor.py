from pipeline_executor import run
import sys
r = run([{'name': 'bad', 'args': [sys.executable, '-c', 'raise SystemExit(1)']}, {'name': 'never', 'args': [sys.executable, '-c', 'print(1)']}])
assert len(r) == 1 and r[0]['code'] == 1
print('Pipeline tests passed')
