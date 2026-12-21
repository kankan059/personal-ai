"""Read-only local probes. Only the reviewed, fixed actions below can reach Windows."""
import json,os,re,subprocess as sp,time,shutil
from pathlib import Path
from dataclasses import dataclass
import brain as b

WIN=Path(os.environ['SystemRoot'])/'System32'
PS=WIN/'WindowsPowerShell/v1.0/powershell.exe'
PROBE=r"""
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$ErrorActionPreference='SilentlyContinue'
$cpu=(Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average
$apps=@(Get-Process | Group-Object ProcessName | ForEach-Object {
    [pscustomobject]@{name=$_.Name;mb=[math]::Round(($_.Group|Measure-Object WorkingSet64 -Sum).Sum/1MB)}
} | Sort-Object mb -Descending | Select-Object -First 5)
$svc=@(Get-CimInstance Win32_Service | Where-Object {$_.Name -in 'WlanSvc','Audiosrv','Spooler','postgresql-x64-19'} | ForEach-Object {
    [pscustomobject]@{name=$_.Name;status=$_.State;mode=$_.StartMode}
})
$disks=@(Get-PhysicalDisk | Where-Object MediaType -eq 'SSD' | ForEach-Object {"$($_.FriendlyName) - $($_.HealthStatus)"})
$net=@([Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces() | Where-Object {$_.OperationalStatus -eq 'Up' -and $_.NetworkInterfaceType -in 'Wireless80211','Ethernet'} | ForEach-Object {$_.Name})
$design=(Get-CimInstance -Namespace root/wmi -Class BatteryStaticData | Select-Object -First 1).DesignedCapacity
$full=(Get-CimInstance -Namespace root/wmi -Class BatteryFullChargedCapacity | Select-Object -First 1).FullChargedCapacity
[pscustomobject]@{cpu=$cpu;apps=$apps;svc=$svc;disks=$disks;net=$net;design=$design;full=$full} | ConvertTo-Json -Compress -Depth 4
"""
SERVICES={'WlanSvc':('Wi-Fi','Enables wireless connections and may reconnect to a saved network.'),
 'Audiosrv':('Windows Audio','Enables Windows audio playback and recording services.'),
 'Spooler':('Print Spooler','Queued print jobs may resume.'),
 'postgresql-x64-19':('PostgreSQL 19','Starts your database server with its existing network settings.')}
@dataclass(frozen=True)
class Plan:
    key:str
    def description(self):
        if self.key=='dns':return 'Clear the Windows DNS resolver cache once. Cached names must be resolved again. This does not change your DNS servers. The old cache cannot be restored.'
        label,effect=SERVICES[self.key]
        return f'Start {label} ({self.key}) once. {effect} Startup type stays unchanged. You can stop it in Windows Services.'
def scope(x):
    x=x.casefold()
    for tag,pattern in [('postgresql-x64-19','postgres|postgre sql|पोस्टग्रे'),('dns',r'\bdns\b'),('WlanSvc','wi.?fi|internet|network|वाईफाई'),('Audiosrv','audio|sound|speaker|microphone|आवाज'),('Spooler','print'),('battery','battery|बैटरी'),('disk','storage|drive|disk|ssd'),('performance',r'slow|hang|lagging|ram|cpu|धीमा')]:
        if re.search(pattern,x):return tag
    return 'all'
def is_issue(x):
    if re.search(r'\b(?:explain|teach|tutorial|how can i|how do i|give .{0,25}steps|example code)\b',x,re.I):return False
    return bool(re.search(r'\b(system doctor|diagnose|troubleshoot|pc health|laptop health|system scan|system check|health check|fix my (?:pc|laptop|computer))\b',x,re.I) or
        (scope(x)!='all' and re.search(r'slow|fix|repair|diagnos|trouble|issue|problem|error|not working|not connect|not start|won.t|failed|hang|lagging|nahi|nehi|kharab|thik|theek|नहीं|ठीक|धीमा|health|full|flush dns',x,re.I)))
