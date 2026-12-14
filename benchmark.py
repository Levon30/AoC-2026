from pathlib import Path
import subprocess
import sys
import time
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
results = []

for day_dir in sorted(ROOT.glob('day[0-9][0-9]')):
    day_number = day_dir.name[-2:]
    script = day_dir / f'aoc{day_number}.py'

    if not script.is_file():
        continue

    start = time.perf_counter()

    try:
        subprocess.run(
            [sys.executable, str(script)],
            cwd=day_dir,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(f'ERROR {script}:')
        print(e.stderr)
        continue

    elapsed = (time.perf_counter() - start) * 1000
    results.append((day_number, elapsed))

    print(f'Day {day_number}: {elapsed:.3f} ms')


results.sort(key=lambda x: x[0])

if not results:
    print('No solutions found.')
    sys.exit(0)

total = sum(ms for _, ms in results)
labels = [str(int(day)) for day, _ in results]
times = [ms for _, ms in results]

fig, ax = plt.subplots(figsize=(11, 8))

def autopct(p: float) -> str:
    print(p)
    if p < 5:
        return ''
    return f'{p:.1f}%\n{p/100*total/1000:.2f}s'

wedges, _, _ = ax.pie(
    times,
    labels=labels,
    labeldistance=1.05,
    autopct=autopct,
    startangle=90,
    counterclock=False,
    # colors=plt.cm.Set3.colors
)

# Add milliseconds to the legend
legend_labels = [
    f'Day {day}: {ms:.2f} ms'
    for day, ms in results
]

ax.legend(
    wedges,
    legend_labels,
    title='Execution times',
    loc='center left',
    bbox_to_anchor=(1, 0, 0.5, 1),
)

ax.set_title(f'Advent of Code Benchmark\nTotal: {total:.2f} ms')

plt.tight_layout()
plt.show()
