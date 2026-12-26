import subprocess, time

def run(steps):
    results = []
    for step in steps:
        start = time.monotonic()
        p = subprocess.run(step['args'], capture_output=True, text=True, shell=False, timeout=30)
        results.append({'name': step['name'], 'code': p.returncode, 'duration': round(time.monotonic() - start, 3), 'output': p.stdout + p.stderr})
        if p.returncode:
            break
    return results
if __name__ == '__main__':
    import sys
    print(run([{'name': 'smoke', 'args': [sys.executable, '-c', "print('ok')"]}]))
