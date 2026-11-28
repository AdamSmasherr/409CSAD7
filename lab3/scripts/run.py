"""Run real VHDL simulation and optional iCE40 synthesis/place-and-route."""
from pathlib import Path
import argparse, os, subprocess, shutil, re, json

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--tools', type=Path, help='Directory with ghdl/ and oss-cad-suite/')
parser.add_argument('--synth', action='store_true')
args = parser.parse_args()
env = os.environ.copy()
if args.tools:
    tools = args.tools.resolve()
    env['PATH'] = os.pathsep.join(map(str, [tools/'ghdl/bin',
        tools/'oss-cad-suite/bin', tools/'oss-cad-suite/lib'])) + os.pathsep + env['PATH']
for name in ['ghdl'] + (['yosys','nextpnr-ice40'] if args.synth else []):
    if not shutil.which(name, path=env['PATH']):
        raise SystemExit(f'Missing {name}; install GHDL / OSS CAD Suite or use --tools')
BUILD = ROOT/'build'; RESULTS = ROOT/'results'
BUILD.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
commands = []
def run(argv, log, output=None):
    print('RUN', ' '.join(argv), flush=True)
    executable = shutil.which(argv[0], path=env['PATH'])
    proc = subprocess.run([executable,*argv[1:]], cwd=BUILD, env=env, capture_output=True)
    stdout = proc.stdout.decode('utf-8', errors='replace')
    stderr = proc.stderr.decode('utf-8', errors='replace')
    if output:
        (RESULTS/output).write_text(stdout, encoding='utf-8')
        text = stderr
    else:
        text = stdout + stderr
    (RESULTS/log).write_text(text, encoding='utf-8')
    commands.append({'command':argv, 'exit_code':proc.returncode, 'log':log})
    (RESULTS/'commands.json').write_text(json.dumps(commands, indent=2))
    if proc.returncode:
        print(text[-7000:]); raise SystemExit(proc.returncode)
    return text

versions = {'ghdl':run(['ghdl','--version'],'ghdl_version.txt')}
sources = ['../rtl/uart_tx.vhd','../rtl/uart_rx.vhd','../rtl/uart_top.vhd']
run(['ghdl','-a','--std=08',*sources,'../tb/tb_uart.vhd'],'analyze.log')
run(['ghdl','-e','--std=08','tb_uart'],'elaborate.log')
simulation = run(['ghdl','-r','--std=08','tb_uart','--assert-level=error',
    '--vcd=../results/uart.vcd'],'simulation.log')
if 'ALL TESTS PASSED' not in simulation:
    raise SystemExit('Missing success marker')
print(simulation)
summary = {'variant':7,'author':'Ільєв І. Р.','group':'КІ 409',
    'clock_hz':12000000,'baud_requested':115200,'clks_per_bit':104,
    'baud_actual':12000000/104,'baud_error_percent':(12000000/104/115200-1)*100,
    'simulation_passed':True,'loopback_values':256}
match = re.search(r'SUMMARY received=(\d+) completed=(\d+) expected_errors=(\d+)',simulation)
if match:
    summary.update(dict(zip(['received','tx_completed','expected_errors'],map(int,match.groups()))))
if args.synth:
    versions['yosys'] = run(['yosys','-V'],'yosys_version.txt')
    versions['nextpnr'] = run(['nextpnr-ice40','--version'],'nextpnr_version.txt')
    run(['ghdl','--synth','--std=08','--out=verilog','uart_top'],
        'ghdl_synth.log','uart_netlist.v')
    # Technology mapping uses the generated netlist from the SAME VHDL RTL.
    yosys = run(['yosys','-p', 'read_verilog ../results/uart_netlist.v; '
        'synth_ice40 -top uart_top -json ../results/uart_synth.json; '
        'check -assert; stat'],'yosys.log')
    pnr = run(['nextpnr-ice40','--hx8k','--package','ct256',
        '--json','../results/uart_synth.json','--asc','../results/uart.asc',
        '--write','../results/uart_routed.json','--report','../results/timing.json',
        '--freq','12','--seed','7','--pcf-allow-unconstrained'], 'nextpnr.log')
    report = json.loads((RESULTS/'timing.json').read_text())
    summary['target'] = 'iCE40 HX8K CT256'
    summary['seed'] = 7
    summary['fmax'] = report['fmax']
    summary['utilization'] = report['utilization']
    netlist = json.loads((RESULTS/'uart_synth.json').read_text())
    cells = list(netlist['modules']['uart_top']['cells'].values())
    types = sorted(set(c['type'] for c in cells))
    summary['synth_cells'] = {t:sum(c['type']==t for c in cells) for t in types}
    if any(d['achieved'] < d['constraint'] for d in report['fmax'].values()):
        raise SystemExit('Timing constraint failed')
    print('SYNTHESIS AND TIMING PASS')
(RESULTS/'versions.json').write_text(json.dumps(versions,indent=2))
(RESULTS/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(summary,indent=2,ensure_ascii=False))