def probe():
    out=sp.run([str(PS),'-NoProfile','-NonInteractive','-Command',PROBE],capture_output=True,timeout=32,creationflags=sp.CREATE_NO_WINDOW)
    if out.returncode:raise RuntimeError('Windows diagnostics unavailable. No repair was run.')
    return json.loads(out.stdout.decode('utf-8-sig'))
def eligible(d,key):
    return any(s['name']==key and s['status']=='Stopped' and s['mode'] in ('Auto','Manual') for s in d['svc'])
def scan(topic='all'):
    d=probe()
    free,total=b.ram_stats()
    lines=['Local snapshot  •  '+time.strftime('%H:%M:%S'),'']
    tips=[];plans=[]
    if topic in ('all','performance'):
        lines+=['Performance',f"CPU {d['cpu'] if d['cpu'] is not None else 'unknown'}%   /   RAM free {free:.1f} of {total:.1f} GB",
          'Largest working sets (shared pages can overlap):','  ·  '.join(f"{a['name']} {a['mb']} MB" for a in d['apps'])]
        if free<total*.15:tips.append('RAM is tight. Save work and review the largest apps before closing anything.')
        if (d['cpu'] or 0)>85:tips.append('High CPU in this sample. Check again after a minute.')
    if topic in ('all','disk'):
        lines+=['','Storage',*d['disks']] if d['disks'] else ['','SSD health unavailable']
        for c in 'CEF':
            path=c+':\\'
            if not Path(path).exists():continue
            u=shutil.disk_usage(path)
            lines.append(f'{c}:   {u.free/1e9:.1f} GB free of {u.total/1e9:.1f} GB')
            if u.free<u.total*.1:tips.append(c+': low space. Review large files manually. Nothing was deleted.')
    if topic in ('all','battery'):
        lines+=['',b.reply('battery percent')]
        f,v=d.get('full'),d.get('design')
        lines.append(f'Capacity estimate {100*f/v:.1f}% ({f:,} / {v:,} mWh)' if f and v and max(f,v)<1000000 else 'Capacity estimate unavailable.')
    if topic in ('all','WlanSvc','dns'):
        lines+=['','Active adapters: '+(', '.join(d['net']) or 'none detected'),'Internet reachability is not tested in offline mode.']
    if topic=='dns':plans.append(Plan('dns'));tips.append('A cache problem is unconfirmed. A flush only helps with stale lookups.')
    for key,(name,_) in SERVICES.items():
        if topic not in ('all',key):continue
        s=next((s for s in d['svc'] if s['name']==key),None)
        lines.append(name+'  •  '+(s['status']+' / '+s['mode'] if s else 'not found or inaccessible'))
        if eligible(d,key):plans.append(Plan(key))
    if plans:tips.append('Only approve a service you need. A stopped service can be intentional.')
    elif not tips:tips.append('No supported automatic repair identified. Check the readings above and share the exact error.')
    return '\n'.join(lines+['','Next steps']+tips),plans

def execute(plan,confirm):
    if type(plan) is not Plan or plan.key not in (*SERVICES,'dns'):raise ValueError('Unsupported action')
    key=plan.key
    if confirm(plan.description()) is not True:return 'Cancelled. No changes made.'
    if key=='dns':
        r=sp.run([str(WIN/'ipconfig.exe'),'/flushdns'],capture_output=True,timeout=15,creationflags=sp.CREATE_NO_WINDOW)
        return 'Windows confirmed the DNS cache was flushed. Retry the original task.' if not r.returncode else 'Windows declined the flush. No further action taken.'
    if not eligible(probe(),key):return 'Service state changed or unavailable. Skipped.'
    r=sp.run([str(WIN/'sc.exe'),'start',key],capture_output=True,timeout=12,creationflags=sp.CREATE_NO_WINDOW)
    if r.returncode:return f'Windows could not start {key} (code {r.returncode}). No elevation was attempted.'
    for _ in range(8):
        state=sp.run([str(WIN/'sc.exe'),'query',key],capture_output=True,timeout=5,creationflags=sp.CREATE_NO_WINDOW)
        if b'RUNNING' in state.stdout:return key+' is running. Retry the original task.'
        time.sleep(.5)
    return 'Start requested, but running state was not confirmed. Scan again.'
